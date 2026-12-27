"""Make a silent master or mux a separately supplied score. No network or UI."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import imageio_ffmpeg
from geometry import COUNT, FPS
from render import Screen


def encode(target, width=3840, steps=84, samples=4, stride=1, crf=14,
           start=0, stop=COUNT, threads=4):
    if width%32 or width<640 or FPS%stride or not 0<=start<stop<=COUNT:
        raise ValueError("Check dimensions, stride or frame range")
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    screen=Screen(width,steps,samples,hud=True)
    temp=target.with_suffix('.part.mp4')
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-nostdin','-y',
         '-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{width*9//16}',
         '-r',str(FPS//stride),'-i','pipe:0','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv',
         '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
         '-c:v','libx264','-preset','veryfast','-crf',str(crf),'-threads',str(threads),
         '-g',str(2*FPS//stride),'-movflags','+faststart','-metadata','title=LIMEN | A universe in eight events',str(temp)]
    print(json.dumps(dict(gpu=screen.c.info['GL_RENDERER'],width=width,steps=steps,
                         samples=samples,crf=crf,frames=[start,stop,stride],fps=FPS//stride)),flush=True)
    tick=time.perf_counter()
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i,f in enumerate(range(start,stop,stride)):
            img=screen.draw(f)
            err=screen.c.error
            if err!='GL_NO_ERROR':
                raise RuntimeError(f'frame {f} {err}')
            proc.stdin.write(img)
            if i%60==0:
                print(f,round(time.perf_counter()-tick,2),'elapsed seconds',flush=True)
    finally:
        proc.stdin.close()
        result=proc.wait()
    if result:
        raise RuntimeError(f'encoder status {result}')
    os.replace(temp,target)
    print(target.name, target.stat().st_size, 'bytes', round(time.perf_counter()-tick,2),'seconds',flush=True)


def mux(video,score,output):
    if output.exists():
        raise FileExistsError(output)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-n','-i',str(video),'-i',str(score),
                    '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000',
                    '-af',("apad,atrim=duration=84,highpass=f=25,"
                           "volume='if(lt(t,18),2.4,if(lt(t,22),2.4-0.3*(t-18),if(lt(t,60),1.2,1.2-0.45*min(1,(t-60)/3))))':eval=frame,"
                           "afade=t=in:st=0:d=0.5,afade=t=out:st=74:d=9.5"),
                    '-movflags','+faststart',str(output)],check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',type=Path)
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--steps',type=int,default=84)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--stride',type=int,default=1)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=COUNT)
    p.add_argument('--threads',type=int,default=4)
    p.add_argument('--mux',type=Path,nargs=2,metavar=('SILENT_FILM','AUDIO'))
    args=p.parse_args()
    pair=vars(args).pop('mux')
    if pair:
        mux(*pair,args.target)
    else:
        encode(**vars(args))
