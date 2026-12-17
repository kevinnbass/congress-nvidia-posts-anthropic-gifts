"""Cuts the crop of the post out of the picture of X's own public embed of it, at the box record/post.tsv gives, and writes it as a PNG.
Changes no pixel: no scaling, no retouching, no mark (the highlight is drawn by build/build.py over the crop).
Usage: python3 -I -B build/crop.py --embed <the saved picture of the embed> --out <new file>
Refuses a picture whose sha256 is not the one record/post.tsv gives, and a file that exists. Removes nothing."""
import argparse
import hashlib
import io
import sys
from pathlib import Path

from PIL import Image

E = Path(__file__).resolve().parent.parent


def post():
    lines = (E / 'record' / 'post.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')
    return dict(ln.split('\t')[:2] for ln in lines[1:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--embed', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    P = post()
    b = Path(a.embed).read_bytes()
    if hashlib.sha256(b).hexdigest() != P['embed_picture_sha256']:
        sys.exit('crop: refused, not the saved picture of the embed')
    if Path(a.out).exists():
        sys.exit(f'crop: {a.out} exists')
    box = tuple(int(x) for x in P['crop_box'].split(','))
    im = Image.open(io.BytesIO(b)).convert('RGB').crop(box)
    im.save(a.out, 'PNG')
    print(f'crop: {im.size[0]} by {im.size[1]} pixels from the box {P["crop_box"]}')


if __name__ == '__main__':
    main()
