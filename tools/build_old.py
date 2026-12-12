#!/usr/bin/env python3
"""index.html から iPad 3 (iOS 9) 向けの old/index.html を作る。

使い方: python3 tools/build_old.py   (Node.js と TypeScript 6 が必要)
"""
import os, re, subprocess, tempfile, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
h = src

def rep(a, b, s=None):
    global h
    if h.count(a) != 1:
        sys.exit(f"置きかえ対象が見つからない(または複数): {a[:60]}")
    h = h.replace(a, b)

# ---- head: オフラインは AppCache、アイコンは1つ上のフォルダ ----
rep('<html lang="ja">', '<html lang="ja" manifest="kanji.appcache">')
rep('<link rel="manifest" href="manifest.webmanifest">\n', '')
h = h.replace('href="icons/', 'href="../icons/')

# ---- 古い Safari 向けの CSS を足す ----
OLD_CSS = """
/* iPad 3 (iOS 9) 向けの補正: grid・gap・clamp・aspect-ratio・inset が使えないため */
h1{font-size:30px}
main{display:flex;flex-wrap:wrap;align-items:flex-start;padding:20px 16px}
.board-wrap{width:56%;margin-right:3%}
aside{width:40%}
main.right .board-wrap{order:2;margin-right:0;margin-left:3%}
.board-wrap>*{margin-bottom:12px}
.board{width:100%;max-width:560px}
.board>svg,.loading,.done,.modal{top:0;left:0;right:0;bottom:0}
.ctrl{width:100%;max-width:560px}
.ctrl>*,.opts>*,.pts>*,.done .row>*,.legend>*{margin:4px}
.tabs button{margin-right:4px}
aside>.card{margin-bottom:18px}
.head>.big,.nb>svg,.ex>.sp{margin-right:16px}
.big,.sp,.loading{display:flex;align-items:center;justify-content:center}
.facts>div{margin-bottom:4px}
.list{display:block;font-size:0}
.list button{display:inline-block;width:46px;height:46px;margin:3px;vertical-align:top;font-size:22px}
.zgrid{display:block;font-size:0}
.zc{display:inline-block;vertical-align:top;width:150px;margin:5px;font-size:16px}
.zc svg{height:130px}
.done{background:rgba(255,255,255,.55)}
.done>*{margin:5px 0}
.hana{height:46%}
.catch .sheet>svg{width:220px;height:220px}
.top>*{margin:4px 0}
#themeBtn{display:none}
main,.board-wrap,.ctrl,.opts,.pts,aside,.head,.ex,.nb,.list,.zgrid,.top,.done,.done .row,.legend,.tabs,.facts,.names,.nrow,.nmrow{gap:0!important}
.names>*{margin-bottom:8px}.nrow>.nbtn{margin-right:8px}.nmrow>*{margin-left:8px}
@media(max-width:760px){.board-wrap,aside,main.right .board-wrap{width:100%;margin:0 0 16px}}
"""
i = h.index("</style>")
h = h[:i] + OLD_CSS + h[i:]

# ---- 古い Safari に無い機能の代わり(ES5で書く) ----
POLY = r"""<script>
(function(){
  /* SVG要素への innerHTML の代わり */
  var t=document.createElementNS("http://www.w3.org/2000/svg","g");
  try{t.innerHTML='<path d="M0 0"/>'}catch(e){}
  if(!t.firstChild){
    Object.defineProperty(SVGElement.prototype,"innerHTML",{configurable:true,
      get:function(){var s=new XMLSerializer(),o="";for(var i=0;i<this.childNodes.length;i++)o+=s.serializeToString(this.childNodes[i]);return o},
      set:function(m){while(this.firstChild)this.removeChild(this.firstChild);if(!m)return;
        var d=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg">'+m+'</svg>',"image/svg+xml").documentElement;
        for(var i=0;i<d.childNodes.length;i++)this.appendChild(document.importNode(d.childNodes[i],true))}});
  }
  if(!Element.prototype.matches)Element.prototype.matches=Element.prototype.webkitMatchesSelector;
  if(!Element.prototype.closest)Element.prototype.closest=function(s){var e=this;while(e&&e.nodeType===1){if(e.matches(s))return e;e=e.parentNode}return null};
  /* 新しい版があれば入れかえる */
  if(window.applicationCache)applicationCache.addEventListener("updateready",function(){try{applicationCache.swapCache()}catch(e){}location.reload()});
})();
</script>
"""
i = h.index("<script>\n(function(){\n  function show(m)")
h = h[:i] + POLY + h[i:]

# ---- 本体スクリプトの書きかえ ----
rep('  $("list").children[idx]?.scrollIntoView({block:"nearest"});',
    '  {const L=$("list"),c=L.children[idx];if(c){const top=c.offsetTop-L.offsetTop;if(top<L.scrollTop)L.scrollTop=top;else if(top+c.offsetHeight>L.scrollTop+L.clientHeight)L.scrollTop=top+c.offsetHeight-L.clientHeight}}')
rep('function pt(e){const m=svg.getScreenCTM().inverse(),q=new DOMPoint(e.clientX,e.clientY).matrixTransform(m);return[q.x,q.y]}',
    'function pt(e){const q=svg.createSVGPoint();q.x=e.clientX;q.y=e.clientY;const r=q.matrixTransform(svg.getScreenCTM().inverse());return[r.x,r.y]}')
rep('board.addEventListener("pointerdown",e=>{', 'const onDown=e=>{')
rep('board.setPointerCapture(e.pointerId);drawing=[pt(e)];pen.setAttribute("points",drawing.join(" "))});',
    'drawing=[pt(e)];pen.setAttribute("points",drawing.join(" "))};')
rep('board.addEventListener("pointermove",e=>{if(!drawing)return;const p=pt(e);if(dist(p,drawing[drawing.length-1])>.6){drawing.push(p);pen.setAttribute("points",drawing.join(" "))}});',
    'const onMove=e=>{if(!drawing)return;const p=pt(e);if(dist(p,drawing[drawing.length-1])>.6){drawing.push(p);pen.setAttribute("points",drawing.join(" "))}};')
rep('board.addEventListener("pointerup",finish);board.addEventListener("pointercancel",()=>{drawing=null;pen.setAttribute("points","")});',
    '''const tp=e=>{const t=e.changedTouches&&e.changedTouches[0];return t?{clientX:t.clientX,clientY:t.clientY,target:e.target}:e};
board.addEventListener("touchstart",e=>{if(e.touches.length>1)return;const t=tp(e);if(t.target.closest&&t.target.closest(".done"))return;e.preventDefault();onDown(t)},false);
board.addEventListener("touchmove",e=>{if(drawing){e.preventDefault();onMove(tp(e))}},false);
board.addEventListener("touchend",()=>{audioOn();finish()},false);
board.addEventListener("touchcancel",()=>{drawing=null;pen.setAttribute("points","")},false);
board.addEventListener("mousedown",e=>onDown(e));document.addEventListener("mousemove",e=>onMove(e));document.addEventListener("mouseup",()=>finish());''')
rep('const today=new Date().toLocaleDateString("sv"),',
    'const dd=new Date(),today=dd.getFullYear()+"-"+(dd.getMonth()+1)+"-"+dd.getDate(),')
rep('if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").catch(()=>{});',
    'const sq=()=>{board.style.height=board.offsetWidth+"px"};window.addEventListener("resize",sq);window.addEventListener("orientationchange",()=>setTimeout(sq,300));sq();')

# ---- 新しい書き方のスクリプトを ES5 に変換 ----
def to_es5(js):
    r = subprocess.run(["node", os.path.join(ROOT, "tools", "es5.js")], input=js, capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        sys.exit("ES5 への変換に失敗:\n" + r.stderr)
    return r.stdout

def conv(m):
    body = m.group(1)
    if body.lstrip().startswith("(function(){\n  function show(m)") or "SVGElement.prototype" in body:
        return m.group(0)  # もともと ES5
    return "<script>\n" + to_es5(body) + "</script>"

h = re.sub(r"<script>\n(.*?)</script>", conv, h, flags=re.S)

os.makedirs(os.path.join(ROOT, "old"), exist_ok=True)
open(os.path.join(ROOT, "old", "index.html"), "w", encoding="utf-8").write(h)
import hashlib
ver = hashlib.sha1(h.encode()).hexdigest()[:10]
open(os.path.join(ROOT, "old", "kanji.appcache"), "w").write(
    f"CACHE MANIFEST\n# {ver}\nindex.html\n../icons/apple-touch-icon.png\n\nNETWORK:\n*\n")
print("old/index.html", len(h) // 1024, "KB", ver)
