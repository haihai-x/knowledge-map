"""Draw a knowledge flow from UTF-8 JSON. SVG uses Python only, PNG adds Pillow."""
import argparse
import json
import os
import re
import unicodedata
from functools import lru_cache
from html import escape
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

W, MARGIN, GAP, GUTTER = 1180, 58, 48, 32
PAPER, INK, BODY, MUTED = '#F6F6F0', '#102F32', '#2F464A', '#506667'
TEAL, BLUE, PLUM = '#076961', '#27578F', '#755086'
AMBER, ARROW, WHITE = '#935014', '#386762', '#FFFFFF'
FONT_STACK = "'Microsoft YaHei','PingFang SC','Noto Sans CJK SC','Source Han Sans SC','WenQuanYi Micro Hei',sans-serif"
S = 2


def find_fonts():
    if not Image:
        return None
    windows = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    linux = Path('/usr/share/fonts/opentype/noto')
    for a, b in [
        (os.environ.get('MAP_FONT'), os.environ.get('MAP_FONT_BOLD')),
        (windows / 'msyh.ttc', windows / 'msyhbd.ttc'),
        (linux / 'NotoSansCJK-Regular.ttc', linux / 'NotoSansCJK-Bold.ttc'),
        ('/System/Library/Fonts/PingFang.ttc', None),
        ('/usr/share/fonts/truetype/wqy/wqy-microhei.ttc', None),
    ]:
        if a and Path(a).is_file():
            return str(a), str(b or a)
    return None


FONTS = find_fonts()


@lru_cache(None)
def font(size, bold):
    return ImageFont.truetype(FONTS[int(bold)], S * size)


def width(s, size, bold=False):
    if FONTS:
        f = font(size, bold)
        return f.getlength(s) / S if hasattr(f, 'getlength') else f.getsize(s)[0] / S
    return size * sum(1 if unicodedata.east_asian_width(c) in 'WFA' else
                      .38 if c == ' ' else .94 if c in 'MW@%' else .68 for c in s)


def wrap(s, limit, size, bold=False):
    """Prefer whole words, keep trailing punctuation with the preceding word."""
    lines = []
    for part in s.strip().splitlines():
        start = len(lines)
        part = part.strip()
        line = ''
        for word in re.findall(r"[A-Za-z0-9]+(?:[.,:/-][A-Za-z0-9]+)*%?|.", part):
            pieces = [word] if width(word, size, bold) <= limit - size else list(word)
            for token in pieces:
                if line and width(line + token, size, bold) > limit - size:
                    if token in '，。！、？；：）》】,.!?)':
                        line += token
                        token = ''
                    lines.append(line.rstrip())
                    line = ''
                line = (line + token).lstrip()
        if line:
            lines.append(line)
        # Balance short CJK paragraphs without breaking numbers, words or formulas.
        count = len(lines)-start
        if (count>1 and len(lines[-1])<=2 and
                re.fullmatch(r'[\u3400-\u9fff、，。？！]+',part)):
            balanced = []
            for remaining in range(count,1,-1):
                n = (len(part)+remaining//2)//remaining
                if not 0 < n < len(part):
                    break
                if part[n] in '、，。？！':
                    n += 1
                elif n>1 and part[n-1] in '与和或及':
                    n -= 1
                balanced.append(part[:n])
                part = part[n:]
            balanced.append(part)
            if len(balanced)==count and all(t and width(t,size,bold)<=limit for t in balanced):
                lines[start:] = balanced
    return lines


class Canvas:
    """Keep the PNG and SVG versions on the same coordinate grid."""
    def __init__(self, height, title, desc, page_width=W, lang="zh-CN"):
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_width}" height="{height}" '
                    f'viewBox="0 0 {page_width} {height}" font-family="{FONT_STACK}" xml:lang="{escape(lang)}">',
                    f'<title>{escape(title)}</title><desc>{escape(desc)}</desc>']
        self.img = Image.new('RGB', (page_width*S, height*S), PAPER) if FONTS else None
        self.pen = ImageDraw.Draw(self.img) if self.img else None
        self.rect(0, 0, page_width, height, PAPER)

    def rect(self, x, y, w, h, fill, r=0, border=None):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                        f'fill="{fill}" stroke="{border or "none"}" stroke-width="1.5"/>')
        if self.pen:
            self.pen.rounded_rectangle((x*S, y*S, (x+w)*S, (y+h)*S), r*S,
                                       fill=fill, outline=border, width=3)

    def path(self, pts, color, stroke=0):
        points = ' '.join(f'{x},{y}' for x,y in pts)
        xy = [(x*S, y*S) for x,y in pts]
        if stroke:
            self.svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                            f'stroke-width="{stroke}" stroke-linejoin="round"/>')
            if self.pen:
                self.pen.line(xy, color, stroke*S, joint='curve')
        else:
            self.svg.append(f'<polygon points="{points}" fill="{color}"/>')
            if self.pen:
                self.pen.polygon(xy, color)

    def text(self, x, y, s, size, color=INK, bold=False):
        base = y + size
        self.svg.append(f'<text x="{x}" y="{base}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" fill="{color}">{escape(s)}</text>')
        if self.pen:
            self.pen.text((x*S,base*S), s, font=font(size,bold), fill=color, anchor='ls')

    def lines(self, x, y, lines, size, leading, color=INK, bold=False):
        for line in lines:
            self.text(x, y, line, size, color, bold)
            y += leading
        return y

    def save(self, prefix):
        prefix.parent.mkdir(parents=True, exist_ok=True)
        svg = Path(str(prefix)+'.svg')
        svg.write_text('\n'.join(self.svg+['</svg>']), encoding='utf-8')
        print(svg)
        if self.img:
            png = Path(str(prefix)+'.png')
            self.img.save(png)
            print(png)
        else:
            print('SVG only. PNG needs Pillow and a font. Set MAP_FONT to a local font file.')


def emblem(c, x, y):
    """A small open book with a branching reading path."""
    c.rect(x+22,y+2,142,142,'#D8EBE2',71)
    for side in (-1,1):
        def leaf(points, color, stroke=0):
            c.path([(x+93+side*a, y+b) for a,b in points], color, stroke)
        leaf([(0,109),(78,89),(89,130),(15,146),(0,146)],TEAL)
        page = [(0,101),(27,89),(68,82),(79,122),(32,131),(0,144)]
        leaf(page,WHITE)
        leaf(page+[page[0]],INK,3)
        for offset in (0,10):
            leaf([(12,108+offset),(33,100+offset),(57,96+offset)],'#80AEA1',3)
    c.path([(x+93,y+99),(x+93,y+58),(x+52,y+58),(x+52,y+32)],TEAL,4)
    c.path([(x+93,y+58),(x+134,y+58),(x+134,y+23)],TEAL,4)
    for u,v,r,color in [(52,29,11,TEAL),(134,22,14,'#ED984A'),(93,58,8,INK)]:
        c.rect(x+u-r,y+v-r,2*r,2*r,color,r)


def connect(c, starts, ends, y, space):
    mid = y+space//2
    for x in starts:
        c.path([(x,y),(x,mid+1)], ARROW, 4)
    if len(starts+ends)>2:
        c.path([(min(starts+ends),mid),(max(starts+ends),mid)], ARROW, 4)
    for x in ends:
        bottom = y+space-3
        c.path([(x,mid-1),(x,bottom-10)], ARROW, 4)
        c.path([(x-9,bottom-13),(x+9,bottom-13),(x,bottom)], ARROW)


def require(obj, *names):
    if not isinstance(obj, dict):
        raise ValueError('Expected an object')
    for key in names:
        if not isinstance(obj.get(key), str) or not obj[key].strip():
            raise ValueError('Missing or empty text field: '+key)


class Node:
    def __init__(self, item, x, w, color, labels):
        require(item, 'tag', 'title', 'focus')
        self.x, self.w, self.color, self.tag = x, w, color, item['tag']
        self.dark = item.get('highlight',False)
        self.badge = int(width(self.tag,21,True)) + 32
        if self.badge > w-210:
            raise ValueError('Use a shorter tag: '+self.tag)
        self.stack = w < 400 or w-80-self.badge < 230
        self.head = wrap(item['title'], w-56 if self.stack else w-80-self.badge, 28, True)
        self.focus = wrap(item['focus'], w-56, 24)
        self.check = wrap(item.get('check',''), w-56, 23, True)
        self.pre = wrap(item.get('before',''), w-94, 22)
        self.h = 26 + len(self.head)*40 + 10 + len(self.focus)*36 + 22
        if self.stack:
            self.h += 51
        if self.check:
            self.h += 20 + 35*len(self.check)
        if self.pre:
            self.h += 72 + 33*len(self.pre)
        self.label = labels['before']

    def draw(self, c, y, extra):
        x, w, dark, accent = self.x, self.w, self.dark, self.color
        c.rect(x,y,w,self.h+extra,INK if dark else WHITE,20,None if dark else '#C7D8D2')
        x += 28
        y += 24
        c.rect(x,y,self.badge,41,'#BEECD4' if dark else accent,10)
        c.text(x+16,y+6,self.tag,21,INK if dark else WHITE,True)
        hx = x if self.stack else x+self.badge+18
        y = c.lines(hx,y+(51 if self.stack else 0),self.head,28,40,WHITE if dark else INK,True)+12
        if self.pre:
            h = 56 + 33*len(self.pre)
            c.rect(x,y,w-56,h,'#FFF1D9',12)
            c.text(x+18,y+11,self.label,21,AMBER,True)
            c.lines(x+18,y+44,self.pre,22,33,'#694321')
            y += h + 16 + extra//3
        y = c.lines(x,y,self.focus,24,36,'#F1FAF6' if dark else BODY)
        if self.check:
            y += 7 + extra//3
            c.path([(x,y),(x+w-56,y)],'#507372' if dark else '#D7E4DF',2)
            c.lines(x,y+13,self.check,23,35,'#BEECD4' if dark else accent,True)


def render(data, prefix):
    require(data,'title','goal','ready','source')
    if not isinstance(data.get('flow'),list) or not data['flow']:
        raise ValueError('Provide a nonempty flow array')
    legend_text = '箭头指向需要用到前一步知识的章节。'
    if any('branches' in stage for stage in data['flow']):
        legend_text = '箭头表示知识依赖。分叉后各路可以分开学，汇合时再综合运用。'
    labels = dict(kicker='学习路线', ready='读前自测', before='读到再补', legend=legend_text)
    labels.update(data.get('labels',{}))
    full = W-2*MARGIN
    title = wrap(data['title'],full-196,54,True)
    goal = wrap(data['goal'],full-190,27)
    if (width(labels['ready'],23,True)>full//2 or width(labels['kicker'],23,True)>full-280
            or width(labels['before'],21,True)>230):
        raise ValueError('Shorten the labels')
    ready = wrap(data['ready'],full-82-width(labels['ready'],23,True),23)
    source = wrap(data['source'],full,19)
    legend = wrap(labels['legend'],full-52,20)
    top = 89+len(title)*74+len(goal)*41+35
    start = top + len(ready)*35 + 64
    rows, height = [], start
    for stage in data['flow']:
        branches = stage.get('branches',[[stage]])
        n = len(branches)
        if not 1 <= n <= 3 or any(not isinstance(b,list) or not b for b in branches):
            raise ValueError('Use one to three nonempty branches per row')
        if n>1 and rows and len(rows[-1][1])>1:
            raise ValueError('Separate branch groups with a real shared node or use separate maps')
        w = (full-(n-1)*GUTTER)//n
        cols = []
        for j, items in enumerate(branches):
            nodes = [Node(item,MARGIN+j*(w+GUTTER),w,(TEAL,BLUE,PLUM)[j],labels)
                     for item in items]
            cols.append((nodes, sum(node.h for node in nodes)+(len(nodes)-1)*GAP))
        row_h = max(h for _,h in cols)
        space = (72 if n>1 or (rows and len(rows[-1][1])>1) else GAP) if rows else 0
        rows.append((space,cols,row_h))
        height += row_h + space
    height += 86+len(source)*30+len(legend)*31
    if height>6500:
        raise ValueError('Map too tall. Split by module and render an overview first.')
    c = Canvas(height,data['title'],data['goal'])
    emblem(c,W-MARGIN-185,32)
    c.rect(MARGIN,47,34,7,TEAL,3)
    c.rect(MARGIN+41,47,12,7,'#E89949',3)
    c.text(MARGIN+67,34,labels['kicker'],23,TEAL,True)
    y = c.lines(MARGIN,78,title,54,74,INK,True)
    c.lines(MARGIN,y+10,goal,27,41,BODY)
    c.rect(MARGIN,top,full,len(ready)*35+29,'#DDEEE5',15)
    c.text(MARGIN+24,top+13,labels['ready'],23,TEAL,True)
    x = MARGIN+int(width(labels['ready'],23,True))+48
    c.rect(x,top+16,2,len(ready)*35-3,'#92BBA8')
    c.lines(x+23,top+13,ready,23,35,INK)

    y, previous = start,[]
    for space,cols,h in rows:
        centers = [col[0].x+col[0].w//2 for col,_ in cols]
        if previous:
            connect(c,previous,centers,y,space)
        y += space
        for center,(nodes,total) in zip(centers,cols):
            slack, remainder = divmod(h-total,len(nodes))
            if slack>160:
                print('Check unbalanced branches around '+nodes[0].tag)
            yy = y
            for k,node in enumerate(nodes):
                if k:
                    connect(c,[center],[center],yy,GAP)
                    yy += GAP
                extra = slack + (k < remainder)
                node.draw(c,yy,extra)
                yy += node.h + extra
        y += h
        previous = centers
    y += 32
    c.path([(MARGIN,y+15),(MARGIN+31,y+15)], ARROW, 3)
    c.path([(MARGIN+25,y+8),(MARGIN+36,y+15),(MARGIN+25,y+22)],ARROW)
    y = c.lines(MARGIN+49,y,legend,20,31,MUTED)
    c.lines(MARGIN,y+5,source,19,30,MUTED)
    c.save(prefix)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('prefix',type=Path,help='Output path without an extension')
    args = parser.parse_args()
    try:
        render(json.loads(args.input.read_text(encoding='utf-8-sig')),args.prefix)
    except (OSError,ValueError,TypeError,AttributeError) as error:
        parser.error(str(error))
