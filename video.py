from PIL import Image,ImageDraw,ImageFont
import os,subprocess,random,numpy as np,wave,math
W,H,FPS,D=1080,1920,30,5
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
e=os.environ.get
S=[(e('TITRE') or "رمضان قرّب",["حضّرت روحك","ولا مازلت؟"])]
for k,d in enumerate(["القرآن: صفحة في النهار | أما كل يوم","الصلاة: في وقتها | ابدا بالصعيبة","الصيام: إذا صحتك تسمح | الاثنين والخميس"],1):
    t,_,l=(e(f'P{k}') or d).partition(':');S.append((t.strip(),[x.strip() for x in l.split('|') if x.strip()][:3]))
S.append((e('QUESTION') or "بأي وحدة تبدا؟",["اكتبها في التعليقات","وابعثو لمن تحب"]))
def txt(s,z,c):
    f=ImageFont.truetype(F,z,layout_engine=ImageFont.Layout.RAQM)
    while f.getlength(s,direction='rtl')>1000:z-=4;f=ImageFont.truetype(F,z,layout_engine=ImageFont.Layout.RAQM)
    im=Image.new('RGBA',(W,int(z*1.8)));g=ImageDraw.Draw(im)
    g.text((W/2+4,im.height/2+4),s,font=f,fill=(0,0,0,170),anchor='mm',direction='rtl');g.text((W/2,im.height/2),s,font=f,fill=c,anchor='mm',direction='rtl');return im
T=[[txt(t,100,(255,205,90))]+[txt(l,72,(255,255,255)) for l in ls] for t,ls in S]
y=np.linspace(0,1,H)[:,None,None];bg=Image.fromarray(np.repeat((np.array([8,12,40])*(1-y)+np.array([70,35,75])*y).astype(np.uint8),W,1))
random.seed(3);stars=[(random.randrange(W),random.randrange(1100),random.random()*6) for _ in range(110)]
os.makedirs('site',exist_ok=True)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
for n in range(len(S)*D*FPS):
    i,t=n//(D*FPS),(n%(D*FPS))/FPS;T0=n/FPS
    im=bg.copy();g=ImageDraw.Draw(im)
    for x,yy,ph in stars:
        r=2+1.5*math.sin(T0*2+ph);g.ellipse((x,yy,x+r,yy+r),fill=(230,230,255))
    cy=300+12*math.sin(T0)
    g.ellipse((420,cy-120,660,cy+120),fill=(255,205,90));g.ellipse((485,cy-155,725,cy+85),fill=bg.getpixel((600,int(cy))))
    for k in range(9):
        x=k*135-20;h=130+(k%3)*60
        g.rectangle((x,H-h,x+136,H),fill=(10,8,24));g.pieslice((x+25,H-h-55,x+110,H-h+45),180,360,fill=(10,8,24))
    for k,a in enumerate(T[i]):
        e=max(0,min((t-k*.5)/.6,1));e*=min(1,(D-t)/.4);ea=1-(1-e)**3
        if ea>0:
            m=a.copy();m.putalpha(m.getchannel('A').point(lambda v:int(v*ea)))
            im.paste(m,(0,int((650 if k==0 else 720+k*170)+50*(1-ea))),m)
    p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
sr=44100;out=np.zeros(sr*len(S)*D)
for i,ch in enumerate([(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7),(164.8,196,246.9),(220,261.6,329.6)]):
    t=np.arange(sr*D)/sr;env=np.minimum(1,t/1.2)*np.minimum(1,(D-t)/1.2)
    seg=sum(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t) for f in ch)*env*.09
    for j in range(10):
        tt=t[:sr//2];a=j*sr//2;seg[a:a+len(tt)]+=.12*np.sin(2*np.pi*ch[j%3]*2*tt)*np.exp(-6*tt)*np.minimum(1,tt*100)
    out[i*sr*D:(i+1)*sr*D]=seg
w=wave.open('a.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out/abs(out).max()*20000).astype(np.int16).tobytes());w.close()
subprocess.run('ffmpeg -y -loglevel error -i v.mp4 -i a.wav -c:v copy -c:a aac -shortest site/video.mp4',shell=True,check=True)
name: subprocess.run
on:
  workflow_dispatch:
    inputs:
      titre: {description: "العنوان"}
      p1: {description: "نقطة 1 (عنوان: سطر | سطر)"}
      p2: {description: "نقطة 2"}
      p3: {description: "نقطة 3"}
      question: {description: "السؤال في الآخر"}
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  build:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y ffmpeg fonts-dejavu-core libfribidi0
      - run: pip install pillow==11.3.0 numpy==2.2.6
      - run: python video.py
        env:
          TITRE: ${{ inputs.titre }}
          P1: ${{ inputs.p1 }}
          P2: ${{ inputs.p2 }}
          P3: ${{ inputs.p3 }}
          QUESTION: ${{ inputs.question }}
      - uses: actions/upload-pages-artifact@v3
        with: {path: site}
      - uses: actions/deploy-pages@v4
