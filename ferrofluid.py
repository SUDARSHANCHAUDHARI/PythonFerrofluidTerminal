#!/usr/bin/env python3
"""Terminal twin of ThreeJSFerrofluid; standard library only."""
import argparse, json, math, os, re, select, signal, sys, time, shutil
try:
 import termios, tty
except ImportError: termios=tty=None

# ================================ PAGE ================================
# Scene numbers from index.html lines 192, 202, 204, 254, 275, 333, 352.
POOL_R=2.6
MAG_R=2.0
Y_IDLE,Y_PRESSED,Y_FAR=1.75,1.3,3.2
STRENGTH=1.0
SPIKE=0.45
SPACING=0.26
ROUGHNESS=0.12

def clamp(x,a,b): return min(b,max(a,x))
def smoothstep(a,b,x):
 t=clamp((x-a)/(b-a),0.0,1.0)
 return t*t*(3.0-2.0*t)
def hex_offset(x,z,s):
 r0,r1=s,s*1.7320508
 h0,h1=r0*0.5,r1*0.5
 ax,az=(x%r0)-h0,(z%r1)-h1
 bx,bz=((x-h0)%r0)-h0,((z-h1)%r1)-h1
 return (ax,az) if ax*ax+az*az < bx*bx+bz*bz else (bx,bz)
def f_hash(x,z):
 # GLSL fHash(vec2): fract(vec3(p.xyx)*.1031), then dot.
 qx=(x*0.1031)%1.0; qy=(z*0.1031)%1.0; qz=(x*0.1031)%1.0
 d=qx*(qy+33.33)+qy*(qz+33.33)+qz*(qx+33.33)
 qx+=d; qy+=d; qz+=d
 return ((qx+qy)*qz)%1.0
def field(x,z,mx,mz,strength):
 dx,dz=x-mx,z-mz
 return strength*math.exp(-(dx*dx+dz*dz)/1.3)
def ferro_height(x,z,mx,mz,strength,spike,spacing,t):
 rim=1.0-smoothstep(POOL_R-0.5,POOL_R-0.05,math.hypot(x,z))
 ox,oz=hex_offset(x,z,spacing)
 cx=math.floor((x-ox)*200.0+0.5); cz=math.floor((z-oz)*200.0+0.5)
 fc=field(x-ox,z-oz,mx,mz,strength)
 rise=smoothstep(0.25,0.75,fc)
 prof=max(0.0,1.0-math.hypot(ox,oz)/(spacing*0.5))
 jitter=0.85+0.3*f_hash(cx,cz)
 wob=1.0+0.05*math.sin(t*3.0+f_hash(cx+7.0,cz+7.0)*6.2832)
 spike_h=spike*rise*prof*prof*jitter*wob*(0.6+0.4*min(fc,1.5))
 return (0.32*field(x,z,mx,mz,strength)+spike_h)*rim

class State:
 def __init__(self):
  self.target=[0.0,0.0]; self.pos=[0.0,0.0]; self.y=Y_IDLE
  self.pointer=False; self.pressed=False; self.key=False; self.strength=STRENGTH
  self.time=0.0; self.idle=0.0; self.u_strength=0.0; self.spike=SPIKE; self.spacing=SPACING
  self.rough=ROUGHNESS; self.show=True

def frame(s,dt,still=False):
 dt=min(dt,0.1)
 if not still: s.time+=dt
 if not s.pointer:
  if not still: s.idle+=dt*0.3
  s.target=[math.cos(s.idle)*0.6,math.sin(s.idle)*0.6]
 follow=1.0-math.exp(-dt*8.0)
 s.pos[0]+=(s.target[0]-s.pos[0])*follow
 s.pos[1]+=(s.target[1]-s.pos[1])*follow
 goal=Y_PRESSED if (s.pressed or s.key) else Y_IDLE
 s.y+=(goal-s.y)*(1.0-math.exp(-dt*6.0))
 fg=s.strength*clamp((Y_FAR-s.y)/(Y_FAR-Y_IDLE)*0.9,0.0,1.4)
 s.u_strength+=(fg-s.u_strength)*(1.0-math.exp(-dt*5.0))
 return [s.time,s.idle,s.pos[0],s.pos[1],s.y,s.u_strength,s.spike,s.spacing,s.rough]
# ============================== END PAGE ==============================

RAMP=' .,:-~=+*vxo%#&W@'; MIN_W,MIN_H=40,16; ESC_WAIT=.25
MOUSE_RE=re.compile(r'\x1b\[<(\d+);(\d+);(\d+)([Mm])')
ESC_PREFIX_RE=re.compile(r'\x1b(\[[0-?]*[ -/]*|O)'); CSI_RE=re.compile(r'\x1b(\[[0-?]*[ -/]*[@-~]|O.)')
_pending=''; _pending_at=0.0

def read_keys(fd):
 global _pending,_pending_at
 fresh=''
 while select.select([fd],[],[],0)[0]:
  b=os.read(fd,128)
  if not b: break
  fresh+=b.decode(errors='ignore')
 now=time.monotonic(); carried=_pending; data=carried+fresh; _pending=''; out=[]; i=0
 while i<len(data):
  if data[i]=='\x1b':
   m=MOUSE_RE.match(data,i)
   if m: out.append(('mouse',int(m[1]),int(m[2]),int(m[3]),m[4]=='M')); i=m.end(); continue
   if ESC_PREFIX_RE.fullmatch(data,i):
    since=_pending_at if carried and i==0 else now
    if now-since<ESC_WAIT: _pending=data[i:]; _pending_at=since
    break
   if data.startswith('\x1b[<',i): i+=3; continue
   m=CSI_RE.match(data,i)
   if m:
    seq=m[0]
    arrows={'\x1b[A':'ArrowUp','\x1b[B':'ArrowDown','\x1b[C':'ArrowRight','\x1b[D':'ArrowLeft','\x1bOA':'ArrowUp','\x1bOB':'ArrowDown','\x1bOC':'ArrowRight','\x1bOD':'ArrowLeft'}
    if seq in arrows: out.append(arrows[seq])
    i=m.end(); continue
   out.append('esc')
  else: out.append(data[i])
  i+=1
 return out

def render(s,w,h):
 # Ray-marched orthographic view of the dish. Pixel heights use page ferroHeight and material colours.
 out=[]; ph=(h-2)*2; pw=w
 for py in range(ph):
  z=(py/(ph-1)-0.5)*6.8
  row=[]
  for px in range(pw):
   x=(px/(pw-1)-0.5)*6.8
   d=math.hypot(x,z); floor=(178,170,157)
   if s.show and math.hypot(x-s.pos[0],z-s.pos[1])<0.32:
    edge=math.hypot(x-s.pos[0],z-s.pos[1])/0.32
    v=int(226-70*edge+25*max(0.0,1.0-abs(x-s.pos[0]+0.13)*9.0))
    c=(v,v,min(255,v+4))
   elif d<3.1:
    if d>2.96: c=(135,139,145)
    elif d>2.72: c=(166,169,174)
    elif d>2.6: c=(74,78,85)
    else:
     hh=ferro_height(x,z,s.pos[0],s.pos[1],s.u_strength,s.spike,s.spacing,s.time)
     glow=clamp(hh*1.8,0,0.85); shine=max(0.0,1.0-math.hypot(x-s.pos[0]-0.25,z-s.pos[1]+0.3)*2.0)
     v=int(7+glow*45+shine*120)
     c=(v,int(v*0.99),int(v*1.04))
   else:
    grain=((px*17+py*31)%11)-5; c=tuple(clamp(k+grain,0,255) for k in floor)
   row.append(c)
  out.append(row)
 return out

def text_frame(pix,w,h,lines):
 chars=[]
 for line in lines: chars.append(line[:w].ljust(w))
 n=len(RAMP)-1
 for y in range(h-2):
  row=[]
  for r,g,b in pix[2*y]+pix[2*y+1]: row.append(RAMP[min(n,int((max(r,g,b)/255)*n+0.5))])
  chars.append(''.join(row))
 return '\n'.join(chars)
def ansi_frame(pix,w,h,lines):
 o=['\x1b[H\x1b[2J']
 o.extend(x[:w].ljust(w)+'\r\n' for x in lines)
 for y in range(h-2):
  last=None
  for a,b in zip(pix[2*y],pix[2*y+1]):
   if (a,b)!=last: o.append('\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm▀'%(a+b)) ; last=(a,b)
   else:o.append('▀')
  if y<h-3: o.append('\r\n')
 return ''.join(o)
def status(s,t,w,fps,paused):
 a=('ferrofluid · %s · strength %.2f · height %.2f · spacing %.2f · rough %.2f'%(('magnet' if s.show else 'hidden'),s.strength,s.spike,s.spacing,s.rough))
 b=('t %.1fs · %.0f fps · arrows move · Space press · click aim · Q quit%s'%(t,fps,' · paused' if paused else ''))
 return [a[:w].ljust(w),b[:w].ljust(w)]
def dump(steps,seed):
 s=State(); rows=[]
 for i in range(steps): rows.append(frame(s,1/60));
 print(json.dumps({'frames':rows},separators=(',',':')))
def selftest(control=False):
 s=0.26
 probes=[(-2.1,-1.7),(0.0,0.0),(1.31,-0.42),(2.59,0.01),(0.0,0.15311329072)]
 for x,z in probes:
  ox,oz=hex_offset(x,z,s)
  limit=s/math.sqrt(3.0)+(1e-12 if not control else -0.011)
  assert math.hypot(ox,oz)<=limit, 'hex lattice offset exceeds its circumradius'
 assert abs(field(0,0,0,0,1)-1.0)<1e-15
 assert ferro_height(0,0,0,0,0,0.45,0.26,0)==0.0
 s=State()
 for _ in range(600): frame(s,1/60)
 assert s.time>9.9 and s.u_strength>0.89 and abs(s.pos[0])<=0.6
 print('PASS hex geometry, zero-field height and 600-frame motion')
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--at',type=float); ap.add_argument('--seed',type=int,default=20261220); ap.add_argument('--selftest',action='store_true'); ap.add_argument('--selftest-control',action='store_true'); ap.add_argument('--dump',type=int); ap.add_argument('--bench',type=int,help=argparse.SUPPRESS)
 ap.add_argument('--strength',type=float,default=1.0); ap.add_argument('--height',type=float,default=.45); ap.add_argument('--spacing',type=float,default=.26); ap.add_argument('--roughness',type=float,default=.12); a=ap.parse_args()
 if a.selftest_control:
  try: selftest(True)
  except AssertionError as e: print('FAIL deliberate control caught:',e); return 1
  print('ERROR deliberate control was not caught'); return 0
 if a.selftest: selftest(); return 0
 if a.dump is not None: dump(a.dump,a.seed); return 0
 w=int(os.getenv('COLUMNS','80')); h=int(os.getenv('LINES','24'))
 s=State(); s.strength=a.strength; s.spike=a.height; s.spacing=a.spacing; s.rough=a.roughness
 if a.at is not None:
  if w<MIN_W or h<MIN_H: print('Make the terminal at least 40x16.'); return 0
  for _ in range(int(a.at*60)): frame(s,1/60)
  pix=render(s,w,h); print(text_frame(pix,w,h,status(s,a.at,w,0,False))); return 0
 if a.bench:
  start=time.perf_counter()
  for i in range(a.bench): frame(s,1/30); render(s,120,40)
  fps=a.bench/(time.perf_counter()-start); print('frame rate: %.1f fps'%fps); return 0
 if termios is None or not sys.stdin.isatty(): print('Run in a POSIX terminal at 30x10 or larger.'); return 0
 old=termios.tcgetattr(0); stopped=[False]
 def stop(sig,frm): stopped[0]=True
 signal.signal(signal.SIGTSTP,stop)
 sys.stdout.write('\x1b[?1049h\x1b[?25l\x1b[?1000h\x1b[?1006h'); sys.stdout.flush(); tty.setcbreak(0)
 paused=False; down=False; quit_=False; last=time.monotonic(); tick=last; fps=0
 try:
  while not quit_:
   now=time.monotonic(); dt=min(now-last,.1); last=now
   if stopped[0]: stopped[0]=False; termios.tcsetattr(0,termios.TCSADRAIN,old); os.kill(os.getpid(),signal.SIGSTOP); tty.setcbreak(0)
   for k in read_keys(0):
    if k in ('q','Q','esc'): quit_=True
    elif k==' ': paused=not paused; s.key=not s.key
    elif k=='m': s.show=not s.show
    elif k in ('+','='): s.strength=min(1.5,s.strength+.05)
    elif k=='-': s.strength=max(0,s.strength-.05)
    elif k in ('h','H'): s.spike=min(.9,s.spike+.05)
    elif k in ('j','J'): s.spike=max(.2,s.spike-.05)
    elif k in ('s','S'): s.spacing=min(.4,s.spacing+.01)
    elif k in ('a','A'): s.spacing=max(.18,s.spacing-.01)
    elif k in ('r','R'): s.rough=min(.4,s.rough+.01)
    elif k in ('f','F'): s.rough=max(.02,s.rough-.01)
    elif k=='ArrowLeft': s.target[0]-=.15; s.pointer=True
    elif k=='ArrowRight': s.target[0]+=.15; s.pointer=True
    elif k=='ArrowUp': s.target[1]-=.15; s.pointer=True
    elif k=='ArrowDown': s.target[1]+=.15; s.pointer=True
    elif isinstance(k,tuple) and k[0]=='mouse':
     _,b,x,y,pressed=k
     if b&64: continue
     s.target=[(x-1)/(w-1)*5.2-2.6,(y-3)/(h-3)*5.2-2.6]; s.target[0]=clamp(s.target[0],-2,2); s.target[1]=clamp(s.target[1],-2,2); s.pointer=True; s.pressed=pressed and (b&3)==0
   if not paused: frame(s,dt)
   try: nw,nh=shutil.get_terminal_size((w,h)); w,h=nw,nh
   except OSError: pass
   if w<MIN_W or h<MIN_H: output='\x1b[H\x1b[2JMake the terminal at least 40x16.'
   else: output=ansi_frame(render(s,w,h),w,h,status(s,s.time,w,fps,paused))
   sys.stdout.write(output); sys.stdout.flush()
   if now-tick>=1: fps=1/max(dt,1e-9); tick=now
   time.sleep(max(0,1/30-(time.monotonic()-now)))
 except KeyboardInterrupt: pass
 finally:
  termios.tcsetattr(0,termios.TCSADRAIN,old); sys.stdout.write('\x1b[?1006l\x1b[?1000l\x1b[?25h\x1b[?1049l'); sys.stdout.flush()
 return 0
if __name__=='__main__': raise SystemExit(main())
