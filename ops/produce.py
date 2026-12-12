"""Render an internal review copy from the authorized original. No external audio or upload."""
import sys,hashlib,subprocess as sp, json,wave,re,tempfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
src=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
if hashlib.sha256(src.read_bytes()).hexdigest()!='bb84a3449d2e6f61aee68b59dd1e8f7415c3b3b7f0aee91166f4ed3c3b9326e8':raise ValueError('Unexpected source')
sr=44100
a=np.zeros((sr*12,2))
rng=np.random.default_rng(352)
def note(beat,key,dur,vol,kind='keys',pan=0):
    i=round(beat*sr/2);t=np.arange(min(len(a)-i,int(sr*dur)))/sr
    f=440*2**((key-69)/12);p=2*np.pi*t*f
    if kind=='keys':s=(np.sin(p+.6*np.sin(2*p)*np.exp(-7*t))+.18*np.sin(2.005*p))*np.exp(-3*t)
    if kind=='bell':s=(np.sin(p)+.24*np.sin(3.01*p)+.1*np.sin(5.01*p))*np.exp(-5*t)
    if kind=='bass':s=(np.sin(p)+.32*np.sin(2*p)+.14*np.sin(3*p))*np.exp(-2.4*t)
    if kind=='kick':s=np.sin(2*np.pi*(51*t+2.9*(1-np.exp(-36*t))))*np.exp(-13*t)
    if kind in ('hat','snare'):
        n=rng.normal(size=len(t));s=(n-.92*np.roll(n,1))*np.exp(-t*(63 if kind=='hat' else 23))*.48
        if kind=='snare':s+=.32*np.sin(2*np.pi*198*t)*np.exp(-25*t)
    s*=vol*np.minimum(1,t*450)*np.clip((dur-t)*40,0,1)
    a[i:i+len(t)]+=s[:,None]*np.array([1-pan,1+pan])
for b,(root,ch) in enumerate([(41,[57,60,64,67]),(40,[55,59,62,67]),(38,[53,57,60,64]),(43,[53,57,59,62]),(41,[57,60,64,67]),(36,[55,59,62,64])]):
    o=4*b
    for j,k in enumerate(ch):
        for d in [0,1.75,3.5] if b!=5 else [0,1.5]:note(o+d+.018*j,k,.83,.095,pan=(j-1.5)*.15)
    for d,k in [(0,root),(.75,root+12),(2,root),(2.75,root+7)]:note(o+d,k,.35,.29,'bass')
    for d in [0,1.5,2.5]:note(o+d,0,.32,.52,'kick')
    for d in [1,3]:note(o+d,0,.2,.25,'snare')
    for j in range(8):note(o+.5*j+.025*(j%2),0,.09,.057 if j%2 else .024,'hat',.25*(-1)**j)
    for j,k in enumerate([[76,79,81,84],[83,79,76],[72,76,77,81],[79,74,71],[76,79,81,84],[83,79,76,72]][b]):
        beat=o+[.5,1.25,2,3][j];note(beat,k,.68,.13,'bell',-.12);note(beat+.375,k,.49,.04,'bell',.45)
a=np.tanh(a*1.32);a[-19000:]*=np.linspace(1,0,19000)[:,None]
with tempfile.TemporaryDirectory() as tmp:
    wd=Path(tmp)
    with wave.open(str(wd/'music.wav'),'wb') as w:
        w.setparams((2,2,sr,0,'NONE',''));w.writeframes((a*29200).astype('<i2').tobytes())
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
    for j,title in enumerate(['Váy chấm bi phối túi gì?','Đi cà phê  ·  Túi kem','Tiệc tối  ·  Túi đen','Chọn size theo ngực và eo']):
        im=Image.new('RGB',(1080,1920),'#fff8f2');d=ImageDraw.Draw(im)
        def label(y,txt,size,bold=False):
            f=ImageFont.truetype(font+('-Bold' if bold else '')+'.ttf',size)
            if d.textlength(txt,font=f)>1020:raise ValueError('overflow')
            d.text((540,y),txt,font=f,fill='#632136',anchor='mm')
        label(67,'N H I   S T U D I O      /      0'+str(j+1),27,True);label(150,title,57,True)
        label(1758,['Nơ đen làm điểm nhấn','Chọn túi trơn để cân bằng họa tiết','Nhắc lại màu nơ bằng túi nhỏ','Đối chiếu bảng size của shop'][j],36)
        label(1832,'Gợi ý phối đồ  ·  Tiếp thị liên kết',27)
        im.save(wd/f'p{j}.png')
    inputs=['ffmpeg','-v','error','-y','-i',str(src),'-i','music.wav']
    filters=[]
    for j,start in enumerate([2,5,8,11]):
        inputs+=['-loop','1','-framerate','30','-i',f'p{j}.png']
        filters.append(f'[0:v]trim=start={start}:duration=3,setpts=PTS-STARTPTS,fps=30,scale=828:1472:flags=lanczos,setsar=1[v{j}];[{j+2}:v][v{j}]overlay=126:218:shortest=1,format=yuv420p[o{j}]')
    filters.append(''.join(f'[o{i}]' for i in range(4))+'concat=n=4:v=1:a=0[v]')
    sp.run(inputs+['-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map','[v]','-map','1:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-t','12',str(out)],cwd=wd,check=True)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams']
    assert len(info)==2 and info[0]['width']==1080 and info[0]['height']==1920 and all(abs(float(s['duration'])-12)<.1 for s in info)
    log=sp.run(['ffmpeg','-xerror','-i',str(out),'-af','volumedetect','-f','null','-'],capture_output=True,text=True,check=True).stderr
    mean=float(re.search(r'mean_volume: (-?[\d.]+)',log)[1])
    assert -32<mean<-9
    print('REVIEW ONLY',mean,'dB',out.stat().st_size,'bytes',hashlib.sha256(out.read_bytes()).hexdigest())
