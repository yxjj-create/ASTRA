from pathlib import Path
import json,hashlib,os
from PIL import Image
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
def scan(p):
 p=Path(p);r={'file':p.as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
 if p.suffix in ['.png','.tif','.jpg']:
  with Image.open(p) as im:r['size']=list(im.size)
 return r
points=[(0,'ASTRA 开场与 M17','8 帧 ASTRA TIFF 与双圆标志'),(120,'8 张原片','FITS 亮场屏幕拉伸预览'),(240,'亮场质量分析','导入界面与实际分析面板'),(320,'质量分排序','当前帧数据与胶片栏'),(400,'星点与可能的拖线','工具栏和叠加标记'),(480,'一键成图','星云强化预设、仅亮场、开始按钮'),(600,'配准与叠加','8 张预览图合拢，进度来自同一次运行，已加速'),(680,'前后对比','Light_50 单帧预览对比 8 帧初版，视场锁定，随后推近'),(840,'精修','工作区、细节页和局部试算开关'),(960,'256 像素试算','拖动选框，后端 32 位计算'),(1080,'亮度降噪','从 86 调至 97，真实框内结果与控件特写'),(1160,'保存与比较','提交版本与历史面板，设定对比 A'),(1240,'分享','PNG 选择、导出和回执'),(1320,'M16','另一份 92 帧堆栈精修，鹰状星云'),(1480,'M17','同一份 92 帧堆栈精修，欧米伽星云'),(1640,'同视场','旋转 90 度，标示两个天体'),(1760,'片尾','品牌、主张、素材署名与许可')]
beats=[dict(startFrame=a,stopFrame=points[i+1][0] if i+1<len(points) else 1920,label=b,shot=c) for i,(a,b,c) in enumerate(points)]
job={'version':1,'brief':{'title':'ASTRA 天文摄影暗房','audience':'天文摄影爱好者','purpose':'用实拍数据展示自动成图、可检查的局部试算、非破坏版本与分享导出','destination':'横屏网络发布','tone':'实操演示，中文画面文案，无旁白'},'delivery':{'width':1920,'height':1080,'fps':30,'seconds':64,'video':'H.264 High, yuv420p, BT.709','audio':'AAC stereo 48000 Hz, -16 LUFS'},'sources':'review/final/sources.json','tracks':['实际照片、ASTRA 操作采集帧和正式导出的 TIFF','焦点标记、局部放大、鼠标及点击动效','中文文案与署名','OpenAI Sound 原创器乐，0 至 64 秒，-1.55 dB，末尾 300 ms 淡出'],'synchronization':[{'second':0,'cue':'三个钢琴音与双圆标志、字标、中文副标'},{'second':8,'cue':'进入操作面板'},{'second':24,'cue':'弦乐进入，滑动揭示彩色处理结果'},{'second':44,'cue':'新一段音乐进入另一份 92 帧素材实拍展示'},{'second':58.67,'cue':'标志与钢琴主题回归'}],'outputBeats':beats,'primarySource':'src/film.py','windowsRender':'./render.ps1 -Mode master','review':'review/final/','checks':'review/final/validation.json'}
save('editorial-plan.json',job)
sets={'ui':'inspect analysing analysis starsoff stars plan ready progress6 progress12 progress22 progress35 progress65 finaledit'.split(),'native':'nebula zoom edit first last adjusted shared'.split(),'reshoot':['history','compare','export']+[f'clean{j:02d}' for j in range(12)],'refine':[f'drag{j:02d}' for j in range(41)]}
shots=[scan(f'work/{key}/{n}.png') for key,seq in sets.items() for n in seq]
photos=[scan(p) for p in Path('work/M16 + M17').glob('Light_*.fit')]
assert len(photos)==8
assets=photos+[scan(p) for p in Path('work/stills').glob('L*.png')]+[scan(p) for p in Path('work/stills').glob('*.tif')]+[scan('work/stills/mark.svg'),scan(next(Path('work/sound').glob('*.wav')))]
data={'credit':'Nocturne https://nocturneastro.com/sample-data.html CC BY 4.0 https://creativecommons.org/licenses/by/4.0/','sources':['../ASTRA/research/M39.md','../ASTRA/research/M42E.md','../ASTRA/research/real-m42c/M16_92x20s_31min.fits'],'modifications':'实拍子帧来自 M16 LP 40 至 54 偶数序号。8 帧仅亮场，星云强化，M17 单帧拉伸预览对比相同视场的多帧显影。92 帧样例已预先叠加，使用 ASTRA 背景校正、相对星色校准、降噪、细节恢复及拉伸。画面做了裁切、缩放及转向。星表 ESA Gaia / DPAC。','sourceFormat':'FITS，子帧 2160×3840，每帧 20 s。单帧预览使用 ASTRA 的屏幕拉伸，targetBackground 0.05、shadowsClipping -0.6、linked true，单帧对照图使用半尺寸预览以抑制 CFA 网纹。','presentation':'ASTRA 本机发行前端与本地引擎，由 Playwright 采集交互和关键画面。控件有裁切、重排和放大，鼠标轨迹及提示光圈为剪辑动效，等待过程已缩短。不同场景展示同一功能的独立操作。','fontFaces':['Noto Sans SC','Century Gothic','Segoe UI','Consolas'],'music':'OpenAI Sound, 64 s, instrumental, 90 bpm, piano motif, electronic pulse, strings, no speech.','stillsAndSound':assets,'uiCaptures':shots,'renderTool':scan('src/film.py'),'master':scan('output/ASTRA-天文摄影暗房.mp4'),'cover':scan('output/ASTRA-封面.jpg')}
assert data['master']['sha256']==json.loads(Path('review/final/validation.json').read_text())['sha256']
save('review/final/sources.json',data)
print('Master and',len(assets)+len(shots),'source files verified')
