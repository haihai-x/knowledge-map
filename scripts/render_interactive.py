from pathlib import Path
import json, sys
import render_knowledge as rk

src, base = map(Path,sys.argv[1:3])
data=json.loads(src.read_text(encoding="utf-8-sig"))
docs=data if isinstance(data,list) else [data]
root=docs[0]

if len(docs)>1 and len(docs)!=len(root['modules'])+1:
    raise ValueError("总览与专题数量不一致")

if len(sys.argv)>3:
    root['guide']=sys.argv[3].split(',')

notes=[]

for n,d in enumerate(docs):
    b=base if not n else base.parent/(base.name+'-'+str(n))
    rk.render(d,b)
    f='知识框架' if d.get('lang','zh').startswith('zh') else 'framework'
    def read(ext):
        return Path(str(b)+ext).read_text(encoding='utf8')
    d['views']=[read('.svg'),read('-'+f+'.svg')]
    notes.append(read('.md'))
    for m in d['modules']:
        for row in m['chapters']:
            if row.get('exercise'):
                notes.append('**'+row['tag']+' 练习**　'+row['exercise'])

def write(ext,s):
    Path(str(base)+ext).write_text(s,encoding='utf8')

write('.md','\n\n'.join(notes))

page=r"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>互动知识地图 V4.1</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;background:#f6f6f0;color:#123437;
 font:16px/1.7 "Microsoft YaHei",sans-serif
}
header{
 background:#102f32;color:white;padding:12px 2%;
 display:flex;align-items:center;
 justify-content:space-between;flex-wrap:wrap
}
button,input{
 padding:7px 12px;margin:3px;font:inherit;
 color:#154641;background:white;
 border:1px solid #bfd6cf;border-radius:8px;
 cursor:pointer
}
input{width:min(290px,95%);cursor:text}
button:hover,.on{background:#087068;color:white}
main{
 display:grid;
 grid-template-columns:minmax(0,1fr) 350px;
 gap:16px;padding:12px
}
aside{
 background:white;border-radius:16px;
 padding:18px;max-height:85vh;overflow:auto
}
aside button{text-align:left;font-size:14px}
h3{margin:14px 0 6px}
p{margin:8px 0}
summary,b{color:#076961}
summary{cursor:pointer}
details{
 background:#e4f2ec;margin:10px 0;
 padding:12px;border-radius:10px
}
#plot{max-height:77vh;overflow:auto}
#plot svg{display:block;height:auto}
#plot.big{touch-action:none;cursor:grab}
#total{font-weight:bold;color:#b7efd2}
@media(max-width:850px){
 main{display:block}
 aside{max-height:none}
 button{font-size:14px}
}
@media print{
 header,aside,button{display:none}
 main{display:block}
 #plot{max-height:none}
 #plot svg{width:100%!important}
}
</style>

<header>
<div id="tabs"></div>
<span id="total"></span>
</header>

<main>
<section>
<button id="mode" onclick="table=!table;draw()"></button>
<button onclick="zoom(z+.5)">＋ 放大</button>
<button onclick="zoom(z-.5)">− 缩小</button>
<button onclick="zoom(1)">复位</button>
<button onclick="walk(0)">开始导览</button>
<div id="plot"></div>
</section>

<aside>
<input id="q" type="search" placeholder="搜索章节、概念、公式">
<div id="detail"></div>
</aside>
</main>

<script>
const D=DATA_TOKEN;
const $=id=>document.getElementById(id)
const root=D[0],multi=D.length>1
const E=s=>String(s??'')
 .replaceAll('&','&amp;')
 .replaceAll('<','&lt;')
 .replaceAll('>','&gt;')

const norm=s=>s.toLowerCase().replace(/\s+/g,'')

const btn=(text,fn,on=false)=>
 '<button class="'+(on?'on':'')+
 '" onclick="'+fn+'">'+E(text)+'</button>'

let p=0,m=-1,cur=-1,table=false,z=1
let step=-1,drag,offline=''

const rows=D.flatMap((d,g)=>multi&&!g?[]:
 d.modules.flatMap((m,i)=>m.chapters.map(c=>({
  ...c,g,i,
  key:c.id||[m.name,c.tag,c.title].join('/'),
  words:norm([
   m.name,m.question,m.points,
   c.tag,c.title,c.focus,c.exercise
  ].join(' '))
 }))))

rows.sort((a,b)=>
 a.tag.localeCompare(b.tag,'zh',{numeric:true}))

const route=(root.guide||[])
 .map(k=>rows.findIndex(r=>
  r.key===k||norm(r.tag)===norm(k)))
 .filter(i=>i>=0)

if(!route.length)rows.forEach((_,i)=>route.push(i))

const key='km4:'+JSON.stringify([
 root.title,root.edition||root.source
])

let done=new Set()

try{
 done=new Set(JSON.parse(localStorage.getItem(key)||'[]'))
}catch{
 offline=' · 仅本页'
}

function mark(i){
 let k=rows[i].key
 done.has(k)?done.delete(k):done.add(k)
 try{
  localStorage.setItem(key,JSON.stringify([...done]))
 }catch{
  offline=' · 仅本页'
 }
 side()
}

function chapter(i,guide=-1){
 if(!rows[i])return
 cur=i
 p=rows[i].g
 m=rows[i].i
 step=guide
 table=false
 $('q').value=''
 draw()
}

function go(g=0,i=-1){
 p=g
 m=i
 cur=-1
 step=-1
 table=false
 $('q').value=''
 draw()
}

function enter(i){
 multi&&!p?go(i+1):go(p,i)
}

function walk(k){
 if(k<0||k>=route.length)return go()
 chapter(route[k],k)
}

function zoom(v){
 z=Math.max(1,Math.min(4,v))
 $('plot').firstElementChild.style.width=z*100+'%'
 $('plot').classList.toggle('big',z>1)
 if(z===1)$('plot').scrollTo(0,0)
}

function draw(){
 let d=D[p],box=$('plot')

 $('tabs').innerHTML=D.map((x,i)=>
  btn(i?root.modules[i-1].name:'总览',
  'go('+i+')',p===i)).join('')

 $('mode').textContent=table?'知识地图':'知识框架'
 box.innerHTML=d.views[+table]
 zoom(1)

 if(!table){
  let svg=box.firstElementChild

  function bind(o,i){
   o.setAttribute('tabindex','0')
   o.setAttribute('role','button')
   o.setAttribute('aria-label',d.modules[i].name)
   o.style.cursor='pointer'
   o.onclick=()=>enter(i)
   o.onkeydown=e=>{
    if(['Enter',' '].includes(e.key)){
     e.preventDefault()
     enter(i)
    }
   }
  }

  svg.querySelectorAll('rect[width="236"]').forEach((r,i)=>{
   let o=r.cloneNode()
   o.setAttribute('fill','transparent')
   o.setAttribute('stroke',i===m?'#dc641b':'none')
   o.setAttribute('stroke-width','6')
   svg.append(o)
   bind(o,i)
  })

  svg.querySelectorAll('polyline[stroke-width="10"]').forEach((r,i)=>{
   if(i===m){
    r.setAttribute('stroke','#dc641b')
    r.setAttribute('stroke-width','15')
   }
  })

  svg.querySelectorAll('text').forEach(t=>{
   let i=d.modules.findIndex(u=>
    u.points.some(a=>a[0]===t.textContent))
   if(i>=0)bind(t,i)

   if(m>=0&&d.relations?.some(a=>
    a.label===t.textContent&&
    [a.from,a.to].includes(d.modules[m].name)
   ))t.setAttribute('fill','#c45412')
  })
 }

 $('detail').parentElement.scrollTop=0
 side()
}

function side(){
 let d=D[p],u=d.modules[m],r=rows[cur]
 let q=norm($('q').value)
 let stats=a=>a.filter(x=>done.has(x.key)).length+'/'+a.length

 $('total').textContent='已掌握 '+stats(rows)+offline

 let a=rows.filter(x=>
  q?x.words.includes(q):
  (!multi||!p||x.g===p)&&(m<0||x.i===m))

 let b=step<0?'':
  '<strong>导览 '+(step+1)+' / '+route.length+
  '</strong><br>'+
  (step?btn('上一步','walk(step-1)'):'')+
  btn(step+1<route.length?'下一步':'完成','walk(step+1)')+
  btn('退出','go()')

 if(r&&!q){
  b+='<h3>'+E(r.tag+' '+r.title)+'</h3>'+
   E(r.focus)+'<p>'+E(r.exercise)+'</p>'

  let [ask,...ans]=r.check.split(/(?<=？)|\n/)

  b+='<details><summary>'+
   E(r.q||(ans.length?ask:'查看自测'))+
   '</summary>'+
   E(r.a||(ans.length?ans.join(''):r.check))+
   '</details>'

  if(r.revisit)b+='<p>回查　'+E(r.revisit)+'</p>'

  b+=btn(
   done.has(r.key)?'✓ 已掌握 · 撤销':'标为掌握',
   'mark('+cur+')',done.has(r.key))
 }

 if(u&&!q){
  b+='<h3>'+E(u.name)+'</h3>'+E(u.question)

  for(let [k,v] of u.points){
   b+='<p><b>'+E(k)+'</b>　'+E(v)+'</p>'
  }

  for(let t of d.relations||[]){
   if(![t.from,t.to].includes(u.name))continue
   let i=d.modules.findIndex(v=>
    v.name===(u.name===t.from?t.to:t.from))

   b+=btn(t.from+' → '+t.to+' · '+t.label,
    'go(p,'+i+')')
  }

  b+=btn('返回专题','go(p)')
 }else if(!q){
  b+='<h3>从这里开始</h3>'+
   E(d.ready)+'<p>'+E(d.route||d.thesis)+'</p>'
 }

 b+='<h3>'+(q?'匹配章节':'章节进度')+
  ' '+stats(a)+'</h3>'

 $('detail').innerHTML=b+
  (a.map(x=>btn(
   (done.has(x.key)?'✓ ':'')+x.tag+' '+x.title,
   'chapter('+rows.indexOf(x)+')',x===r
  )).join('')||'没有匹配结果')+
  '<p><small>'+E(r?.source||d.source)+'</small></p>'
}

let box=$('plot')

box.onpointerdown=e=>{
 if(z<=1||e.target.closest('[role=button]'))return
 drag=[e.clientX+box.scrollLeft,e.clientY+box.scrollTop]
 box.setPointerCapture(e.pointerId)
}

box.onpointermove=e=>{
 if(drag)box.scrollTo(
  drag[0]-e.clientX,drag[1]-e.clientY)
}

box.onlostpointercapture=()=>drag=null

$('q').oninput=side
draw()
</script>
</html>"""

write('.html',page.replace(
    'DATA_TOKEN',
    json.dumps(docs,ensure_ascii=False).replace('<',r'\u003c')
))