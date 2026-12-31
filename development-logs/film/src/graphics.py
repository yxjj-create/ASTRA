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
 if n.startswith('s:'):path='work/stills/'+n[2:]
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
 txt(im,tag,x,y-98,25,op,gold,'mono',400,2,align)
 if align=='l':line(im,x,y-59,x+86*u,y-59,gold,2,op*.95)
 txt(im,title,x,y,size,op,white,'cn',540,1.2,align)
 if sub:txt(im,sub,x,y+92,35,op*e(t,a+.18,a+.64),grey,'cn',375,1,align)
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

