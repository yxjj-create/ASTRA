"""Review the encoded master, not the input frames. Run with system Python, PyAV and Pillow."""
from pathlib import Path
import os,sys,json,subprocess,re,hashlib
import av,numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
os.chdir(root)
source=Path(sys.argv[1]);ff=os.environ['FFMPEG']
draft='draft' in str(source);out=Path('review')/('assembly' if draft else 'final')
out.mkdir(exist_ok=True,parents=True)
m=av.open(str(source))
assert len(m.streams)==2 and len(m.streams.audio)==len(m.streams.video)==1
vs=m.streams.video[0];au=m.streams.audio[0]
w,h=vs.width,vs.height;fps=round(float(vs.average_rate))
v=vs.codec_context;a=au.codec_context
assert (w,h,fps)==((960,540,15) if draft else (1920,1080,30))
assert v.name=='h264' and a.name=='aac' and a.sample_rate==48000 and a.channels==2
assert vs.format.name=='yuv420p'
assert abs(m.duration/av.time_base-64)<.04
cuts=[.0,4,7.2,8.0,9.34,10.66,13.333,14,16,19.3,20,22.667,24.83,26.7,28,29.39,31,32,33.4,36,37.54,38.666,39.6,40.56,41.333,42.46,44,49.333,54.666,58.666,63.4]
times=[1.65,5.95,7.97,9.3,11.82,14.73,17.57,19.56,21.1,23.72,25.1,27.25,28.46,31.61,33.4,34.9,37.3,39.29,40.8,43.19,46.6,52.1,56.75,61.46]
targets={round(t*fps):i for i,t in enumerate(times)}
cols=4;wid=448;hei=252
sheet=Image.new('RGB',(wid*cols,(hei+28)*6),(12,13,19))
d=ImageDraw.Draw(sheet)
strips=[Image.new('RGB',(5*288,10*(162+18)),(15,16,22)) for _ in range(4)]
markers={}
for j,t in enumerate(cuts):
 for i,delta in enumerate([-.3,-1/fps,0,1/fps,.33]):
  n=min(fps*64-1,max(0,round((t+delta)*fps)))
  markers.setdefault(n,[]).append((j,i))
n=0;dark=[];hist=[];last=None;diffs=[];number=0
for frame in m.decode(video=0):
 assert abs(frame.time-n/fps)<.0002
 g=frame.reformat(width=160,height=90,format='gray').to_ndarray()
 if g.max()<17:dark.append(n)
 if last is not None:diffs.append(float(np.abs(g.astype('int16')-last).mean()))
 last=g
 if n in targets or n in markers:
  pic=frame.to_image()
  if n in targets:
   i=targets[n];x=(i%cols)*wid;y=(i//cols)*(hei+28)
   sheet.paste(pic.resize((wid,hei),Image.Resampling.LANCZOS),(x,y))
   d.text((x+10,y+hei+7),f'{n/fps:06.2f} s',fill=(223,218,203))
   if i in [0,5,10,15,16,20,22,23]:pic.save(out/('frame-%04d.jpg'%n),quality=95,subsampling=0)
  if n in markers:
   sm=pic.resize((288,162),Image.Resampling.LANCZOS)
   for j,i in markers[n]:
    z=strips[j//10];x=i*288;y=(j%10)*180;z.paste(sm,(x,y))
    ImageDraw.Draw(z).text((x+4,y+162),f'{n/fps:.3f}',fill=(214,218,229))
 n+=1
assert n==fps*64
sheet.save(out/'contact.jpg',quality=95,subsampling=0)
for i,strip in enumerate(strips):
 if i==3:strip=strip.crop((0,0,1440,180))
 strip.save(out/f'transitions-{i+1}.jpg',quality=91)
with av.open(str(source)) as audio:
 samples=0;level=[]
 for fr in audio.decode(audio=0):
  assert abs(fr.time-samples/48000)<.003
  samples+=fr.samples;level.append(float(np.max(np.abs(fr.to_ndarray()))))
assert abs(samples/48000-64)<.04
assert max(level)<1.0
p=subprocess.run([ff,'-hide_banner','-nostats','-xerror','-i',str(source),'-map','0:v:0','-map','0:a:0','-af','loudnorm=I=-16:TP=-1.5:LRA=12:print_format=json','-f','null','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
log=p.stderr.decode('utf8','replace');(out/'decoder.log').write_text(log,encoding='utf8')
loud=json.loads(log[log.rindex('{'):log.rindex('}')+1])
assert -17<float(loud['input_i'])<-15 and float(loud['input_tp'])<-1
blob=source.read_bytes()
sha=hashlib.sha256(blob).hexdigest()
assert 0<blob.find(b'moov')<blob.find(b'mdat')
assert not [i for i in dark if 1<i/fps<63]
report=dict(validation='passed',bytes=source.stat().st_size,sha256=sha,durationSeconds=m.duration/av.time_base,fullDecodeFFmpeg='ok',video={'codec':v.name,'size':[w,h],'frames':n,'rate':str(vs.average_rate),'format':vs.format.name,'colorspace':int(v.colorspace),'primaries':int(v.color_primaries),'transfer':int(v.color_trc),'timestamps':'continuous','blackFrames':dark,'faststart':True},audio={'codec':a.name,'rate':a.sample_rate,'channels':a.channels,'samplesDecoded':samples,'durationSecondsWithPadding':samples/a.sample_rate,'integratedLUFS':float(loud['input_i']),'truePeakDBTP':float(loud['input_tp']),'maxSample':max(level)},maxMeanDifferences=[(round((j+1)/fps,3),round(diffs[j],2)) for j in sorted(range(len(diffs)),key=lambda i:-diffs[i])[:22]])
(out/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report))


