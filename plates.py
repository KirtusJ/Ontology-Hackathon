"""Print plates from the same GL scene, without screen text or a video codec."""
import argparse
from pathlib import Path
from render import Screen

DIR = Path(__file__).resolve().parent / "build" / "plates"
# Names are source frame numbers, identical to those in the silent master.
SMALL = [153, 205, 300, 620, 893, 900, 907, 948, 1080, 1140, 1380,
         1440, 1574, 1620, 1770, 2200, 2315, 2367]
LARGE = [500, 830, 982, 1185, 1260, 1315, 2050, 2260]

def make(proof=False):
    folder = DIR / "proof" if proof else DIR
    folder.mkdir(exist_ok=True, parents=True)
    for batch,w in [(SMALL,1536),(LARGE,3840)]:
        missing = [f for f in batch if not (folder/f'{f}.png').is_file()]
        if not missing:
            continue
        s = Screen(768 if proof else w,steps=54 if proof else 84)
        for n in missing:
            im=s.image(n)
            error=s.c.error
            if error!='GL_NO_ERROR':
                raise RuntimeError(error)
            im.save(folder/f'{n}.png',compress_level=3)
            print(n,w,flush=True)
        s.c.release()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--proof',action='store_true')
    make(parser.parse_args().proof)
