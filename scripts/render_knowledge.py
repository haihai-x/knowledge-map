"""Render a concept map, a chapter framework and notes from one UTF-8 JSON file."""
import argparse
import json
from pathlib import Path
from render_map import Canvas, PAPER, WHITE, INK, BODY, MUTED, TEAL, wrap, width, require

W, PAD, CX = 1760, 64, 880
RULE = '#C9D4D2'
PALETTE = [
    ('#086957','#D4EFE3','#299D82'), ('#25548E','#DCE9FB','#5485C8'),
    ('#A14320','#F9E3CF','#E58954'), ('#704493','#EEE2F8','#9C74BF'),
    ('#8F3656','#FADEE7','#C46788'), ('#59651E','#E7EDC8','#8B9B3E'),
    ('#235B73','#D4EEF1','#4B92A7'), ('#8D5416','#F9EDC6','#C38A30')]
DEFAULTS = dict(map='全书知识地图', framework='知识框架', ready='读前准备', review='读到再补',
                module='知识模块与核心问题', chapter='章节与原题', focus='重点与关键关系',
                check='自测与答案', case='案例数据', synthesis='综合运用', route='阅读建议',
                relations='模块之间的联系', legend='实线表示知识归属，虚线表示模块间的联系。',
                plain='实线连接全书主题、知识模块与核心概念。')


def lines(text, limit, size, bold=False):
    if '\n' not in text and width(text,size,bold) <= limit-4:
        return [text]
    return wrap(text,limit,size,bold)


def center(c, x, y, s, size, color, bold=False):
    c.text(round(x-width(s,size,bold)/2), y, s, size, color, bold)


def mark(c, x, y, r, color):
    c.rect(x-r,y-r,r*2,r*2,color,r)


def curve(c,x1,y1,x2,y2,color,weight):
    pts = []
    for i in range(61):
        t = i/60
        pts.append((round(x1+(x2-x1)*t,2),round(y1+(y2-y1)*t*t*(3-2*t),2)))
    c.path(pts,color,weight)


def header(d, kind):
    head = lines(d['title'],W-2*PAD,52,True)
    sub = lines(d['goal' if kind=='map' else 'thesis'],W-2*PAD,28)
    h = 114+len(head)*68+len(sub)*42
    def draw(c):
        lab = d['labels'][kind]
        for y in (37,57):
            c.path([(PAD+4,47),(PAD+29,y)],TEAL,3)
            mark(c,PAD+29,y,5,TEAL if y==37 else '#D57641')
        mark(c,PAD+4,47,7,INK)
        c.text(PAD+52,29,lab,26,TEAL,True)
        c.text(round(W-PAD-width(d['source'],22)),31,d['source'],22,MUTED)
        y = c.lines(PAD,79,head,52,68,INK,True)
        c.lines(PAD,y+6,sub,28,42,BODY)
        c.path([(PAD,h),(W-PAD,h)],RULE,2)
    return h,draw


def validate(d):
    require(d,'title','topic','source','goal','thesis','ready','synthesis')
    d['labels'] = {**DEFAULTS,**d.get('labels',{})}
    modules = d.get('modules')
    if not isinstance(modules,list) or not 1<=len(modules)<=8:
        raise ValueError('Provide 1 to 8 modules per map. Group large books by topic.')
    if width(d['source'],22)>W-2*PAD-450:
        raise ValueError('Keep source short. Put citations in the notes.')
    names=set()
    for m in modules:
        require(m,'name','question')
        if m['name'] in names:
            raise ValueError('Duplicate module: '+m['name'])
        names.add(m['name'])
        if not isinstance(m.get('points'),list) or not m['points']:
            raise ValueError('Each module needs concept pairs')
        for p in m['points']:
            if not isinstance(p,list) or len(p)!=2 or not all(isinstance(s,str) and s.strip() for s in p):
                raise ValueError('Use [concept, explanation] pairs')
        if not m.get('chapters'):
            raise ValueError('Each module needs chapters or named topic units')
        for row in m['chapters']:
            require(row,'tag','title','focus','check')
        m.setdefault('span',' · '.join(row['tag'] for row in m['chapters']))
    for r in d.get('relations',[]):
        require(r,'from','to','label')
        if r['from'] not in names or r['to'] not in names or r['from']==r['to']:
            raise ValueError('Check relation endpoints: '+r['label'])


def branch_layout(m):
    items=[]
    for concept,detail in m['points']:
        a,b=lines(concept,350,28,True),lines(detail,350,24)
        items.append((a,b,37*len(a)+34*len(b)+5))
    name=lines(m['name'],213,33,True)
    span=lines(m['span'],209,23,True)
    box_h=40+45*len(name)+33*len(span)
    if box_h>200:
        raise ValueError('Use a short module name and chapter span: '+m['name'])
    return name,span,items,box_h,max(box_h,sum(t[2] for t in items)+26*(len(items)-1))


def draw_branch(c, layout, i, y):
    color,tint,stroke=PALETTE[i]
    side=1 if i%2 else -1
    x=CX+side*288
    end=CX+side*464
    name,span,items,box_h,_=layout
    top=y-(sum(t[2] for t in items)+26*(len(items)-1))//2
    for heads,notes,h in items:
        edge=top+h//2
        curve(c,x+side*111,y,end,edge,stroke,4)
        mark(c,end,edge,7,stroke)
        for texts,size,leading,ink,bold in [(heads,28,37,color,True),(notes,24,34,BODY,False)]:
            for part in texts:
                start=end+side*19 if side==1 else end-19-round(width(part,size,bold))
                c.text(start,top,part,size,ink,bold)
                top+=leading
            top+=5
        top+=21
    c.rect(x-118,y-box_h//2,236,box_h,tint,31)
    top=y-box_h//2+14
    for line in name:
        center(c,x,top,line,33,color,True)
        top+=45
    for line in span:
        center(c,x,top+5,line,23,color,True)
        top+=33


def bridge(c,y,r,forward):
    x1,x2=CX-170,CX+170
    xend=x2-13 if forward else x1+13
    direction=1 if forward else -1
    for x in range(x1+22,x2-22,19):
        c.path([(x,y),(x+9,y)],MUTED,3)
    c.path([(xend,y),(xend-direction*14,y-8),(xend-direction*14,y+8)],MUTED)
    center(c,CX,y-43,r['label'],23,BODY,True)


def vertical_link(c, x, start, end, label):
    sign=1 if start<end else -1
    mid=(start+end)//2
    for y in range(start+sign*10,end-sign*17,sign*19):
        if abs(y-mid)>32:
            c.path([(x,y),(x,y+sign*9)],MUTED,3)
    c.path([(x,end),(x-8,end-sign*14),(x+8,end-sign*14)],MUTED)
    center(c,x,mid-16,label,23,BODY,True)


def draw_map(d,prefix):
    top,heading=header(d,'map')
    mods=d['modules']
    count=len(mods)
    rows=(count+1)//2
    layouts=[branch_layout(m) for m in mods]
    step=max(396, max(t[4] for t in layouts)+75)
    zone=step*rows if rows>1 else max(step,510)
    cy=top+zone//2
    root=lines(d['topic'],220,40,True)
    if len(root)>3:
        raise ValueError('Use a short central topic, with a line break if needed')
    labels=d['labels']
    notes=[(labels[k],lines(d[k],766 if d.get('review') else W-2*PAD,24)) for k in ('ready','review') if d.get(k)]
    height=top+zone+164+max(len(n[1]) for n in notes)*35
    if height>3800:
        raise ValueError('Too much content for one map. Split by module.')
    c=Canvas(height,d['title'],d['goal'],W,d.get('lang','zh-CN'))
    heading(c)
    ys=[]
    for i in range(count):
        n=(count+1-i%2)//2
        y=round(cy+(i//2-(n-1)/2)*step)
        ys.append(y)
        side=1 if i%2 else -1
        curve(c,CX,cy,CX+side*288,y,PALETTE[i][2],10)
    drawn=set()
    for i in range(0,count-1,2):
        if i not in (0,count-2) or ys[i]!=ys[i+1] or abs(ys[i]-cy)<186:
            continue
        a,b=mods[i]['name'],mods[i+1]['name']
        for j,r in enumerate(d.get('relations',[])):
            if {r['from'],r['to']}=={a,b} and width(r['label'],23,True)<=310:
                bridge(c,ys[i]+(-16 if ys[i]<cy else 50),r,r['from']==a)
                drawn.add(j)
                break
    if count==4:
        for j,r in enumerate(d.get('relations',[])):
            names=[m['name'] for m in mods]
            a,b=names.index(r['from']),names.index(r['to'])
            if abs(a-b)!=2 or width(r['label'],23,True)>228:
                continue
            if any({r['from'],r['to']}=={d['relations'][k]['from'],d['relations'][k]['to']} for k in drawn):
                continue
            sign=1 if b>a else -1
            x=CX+(288 if a%2 else -288)
            vertical_link(c,x,ys[a]+sign*(layouts[a][3]//2+7),
                          ys[b]-sign*(layouts[b][3]//2+10),r['label'])
            drawn.add(j)
    for i,layout in enumerate(layouts):
        draw_branch(c,layout,i,ys[i])
    for radius,fill in [(149,PAPER),(142,'#BAD3C8'),(139,PAPER),(130,INK)]:
        mark(c,CX,cy,radius,fill)
    y=cy-28*len(root)-5
    for line in root:
        center(c,CX,y,line,40,WHITE,True)
        y+=56
    c.rect(CX-25,y+6,50,5,'#EEB268',2)
    bottom=top+zone
    c.path([(PAD,bottom),(W-PAD,bottom)],RULE,2)
    for i,(label,texts) in enumerate(notes):
        x=PAD+i*(CX-PAD+28)
        c.text(x,bottom+18,label,25,TEAL if not i else '#99451B',True)
        c.lines(x,bottom+60,texts,24,35,BODY)
    legend=labels['legend'] if drawn else labels['plain']
    if width(legend,20)>W-2*PAD:
        raise ValueError('Shorten the map legend')
    c.text(PAD,height-52,legend,20,MUTED)
    c.save(prefix)
    return drawn


def summary(d):
    for k in ('case','synthesis','route'):
        if d.get(k):
            yield d['labels'][k],d[k]


def framework(d,prefix):
    labels=d['labels']
    top,heading=header(d,'framework')
    xs=[PAD,410,763,1270,W-PAD]
    groups=[]
    for i,m in enumerate(d['modules']):
        rows=[]
        for r in m['chapters']:
            a=lines(r['tag'],309,22,True)
            b=lines(r['title'],309,26,True)
            f=lines(r['focus'],463,24)
            t=lines(r['check'],402,24)
            h=44+max(len(a)*32+len(b)*37,len(f)*36,len(t)*36)
            rows.append([h,a,b,f,t])
        title=lines(m['name'],292,30,True)
        question=lines(m['question'],292,24)
        gh=max(sum(r[0] for r in rows),52+len(title)*41+len(question)*35)
        rows[-1][0]+=gh-sum(r[0] for r in rows)
        groups.append((gh,title,question,rows))
    below=[(label,lines(t,W-2*PAD-187,24)) for label,t in summary(d)]
    height=top+128+sum(g[0] for g in groups)+sum(35*len(t)+20 for _,t in below)
    if height>5200:
        raise ValueError('Framework too long. Split by book part and render each one.')
    c=Canvas(height,d['title'],d['thesis'],W,d.get('lang','zh-CN'))
    heading(c)
    y=top
    c.rect(PAD,y,W-2*PAD,64,INK)
    for j,key in enumerate(('module','chapter','focus','check')):
        if width(labels[key],24,True)>xs[j+1]-xs[j]-38:
            raise ValueError('Shorten framework heading: '+labels[key])
        c.text(xs[j]+22,y+15,labels[key],24,WHITE,True)
    y+=64
    for i,(h,n,q,rows) in enumerate(groups):
        color,tint,_=PALETTE[i]
        c.rect(PAD,y,xs[1]-PAD,h,tint)
        c.rect(xs[1],y,xs[-1]-xs[1],h,WHITE)
        c.rect(PAD,y,7,h,color)
        yy=c.lines(PAD+24,y+16,n,30,41,color,True)
        c.lines(PAD+24,yy+8,q,24,35,BODY)
        for rh,a,b,f,t in rows:
            yy=c.lines(xs[1]+22,y+18,a,22,32,color,True)
            c.lines(xs[1]+22,yy+2,b,26,37,INK,True)
            c.lines(xs[2]+22,y+18,f,24,36,BODY)
            c.lines(xs[3]+22,y+18,t,24,36,BODY)
            for x in xs[2:4]:
                c.path([(x,y),(x,y+rh)],RULE,1)
            y+=rh
            c.path([(xs[1],y),(xs[-1],y)],RULE,2)
    y+=21
    for label,parts in below:
        if width(label,24,True)>163:
            raise ValueError('Shorten summary heading: '+label)
        c.text(PAD,y,label,24,TEAL,True)
        y=c.lines(PAD+184,y,parts,24,35,BODY)+20
    c.save(prefix)


def write_notes(d,prefix):
    lab=d['labels']
    out=['# '+d['title'],d['source'],'**'+d['goal']+'**',d['thesis'],
         '## '+lab['ready'],d['ready']]
    if d.get('review'):
        out.append('**'+lab['review']+'**　'+d['review'])
    out.append('## '+lab['framework'])
    for m in d['modules']:
        out.extend(['### '+m['name']+' · '+m['span'],m['question'],
                    '\n'.join('- **'+p+'**　'+s for p,s in m['points'])])
        for row in m['chapters']:
            out.extend(['#### '+row['tag']+'　'+row['title'], row['focus'],
                        '**'+lab['check']+'**　'+row['check']])
    if d.get('relations'):
        out.append('## '+lab['relations'])
        out.append('\n'.join('- **'+r['from']+' → '+r['to']+'**　'+r['label'] for r in d['relations']))
    for k,s in summary(d):
        out.extend(['## '+k,s])
    md=Path(str(prefix)+'.md')
    md.write_text('\n\n'.join(out)+'\n', encoding='utf-8')
    print(md)


def render(data,prefix):
    validate(data)
    drawn=draw_map(data,prefix)
    if len(drawn)<len(data.get('relations',[])):
        print('Some links appear in the notes only to avoid crossings.')
    suffix='知识框架' if data.get('lang','zh-CN').startswith('zh') else 'framework'
    framework(data,Path(str(prefix)+'-'+suffix))
    write_notes(data,prefix)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path)
    ap.add_argument('prefix',type=Path)
    args=ap.parse_args()
    try:
        render(json.loads(args.input.read_text(encoding='utf-8-sig')),args.prefix)
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as e:
        ap.error(str(e))
