"""Fixed-width drawing primitives shared across the four drawings."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageColor
from data import RANKS, RULES, RANKED, check

# One color and typography table shared by all four versions.
PAPER, INK, BODY, MUTED, HAIR = '#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
ACCENT, EMPHASIS = '#c96442','#9a3e20'
# The secondary dots are the muted ink at 39% on the paper.
FAINT_DOT = '#' + ''.join(f'{round(a*.61+b*.39):02x}' for a,b in
                         zip(ImageColor.getrgb(PAPER), ImageColor.getrgb(MUTED)))
SERIF, SANS = 'newsreader','inter'
FONTS = Path(__file__).resolve().parents[1] / 'fonts'
BOLD, BODY_WEIGHT, KICKER, MEDIUM, LABEL = 650, 450, 600, 500, 550
OPTICAL = {SERIF:30,SANS:14}
W, H, LEFT, RIGHT = 1800,1980,82,1718
SCALE = 2
FOOT_RULE = 1666
MIN_FONT = 43
ELEMENTS = ('figure','element_id','kind','text','value','rests_on','read_from')


@lru_cache(maxsize=160)
def font(family, weight, size):
    f = ImageFont.truetype(str(FONTS / (family+'.woff2')), size*SCALE)
    axes = f.get_variation_axes()
    check(len(axes)==2 and {a['name'].lower() for a in axes}=={b'weight',b'optical size'},'font axes changed')
    f.set_variation_by_axes([weight if a['name'].lower()==b'weight' else OPTICAL[family] for a in axes])
    return f


def coord(v):
    return int(round(v*SCALE))


def bounds(points):
    return tuple(coord(x) for x in points)


def source(ref):
    if ref.startswith(RANKS):
        sources = 'G-OP2-MIDDLE-COMPANY'
    elif ref.startswith(RULES):
        sources = 'G-OP1-RULES, G-OP1-LIMITS, G-REPO-EMPLOYEE-LINES-01 through G-REPO-EMPLOYEE-LINES-04'
    else:
        sources = 'G-OP1-CARD-ROWS, G-OP1-PER-COMPANY-CORRECTED'
    if 'G-OP1-LIMITS' in ref and 'G-OP1-LIMITS' not in sources:
        sources += ', G-OP1-LIMITS'
    return sources


class Card:
    def __init__(self, ident):
        self.ident = ident
        self.im = Image.new('RGB',(W*SCALE,H*SCALE),PAPER)
        self.canvas = ImageDraw.Draw(self.im)
        self.elements = []
        self.keys = set()
        self.boxes = {}
        self.marks = {}
        self.colors = {}
        self.sizes = {}

    def add(self, key, kind, text, value, ref, xy, color):
        check(key not in self.keys, 'element repeated '+key)
        self.keys.add(key)
        self.elements.append((self.ident,key,kind,text,value,ref,source(ref)))
        self.colors[key]=color
        if kind!='text':
            self.marks[key]=(kind,xy)
        return key

    def text(self,key,words,x,cy,size,*,face=SANS,weight=BODY_WEIGHT,color=INK,side='left',width=None,
             small=None,ref=RANKED,letter=0):
        """Visual ink aligned to x and centered vertically on cy. Never squeeze horizontally."""
        if width is None:
            width = RIGHT-LEFT
        if small is None:
            small = size
        check(small>=MIN_FONT,'small type: '+key)
        check(words and not words.isspace(),'missing text '+ key)
        def measure(s):
            f = font(face,weight,s)
            opts={'features':['tnum']} if face==SANS else {}
            rect=f.getbbox(words,anchor='ls',**opts)
            tw=rect[2]-rect[0]
            if letter:
                tw=sum(f.getlength(t,**opts) for t in words)+letter*SCALE*(len(words)-1)
            return f,opts,rect,tw
        f,opts,rect,tw=measure(size)
        if tw>width*SCALE and small<size:
            size=max(small,int(size*(width*SCALE)/tw))
            f,opts,rect,tw=measure(size)
        check(tw<=width*SCALE+2, f'{self.ident} {key}: text {tw/SCALE:.0f} > {width} at {size}: {words}')
        left=coord(x)-round(tw*dict(left=0,right=1,center=0.5)[side])
        baseline=coord(cy)-round((rect[1]+rect[3])/2)
        text_x=left-rect[0]
        if not letter:
            self.canvas.text((text_x,baseline),words,anchor='ls',font=f,fill=color,**opts)
        else:
            for t in words:
                self.canvas.text((round(text_x),baseline),t,anchor='ls',font=f,fill=color,**opts)
                text_x+=f.getlength(t,**opts)+coord(letter)
        box=tuple(v/SCALE for v in (left,baseline+rect[1],left+tw,baseline+rect[3]))
        self.boxes[key]=box
        self.sizes[key]=size
        self.add(key,'text',words,'-',ref,box,color)

    def circle(self,key,x,y,r,color,ref,value):
        self.canvas.ellipse(bounds([x-r,y-r,x+r,y+r]),fill=color)
        self.add(key,'legend' if key.startswith('key.') else 'dot','-',value,ref,(x,y,r),color)

    def line(self,key,x0,y0,x1,y1,color,thick,ref=RANKED,value='-',kind='rule'):
        self.canvas.line(bounds([x0,y0,x1,y1]),fill=color,width=max(1,coord(thick)))
        self.add(key,kind,'-',value,ref,(x0,y0,x1,y1,thick),color)

    def rule(self,key,y):
        self.line(key,LEFT,y,RIGHT,y,HAIR,3)

    def masthead(self,study):
        self.text('kicker','EMPLOYEE GIFTS & CONGRESS',LEFT,65,44,weight=KICKER,color=MUTED,
                  letter=4,width=1220,ref=RULES+' rules 1–5')
        self.text('period',f'{study.start.year}–{str(study.end.year)[2:]}',RIGHT,65,44,weight=KICKER,
                  color=BODY,side='right',ref=RULES+' rules 5–6')
        self.rule('head.rule',117)

    def title(self,words,ys,size,ref):
        check(len(words)==len(ys),'heading line count')
        for i,(s,y) in enumerate(zip(words,ys),1):
            self.text('title.'+str(i),s,LEFT,y,size,face=SERIF,weight=BOLD,ref=ref)

    def foot(self,study):
        self.rule('foot.rule',FOOT_RULE)
        foot=[
            f'The study counts {study.first.own.size} AnthroPAC recipients after refunds.',
            'The overlap alone cannot show coordination.',
            f'FEC · {study.roster} members on Nov. {study.roster_date.day}, {study.roster_date.year}. Includes joint fundraisers.',
            f'Since Jan. {study.start.day}, {study.start.year} · PACs to Nov. {study.end.day}, gift files through Dec. {study.archive.day}, {study.archive.year}.'
        ]
        refs=[study.first.ref+' pac_recipients, G-OP1-LIMITS item 6',
              RULES+' G-OP1-LIMITS opening sentence',
              RULES+' rules 1, 4',RULES+' rules 5–6, G-OP1-LIMITS item 3']
        for n,(s,y) in enumerate(zip(foot,(1722,1784,1851,1914))):
            self.text('foot.'+str(n+1),s,LEFT,y,46 if n<2 else 44,weight=BOLD if n<2 else BODY_WEIGHT,
                      color=BODY,small=43,ref=refs[n])

    def image(self):
        return self.im.resize((W,H),Image.Resampling.LANCZOS)
