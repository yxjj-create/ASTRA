"""ASTRA product film. 1920x1080 virtual canvas at 30 fps."""
import os,sys,math,time,subprocess,json,hashlib
from functools import lru_cache as cache
from pathlib import Path
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).resolve().parents[1])
cv.setNumThreads(6)
FPS=30; N=1920; W=1920;H=1080;S=1.
def resolution(w):
 global W,H,S
 W=w;H=round(w*9/16);S=w/1920
def k(x):return int(round(S*x))
def sat(x):return min(1,max(0,x))
def e(t,a,b):
 x=sat((t-a)/(b-a));return x*x*(3-2*x)
def q(t,a,b):
 x=sat((t-a)/(b-a));return x*x*x*(x*(x*6-15)+10)
def out(x):return 1-(1-sat(x))**4
def f(t,a,b,l=.42,r=.32):return e(t,a,a+l)*(1-e(t,b-r,b))
def mix(a,b,u):return a+(b-a)*u
def blend(a,b,u):
 if u<=0:return a
 if u>=1:return b
 return cv.addWeighted(a,1-u,b,u,0)
def rgb(s):return tuple(bytes.fromhex(s.lstrip('#'))[::-1])
white='F8F8F6';gold='F5C88B';grey='CFD5E3';blue='B8C8FF';dark='080A11'
@cache(30)
def media(n):
 if n.startswith('d:'):path='work/refine/'+n[2:]+'.png'
 elif n.startswith('r:'):path='work/reshoot/'+n[2:]+'.png'
 elif n.startswith('s:'):path='work/stills/'+n[2:]
 elif n.startswith('n:'):path='work/native/'+n[2:]+'.png'
 else:path='work/ui/'+n+'.png'
 im=cv.imread(path,cv.IMREAD_UNCHANGED if n.endswith('mark.png') else cv.IMREAD_COLOR)
 if im is None:raise FileNotFoundError(path)
 return im
def star(n):return media('s:stack'+str(n)+'.tif')
def nat(n):return media('n:'+n)
def camera(img,x,y,width,ax=960,ay=540,rot=0):
 z=W/width
 r=cv.getRotationMatrix2D((x,y),rot,z)
 r[0,2]+=ax*S-x;r[1,2]+=ay*S-y
 return cv.warpAffine(img,r,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=rgb(dark))
@cache(35)
def typeface(name,sz,weight):
 font=ImageFont.truetype('C:/Windows/Fonts/'+{'cn':'NotoSansSC-VF.ttf','mono':'consola.ttf','logo':'GOTHIC.TTF','medium':'segoeuisl.ttf','bold':'seguisb.ttf','lite':'segoeuil.ttf'}[name],sz)
 if name=='cn':font.set_variation_by_axes([weight])
 return font
@cache(220)
def glyph(s,sz,colour,name,weight,tracking):
 m=2
 font=typeface(name,round(sz*m),weight)
 length=(sum(font.getlength(c) for c in s)+(len(s)-1)*tracking*m) if tracking else font.getlength(s)
 img=Image.new('RGBA',(math.ceil(length+sz*m),int(sz*m*2.4)))
 d=ImageDraw.Draw(img)
 x=sz*m*.45
 if tracking:
  for c in s:
   d.text((x,sz*m),c,font=font,fill='#'+colour,anchor='lm')
   x+=font.getlength(c)+tracking*m
 else:d.text((x,sz*m),s,font=font,fill='#'+colour,anchor='lm')
 img=img.crop(img.getbbox())
 return cv.cvtColor(np.asarray(img),cv.COLOR_RGBA2BGRA)
def put(im,layer,x,y,alpha=1,align='l',scale=1):
 if alpha<=.002:return
 h,w=layer.shape[:2];w2=max(1,round(w*scale*S));h2=max(1,round(h*scale*S))
 x0=k(x)-({'c':w2//2,'r':w2}.get(align,0));y0=k(y)-h2//2
 xa,ya=max(0,x0),max(0,y0);xb,yb=min(W,x0+w2),min(H,y0+h2)
 if xa>=xb or ya>=yb:return
 if (w,h)!=(w2,h2):layer=cv.resize(layer,(w2,h2),interpolation=cv.INTER_AREA if w2<w else cv.INTER_LINEAR)
 src=layer[ya-y0:yb-y0,xa-x0:xb-x0]
 dst=im[ya:yb,xa:xb]
 if src.shape[2]==3:
  if alpha>=.999:dst[:]=src
  else:cv.addWeighted(dst,1-alpha,src,alpha,0,dst)
 else:
  a=src[:,:,3].astype('float32')*(alpha/255)
  cv.blendLinear(src[:,:,:3].copy(),dst,a,1-a,dst)
def txt(im,s,x,y,size,opacity=1,col=white,font='cn',weight=500,tr=0,align='l',scale=1):
 if opacity<=.004:return
 put(im,glyph(s,size,col,font,weight,tr),x,y,opacity,align,scale*.5)
def line(im,x,y,u,v,c=white,w=1,alpha=1):
 if alpha<.01:return
 x1,y1=k(x),k(y);x2,y2=k(u),k(v);w=max(1,k(w))
 xa,xb=max(0,min(x1,x2)-w-2),min(W,max(x1,x2)+w+3)
 ya,yb=max(0,min(y1,y2)-w-2),min(H,max(y1,y2)+w+3)
 if xa>=xb or ya>=yb:return
 r=im[ya:yb,xa:xb];g=r.copy() if alpha<1 else r
 cv.line(g,(x1-xa,y1-ya),(x2-xa,y2-ya),rgb(c),w,cv.LINE_AA)
 if alpha<1:cv.addWeighted(g,alpha,r,1-alpha,0,r)
@cache(25)
def roundalpha(w,h,r):
 a=Image.new('L',(w,h),0);d=ImageDraw.Draw(a);d.rounded_rectangle((0,0,w-1,h-1),radius=r,fill=255)
 return np.asarray(a)
@cache(35)
def panel(n,rect,rad=20):
 x,y,u,v=rect
 im=media(n)[y:v,x:u].copy();h,w=im.shape[:2]
 return np.dstack([im,roundalpha(w,h,rad)])
@cache(12)
def shadow(w,h,r):
 g=Image.new('L',(w+180,h+180));d=ImageDraw.Draw(g)
 d.rounded_rectangle((90,99,w+90,h+99),radius=r,fill=200)
 a=np.asarray(g.filter(ImageFilter.GaussianBlur(27)))
 return np.dstack([np.zeros((h+180,w+180,3),np.uint8),a])
def card(im,layer,x,y,width,op=1,r=20):
 if op<.001:return
 h,w=layer.shape[:2]
 put(im,shadow(w,h,r),x,y,op,'c',width/w)
 put(im,layer,x,y,op,'c',width/w)
 a,b=x-width/2,y-width*h/(2*w);u,v=a+width,b+width*h/w
 line(im,a+18,b,u-18,b,'A5ABBD',1,.42*op)
 line(im,a+18,v,u-18,v,'A5ABBD',1,.26*op)
@cache(14)
def grad(width,side):
 height=round(width*.5625)
 x,y=np.linspace(0,1,width,dtype='float32')[None,:],np.linspace(0,1,height,dtype='float32')[:,None]
 if side=='left':a=np.clip((.72-x)/.72,0,1)**1.3*.98+0*y
 elif side=='right':a=np.clip((x-.35)/.65,0,1)**1.2*.95+0*y
 elif side=='foot':a=np.clip((y-.56)/.44,0,1)**1.1*.98+0*x
 elif side=='vignette':a=np.minimum(.76,((x-.5)**2*1.6+(y-.5)**2)*1.08)
 elif side=='lowerleft':a=np.minimum(1,np.clip((.72-x)/.68,0,1)*np.clip((y-.16)/.65,0,1)*1.52)
 return a
def shade(im,side='left',amount=1,col=dark):
 a=grad(W,side)*amount
 cv.blendLinear(im,solid(W,col),1-a,a,im)
 return im
@cache(6)
def solid(width,c):
 im=np.empty((round(width*.5625),width,3),np.uint8);im[:]=rgb(c);return im
@cache(1)
def backdrop():
 small=cv.resize(star(92)[300:1390],(1100,690),interpolation=cv.INTER_AREA)
 neb=cv.GaussianBlur(small,(0,0),26)
 Y,X=np.ogrid[:690,:1100];dist=np.exp(-((X-860)**2+(Y-260)**2)/180000.)
 return np.clip((small*.13+neb*.33)+np.array([10,6,5])+dist[:,:,None]*[31,15,11],0,255).astype('uint8')
def back(t):return camera(backdrop(),550+24*math.sin(t*.16),345+12*math.sin(t*.24),977+30*math.cos(.15*t))
@cache(1)
def pointer():
 im=Image.new('RGBA',(180,216));d=ImageDraw.Draw(im)
 p=[(28,24),(28,164),(64,132),(91,190),(114,179),(87,124),(137,124)]
 d.polygon(p,fill='#000000AD')
 im=im.filter(ImageFilter.GaussianBlur(8))
 d=ImageDraw.Draw(im);d.polygon(p,fill='#FFFFFF');d.line(p+[p[0]],width=6,fill='#12151A',joint='curve')
 return cv.cvtColor(np.asarray(im),cv.COLOR_RGBA2BGRA)
def mouse(im,x,y,t,click=None,op=1,scale=1):
 if op<=.005:return
 if click is not None:
  d=t-click
  scale*=1-.19*f(d,-.12,.2,.11,.2)
  if 0<=d<.52:
   r=k(10+45*out(d/.52));g=im.copy();cv.circle(g,(k(x),k(y)),r,rgb('F2F4FF'),max(1,k(2)),cv.LINE_AA)
   cv.addWeighted(g,op*(1-d/.52),im,1-op*(1-d/.52),0,im)
 put(im,pointer(),x-7*scale,y+21*scale,op,'l',.25*scale)
def caption(im,t,a,b,tag,title,sub='',x=118,y=460,size=70,align='l'):
 u=out((t-a)/.75);op=f(t,a,b,.36,.31)
 if not op:return
 y=y+(1-u)*33
 txt(im,tag,x,y-98,27,op,gold,'mono',400,2,align)
 if align=='l':line(im,x,y-59,x+86*u,y-59,gold,2,op*.95)
 txt(im,title,x,y,size,op,white,'cn',540,1.2,align)
 if sub:txt(im,sub,x,y+92,37,op*e(t,a+.08,a+.47),grey,'cn',420,1,align)
def lower(im,t,a,b,tag,title,x=106,y=903,size=57):
 op=f(t,a,b,.34,.33);u=out((t-a)/.72)
 if not op:return
 y+=25*(1-u)
 txt(im,tag,x,y-73,25,op,gold,'mono',400,2)
 txt(im,title,x,y,size,op,white,'cn',515,1)
def emblem(im,t,x,y,r,op):
 if op<=.001:return
 z=3;d=round(r*3.5*z);o=np.zeros((d,d,4),np.uint8);c=d//2
 off=r*.316*z;rr=r*z
 a=out(t/.92)
 for sign in (-1,1):
  h=off*sign*(1.8-.8*a)
  px,py=int(c+h),int(c+h)
  cv.ellipse(o,(px,py),(int(rr),int(rr)),45,0,360*a,(*rgb('DFE6FF'),240),max(3,round(r*.048*z)),cv.LINE_AA)
 for sign in [-1,1]:
  m=r*.64*z*sign
  cv.circle(o,(int(c+m),int(c-m)),max(1,round(r*.07*z)),(*rgb(gold),int(255*a)),-1,cv.LINE_AA)
 theta=np.linspace(0,math.tau,220)
 points=np.column_stack((np.cos(theta)**3,np.sin(theta)**3))
 pts=np.int32(points*(.65*r*z*(.9+.1*math.sin(3*t))*a)+c)
 cv.fillPoly(o,[pts],(*rgb(white),255),cv.LINE_AA)
 put(im,o,x,y,op,'c',1/z)
def focus(im,x,y,r,op,angle=0):
 if op<=0:return
 a=im.copy()
 for i in range(120):
  theta=math.pi*i/60+angle
  c,s=math.cos(theta),math.sin(theta)
  n=r+(19 if i%10==0 else 8 if i%5==0 else 3.5)
  cv.line(a,(k(x+c*r),k(y+s*r)),(k(x+c*n),k(y+s*n)),rgb('F5E6D3'),max(1,k(1.2)),cv.LINE_AA)
 cv.addWeighted(a,op,im,1-op,0,im)


def frames(i):
 t=i/FPS
 if i<120:
  # Start on the actual eight-frame M17 result. Three piano notes light the brand.
  a=e(t,0,2.45)
  im=camera(star(8),1030,3120,1345-120*t/4,1300-14*t,527,rot=1.1-.33*t)
  shade(im,'left',1);shade(im,'vignette',.65)
  im=blend(solid(W,dark),im,.4+.6*out(t/1.65))
  op=1-e(t,3.28,3.94)
  emblem(im,t+.03,217,478,64,op)
  txt(im,'ASTRA',355,475,126,op*e(t,.18,.87),white,'logo',400,18,'l',.97+.03*a)
  txt(im,'天文摄影暗房',360,604,42,op*e(t,.70,1.34),white,'cn',435,9)
  focus(im,1290-14*t,531,345+40*(1-a),f(t,.2,3.72,.7,.56)*.43,.04*t)
  txt(im,'M17   /   08 × 20 s',1799,959,24,op*e(t,.78,1.35),grey,'mono',400,2,'r')
  return blend(im,back(t),q(t,3.65,4))
 if i<240:
  im=back(t)
  u=out((t-4)/.8);y=220+(1-u)*38
  txt(im,'8 张原片，能看见什么？',960,y,78,f(t,4,7.65,.5,.45),white,'cn',490,2,'c')
  for j in range(8):
   v=out((t-4.24-j*.135)/.86)
   z=q(t,6.83+j*.032,7.93)
   if v<.001:continue
   n='L'+str(40+j*2)
   layer=raw_tile(n)
   x=960+(j-3.5)*(206+1.4*(t-4))*(1-z)
   cy=564+(1-v)*135-14*(t-5)+z*64
   put(im,layer,x,cy,v*(1-z),'c',(187+z*86)/layer.shape[1])
   txt(im,'#'+str(40+j*2),x,cy+202,26,v*(1-e(z,0,.55)),grey,'mono',400,2,'c')
  txt(im,'FITS     /     每帧 20 秒     /     总曝光 2 分 40 秒',960,897,33,f(t,5.03,7.7,.56,.4),grey,'cn',380,1.4,'c')
  if t>7.12:
   v=q(t,7.12,7.81)
   app=panel('inspect',(0,0,2880,1800),24)
   card(im,app,960,540+65*(1-v),1180+392*v,v)
  return im
 if i<320:
  a=q(t,8.05,8.89)
  im=back(t)
  z=mix(1572/2880,795/650,a)
  cx=mix(960+1115*1572/2880,1390,a)-1115*z
  cy=mix(540-299*1572/2880,515,a)+299*z
  if t<8.89:put(im,panel('inspect',(0,0,2880,1800),24),cx,cy,1-e(a,.17,.85),'c',z)
  xp=cx+1115*z;yp=cy-299*z
  card(im,panel('inspect' if t<9.34 else 'analysing' if t<10.12 else 'analysis',(2230,320,2880,882),21),xp,yp,650*z,e(a,0,.22))
  caption(im,t,8.47,10.88,'01    /    SELECT','先看每一帧','分析亮场质量，找出参考帧',118,494,72)
  m=q(t,8.5,9.31);mouse(im,mix(1660,1450,m),mix(896,718,m),t,9.34,f(t,8.45,10.14,.17,.4),1.13)
  return im
 if i<400:
  im=back(t)
  # Score-sorted filmstrip from the real capture.
  a=out((t-10.666)/.7)
  card(im,panel('analysis',(2230,898,2880,1260),18),1408,409+20*(1-a),748,1)
  caption(im,t,10.65,13.4,'01    /    SELECT','按质量分排序','查看星点数和偏心率，决定去留',118,391,65)
  card(im,panel('analysis',(0,1496,2224,1736),19),960,799+55*(1-a),1704,a)
  xx=110+220*e(t,11,12.3)
  line(im,111,910,xx,910,gold,3,f(t,11,13.3))
  return im
 if i<480:
  u=(t-13.333)/2.667
  im=back(t)
  name='starsoff' if t<14 else 'stars'
  pic=panel(name,(688,144,1608,1240),23)
  card(im,pic,610,541,752)
  card(im,panel(name,(3,88,73,432),13),145,542,84,1,13)
  caption(im,t,13.33,16.04,'STAR DETECTION','检查星点','蓝圈标出星点，黄框提示可能的拖线',1080,495,69)
  m=q(t,13.34,14);mx=145;my=573
  mouse(im,mix(300,mx,m),mix(620,my,m),t,14,f(t,13.32,14.78,.1,.34))
  return im
 if i<600:
  im=back(t)
  v=out((t-16)/.77)
  # The user can see the preset, the lights-only setting and the real action button.
  x=1368+34*(1-v);y=390
  card(im,panel('plan' if t<17.35 else 'ready',(2230,320,2880,592),16),x,y,826,1)
  card(im,panel('ready',(2230,1399,2880,1499),15),x,704+18*(1-v),826,v)
  caption(im,t,16,20.1,'02    /    STACK','一键成图','用「星云强化」完成配准、叠加和显影',110,464,73)
  txt(im,'本组仅含亮场，已跳过校准',112,658,31,f(t,16.26,20,.35,.28),grey,'cn',370,1)
  a=q(t,16.35,17.22);b=q(t,17.85,19.11)
  mouse(im,mix(mix(1700,x,a),x+74,b),mix(mix(620,434,a),706,b),t,19.30,f(t,16.3,19.95,.22,.28),1.16)
  return im
 if i<680:
  im=back(t)
  step=[6,12,22,35,65][sum(t>=v for v in [20.38,20.83,21.35,21.95])]
  name='progress'+str(step)
  # Frame registration motif: eight exposures converge into a common field.
  a=q(t,20,22.5)
  for j in range(8):
   v=j-3.5
   x=543+v*(79*(1-a));y=531+v*23*(1-a)
   tile=raw_tile('L'+str(40+j*2))
   w=311+66*a
   put(im,tile,x,y,.97,'c',w/tile.shape[1])
   if j<7:
    line(im,x-w/2+1,y-w*8/9+8,x-w/2+1,y+w*8/9-8,'D5DFEE',1.5,.6*(1-a))
    line(im,x-w/2+8,y-w*8/9,x+w/2-8,y-w*8/9,'D5DFEE',1.5,.6*(1-a))
  txt(im,'8 × 20 s',1430,317,94,1,white,'medium',400,2,'c')
  card(im,panel(name,(2230,320,2880,547),17),1430,559,722,1)
  txt(im,'处理过程已加速播放',1430,755,28,1,grey,'cn',380,2,'c')
  return im
 if i<840:
  # Reference frame and the actual first output of this same run, at exactly the same framing.
  u=(t-22.666)/5.334
  w=1580-138*q(t,25.8,28.25)
  new=camera(star(8),1066,3085,w,1070,514)
  old=camera(media('s:L50.png'),533,1542.5,w/2,1070,514)
  r=e(t,23.65,26.53);x=1930-1950*r
  im=old if r<=0 else new
  if 0<r<1:
   im[:,:max(0,k(x))]=old[:,:max(0,k(x))]
  shade(im,'foot',1)
  if 0<r<1:
   line(im,x,0,x,1080,'FFFFFF',2,.95)
   cv.circle(im,(k(x),k(515)),k(26),rgb(white),-1,cv.LINE_AA)
   for sign in [-1,1]:
    line(im,x+sign*7,509,x+sign*13,515,dark,2);line(im,x+sign*7,521,x+sign*13,515,dark,2)
  lower(im,t,22.65,25.28,'01  ×  20 s','单帧 · 屏幕拉伸预览',99,937,49)
  a=f(t,24.61,28,.31,.35)
  txt(im,'08  ×  20 s',1818,867,27,a,gold,'mono',400,2,'r')
  txt(im,'8 帧叠加与精修',1818,940,53,a,white,'cn',490,1,'r')
  return im
 if i<960:
  # Establish the whole darkroom then move the pointer into the detail tab.
  u=e(t,28.5,30.08)
  n='nebula' if t<28.84 else 'zoom' if t<29.38 else 'edit' if t<31 else 'first'
  if n=='nebula':im=camera(nat(n),960,540,1920)
  else:im=cv.resize(nat(n),(W,H),interpolation=cv.INTER_AREA)
  shade(im,'lowerleft',.94)
  lower(im,t,28,32.02,'03    /    DEVELOP','放大，看看星云的亮带',106,843,56)
  p=q(t,28.25,29.34);q0=q(t,29.78,30.91)
  mouse(im,mix(mix(1230,1757,p),1637,q0),mix(mix(500,214,p),318,q0),t,29.38 if t<30 else 31,f(t,28.2,31.8,.2,.31))
  return im
 if i<1080:
  # Live drag: unmodified pointer trace of a 256 pixel backend ROI, with screen-space camera tracking.
  g=e(t,32.56,33.91)
  im=nat('first' if g<1 else 'last').copy()
  if 0<g<1:
   n=round(g*40);im[130:890,335:1395]=media(f'd:drag{n:02d}')
  z=1+.365*q(t,32,32.58)
  cx=960+40*g-116*q(t,32,32.58);cy=540-83*q(t,32,32.58)
  im=camera(im,cx,cy,1920/z)
  shade(im,'lowerleft',.98)
  lower(im,t,31.98,36,'256 × 256 px    /    32-bit','拖动选框，局部试算',94,932,56)
  mx=584+222*g;my=239-80*g
  mouse(im,(mx-cx)*z+960,(my-cy)*z+540,t,32.56,f(t,32.05,34.95,.18,.42),1.04)
  return im
 if i<1160:
  im=back(t)
  u=e(t,36.34,37.54)
  pic=nat('adjusted' if t>=37.54 else 'last').copy()
  # High-DPI separate control take. Arrow keys avoid the overlapping drag tooltip.
  a=pic[180:688,784:1292];card(im,np.dstack((a,roundalpha(508,508,12))),495,530,764,1,12)
  # Focused controls and the patch are both cut from the same take.
  b=cv.resize(pic[236:496,1596:1920],(648,520),interpolation=cv.INTER_CUBIC)
  b[:120]=media(f'r:clean{11-round(11*u):02d}')
  card(im,np.dstack((b,roundalpha(648,520,18))),1396,543,704,1,18)
  txt(im,'调节降噪，检查暗部纹理',1050,901,44,f(t,36,38.68,.31,.23),white,'cn',450,1)
  mouse(im,1044+(268.5+32.6*u)*704/324,355,t,36.35,f(t,36,38.1,.2,.29),1.0)
  return im
 if i<1240:
  im=back(t)
  caption(im,t,38.66,41.36,'04    /    VERSIONS','保留每次尝试','另存新版本，随时回看上一版',106,493,66)
  a=e(t,39.55,39.76)
  card(im,panel('finaledit',(2232,1652,2880,1746),15),1403,524+14*a,777,1-e(t,39.46,39.59))
  card(im,panel('r:history' if t<40.57 else 'r:compare',(0,0,650,422),18),1403,516-26*a,777,a)
  b=q(t,38.68,39.31);c=q(t,39.65,40.51)
  mouse(im,1495-177*b+132*c,686-158*b-73*c,t,39.36 if t<40 else 40.57,f(t,38.68,41.03,.16,.2))
  return im
 if i<1320:
  im=back(t)
  caption(im,t,41.32,44.1,'05    /    EXPORT','成片随时分享','保存 FITS 母片和 16 位 TIFF 成片',103,485,66)
  n='png' if t<42.45 else 'shared'
  a=panel('r:export',(0,0,650,1030),20) if n=='png' else panel('n:'+n,(1596,160,1920,682),10)
  card(im,a,1430,533,574,1,10)
  v=q(t,41.45,42.43)
  mouse(im,1590-95*v,248+230*v,t,42.45,f(t,41.38,43.1,.18,.3))
  return im
 if i<1640:
  start=44 if i<1480 else 1480/30
  a=(t-start)/(160/30)
  if i<1480:
   im=camera(star(92),1032,678,1252-128*a,1273-39*a,523,rot=-1+a*1.7)
   shade(im,'left',.97)
   caption(im,t,44,49.34,'M16    /    EAGLE NEBULA','鹰状星云','92 帧堆栈精修  ·  每帧 20 秒',103,732,75)
  else:
   im=camera(star(92),805,3010,1085+201*a,663+29*a,532,rot=.8-a*1.45)
   shade(im,'right',1)
   caption(im,t,49.33,54.67,'M17    /    OMEGA NEBULA','欧米伽星云','同一幅 92 帧堆栈的另一端',1818,730,72,'r')
  return im
 if i<1760:
  u=(t-54.666)/4
  # Rotate the portrait master into a continuous horizontal field.
  w=2894+125*out(u)
  im=camera(star(92),852,1820,w,960,540,90)
  shade(im,'foot',.8)
  a=f(t,54.68,58.49,.65,.44)
  for name,ix,iy in [('M16',1010,694),('M17',793,3015)]:
   x=960+(iy-1820)*1920/w;y=540-(ix-852)*1920/w
   focus(im,x,y,195-15*u,.52*a,u*.25)
   txt(im,name,x,y+246,29,a,white,'mono',400,4,'c')
  txt(im,'同一视场里的两片星云',960,905,53,a,white,'cn',440,2,'c')
  return blend(im,back(t),e(t,58.03,58.66))
 im=back(t)
 v=t-58.6667;u=out(v/1.4)
 op=1-e(t,63.38,64)
 emblem(im,v+.03,960,278,89,op)
 txt(im,'ASTRA',960,507,142,op*e(v,.13,.75),white,'logo',400,27,'c',.96+.04*u)
 txt(im,'一键成图，细节由你掌控',960,674,43,op*e(v,.54,1.09),white,'cn',400,5,'c')
 a=op*e(v,.78,1.25)
 txt(im,'天文影像  Nocturne  ·  nocturneastro.com/sample-data.html  ·  CC BY 4.0',960,913,26,a,grey,'cn',400,.6,'c')
 txt(im,'ASTRA 叠加、精修及裁切   /   星表  ESA Gaia / DPAC   /   creativecommons.org/licenses/by/4.0/',960,959,23,a,grey,'cn',395,.4,'c')
 return blend(solid(W,'030409'),im,.15+.85*op)
@cache(8)
def raw_tile(n):
 im=media('s:'+n+'.png')
 im=cv.resize(im,(360,640),interpolation=cv.INTER_AREA)
 return np.dstack((im,roundalpha(360,640,14)))

def render(path,w,step=1,crf=15,preset='fast'):
 resolution(w)
 ff=os.environ['FFMPEG'];track=str(next(Path('work/sound').glob('*.wav')))
 cmd=[ff,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS//step),'-i','pipe:0','-i',track,
 '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset',preset,'-crf',str(crf),'-threads','10','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g',str(60//step),'-movflags','+faststart','-c:a','aac','-b:a','256k','-ar','48000','-af','volume=-1.55dB,afade=t=out:st=63.70:d=0.30','-metadata','title=ASTRA | 天文摄影暗房','-metadata','comment=Photography: Nocturne https://nocturneastro.com/sample-data.html CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | ASTRA processing, stacking and crops. ESA Gaia / DPAC. Music: original instrumental score generated with OpenAI Sound.',str(path)]
 t=time.time()
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
  try:
   for i in range(0,N,step):
    im=frames(i)
    pipe.stdin.write(im.tobytes())
    if i%120==0: print(i,'of',N,'elapsed',round(time.time()-t,2),flush=True)
  finally:pipe.stdin.close()
  assert pipe.wait()==0
 print('done',time.time()-t)
def sheet(times,name,w=512,cols=3):
 resolution(w)
 outimg=np.zeros(((H+24)*math.ceil(len(times)/cols),W*cols,3),np.uint8)
 for i,t in enumerate(times):
  im=frames(round(t*30));x=i%cols*W;y=i//cols*(H+24)
  outimg[y:y+H,x:x+W]=im
  cv.putText(outimg,'%.2f'%t,(x+8,y+H+17),cv.FONT_HERSHEY_SIMPLEX,.49,(180,186,214),1,cv.LINE_AA)
 cv.imwrite('review/'+name+'.jpg',outimg,[cv.IMWRITE_JPEG_QUALITY,93])
if __name__=='__main__':
 action=sys.argv[1]
 if action=='sheet':
  sheet([1.9,5.98,7.96,8.58,9.28,10.08,12.22,14.66,17.4,19.36,21,23.45,25.03,27.06,28.88],'first')
  sheet([29.9,31.34,32.2,33.4,34.86,37,39.92,42.2,43.53,46.7,51.95,56.32,59.18,60.8,63.24],'second')
 elif action=='still':
  for val in sys.argv[2:]:
   cv.imwrite('review/t'+val+'.jpg',frames(round(float(val)*FPS)),[cv.IMWRITE_JPEG_QUALITY,94])
 elif action=='draft':render('work/draft.mp4',960,2,19,'veryfast')
 elif action=='master':render('work/candidate.mp4',1920,1,15,'slow')


