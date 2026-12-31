from pathlib import Path
p=Path('src/film.py')
s=p.read_text()
def sub(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
def section(a,b,c):
 global s
 lo=s.index(a);hi=s.index(b,lo)
 s=s[:lo]+c+'\n'+s[hi:]
sub("if n.startswith('s:'):path=","if n.startswith('r:'):path='work/reshoot/'+n[2:]+'.png'\n elif n.startswith('s:'):path=")
section('  x=mix(960,1390,a)','  caption(im,t,8.29',"""  z=mix(1572/2880,795/650,a)
  cx=mix(960,1390-1115*z,a)
  cy=mix(540,515+299*z,a)
  if t<8.89:put(im,panel('inspect',(0,0,2880,1800),24),cx,cy,1-e(a,.17,.85),'c',z)
  xp=cx+1115*z;yp=cy-299*z
  card(im,panel('inspect' if t<9.34 else 'analysing' if t<10.12 else 'analysis',(2230,320,2880,882),21),xp,yp,650*z,e(a,0,.22))""")
sub("caption(im,t,8.29,10.88","caption(im,t,8.47,10.88")
sub('mix(896,723,m)','mix(896,718,m)')
section("  pic=panel('starsoff'",'  mouse(im,mix(300,mx,m)',"""  name='starsoff' if t<14 else 'stars'
  pic=panel(name,(688,144,1608,1240),23)
  card(im,pic,610,541,752)
  card(im,panel(name,(3,88,73,432),13),145,542,84,1,13)
  caption(im,t,13.33,16.04,'STAR DETECTION','检查星点','蓝圈标出星点，黄框提示可能的拖线',1080,495,69)
  m=q(t,13.34,14);mx=145;my=573""")
sub("media('s:L50.png'),1066,3085,w,1070,514","media('s:L50.png'),533,1542.5,w/2,1070,514")
sub('w=1580-138*u','w=1580-138*q(t,25.8,28.25)')
sub('z=1+.29*q(t,32,32.58)','z=1+.365*q(t,32,32.58)')
sub('cx=960+60*g-50*q(t,32,32.58);cy=540-86*q(t,32,32.58)','cx=960+40*g-116*q(t,32,32.58);cy=540-83*q(t,32,32.58)')
sub("pic=nat('adjusted' if t>=37.94 else 'last').copy()","pic=nat('adjusted' if t>=37.54 else 'last').copy()")
sub("  if 0<u<1:pic[232:296,1596:1920]=nat(f'slide{round(20*u):02d}')","  # High-DPI separate control take. Arrow keys avoid the overlapping drag tooltip.")
sub("  b=pic[236:496,1596:1920]\n  card(im,np.dstack((b,roundalpha(324,260,9))),1396,543,704,1,9)","  b=media('r:roi').copy();b[:120]=media(f'r:clean{round(21*u):02d}')\n  card(im,np.dstack((b,roundalpha(648,520,18))),1396,543,704,1,18)")
sub('w=3000+420*out(u)','w=2820+199*out(u)')
sub("同一片星空，两座星云","一个视场，两片星云")
sub("  b=q(t,39,40.25)","  b=q(t,39,40.02)")
sub("panel('history',(2230,384,2880,806),18)","panel('r:history' if t<40.05 else 'r:compare',(0,0,650,422),18)")
sub("  mouse(im,1320+195*b,789-350*b,t,None,f(t,38.75,41.24,.23,.25))","  mouse(im,1320+133*b,789-352*b,t,40.05,f(t,38.75,40.74,.23,.25))")
sub("  a=panel('n:'+n,(1596,160,1920,690),10)","  a=panel('r:export',(0,0,650,1030),20) if n=='png' else panel('n:'+n,(1596,160,1920,682),10)")
sub("284+183*v","248+230*v")
p.write_text(s)
