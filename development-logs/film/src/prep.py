from pathlib import Path
import sys,hashlib,json,shutil
from PIL import Image,ImageDraw
sys.path.insert(0,'../ASTRA/backend')
from imaging import Frame
base=Path('work/stills')
for path in sorted(Path("work/M16 + M17").glob("*.fit")):
    f=Frame(path)
    k=path.stem.split('_')[1]
    w,h=(1080,1920) if k=='50' else (540,960)
    out=f.preview(dict(viewportRect=dict(x0=0,y0=0,x1=2160,y1=3840),targetSizePx=dict(width=w,height=h),stfParams=dict(linked=True,targetBackground=.05,shadowsClipping=-.6),stretchMode='screen_stretch',purpose='viewport'),lambda:None)
    Image.frombytes('RGBA',(w,h),out).convert('RGB').save(base/f'L{k}.png',compress_level=1)
for a,b in [('8','work/studio.calibration/f743*/final.tif'),('8b','work/studio.calibration/289*/final.tif'),('92','../ASTRA/research/m42e-demo/mild/final.tif')]:
    path=next(Path('.').glob(b))
    record=json.loads((path.parent/'manifest.json').read_text())['result']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==record['tiffSha256']
    shutil.copyfile(path,base/f'stack{a}.tif')
    print(a,path,Image.open(path).size)
shutil.copyfile('../ASTRA/frontend/public/favicon.svg',base/'mark.svg')
o=Image.new('RGB',(1280,960))
for i,n in enumerate(['inspect','analysis','progress0','progress6','progress12','progress22','progress35','progress65']):
    im=Image.open(f'work/ui/{n}.png').crop((2230,320,2870,800))
    o.paste(im,(i%2*640,i//2*240, i%2*640+640,i//2*240+240)) if False else o.paste(im.crop((0,0,640,240)),(i%2*640,i//2*240))
    ImageDraw.Draw(o).text((i%2*640+10,i//2*240+215),n)
o.save('review/progress.jpg',quality=90)

