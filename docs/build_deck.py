"""Build docs/index.html: a standalone, keyboard-driven slide deck for GitHub Pages.

    python docs/build_deck.py <deck_dir>     # deck_dir holds project/deck.json, deck.css, slides/
"""

import json
import re
import sys
from pathlib import Path

deck = Path(sys.argv[1]) / "project"
index = json.loads((deck / "deck.json").read_text(encoding="utf-8"))
css = (deck / "deck.css").read_text(encoding="utf-8")

ARROW = ('<svg class="arrow-svg" viewBox="0 0 56 28" width="56" height="28" aria-hidden="true">'
         '<path d="M0 9h34V0l22 14-22 14v-9H0z" fill="currentColor"/></svg>')

slides = []
for sid in index["order"]:
    html = (deck / "slides" / f"{sid}.html").read_text(encoding="utf-8")
    html = re.sub(r"<aside>.*?</aside>", "", html, flags=re.S)  # speaker notes stay private
    html = re.sub(r'<x-shape kind="arrow-right"[^>]*></x-shape>', ARROW, html)
    html = html.replace("<section ", '<section class="slide" ', 1) if 'class="' not in html.split(">", 1)[0] \
        else re.sub(r'<section id="([^"]+)" class="', r'<section id="\1" class="slide ', html, count=1)
    slides.append(html.strip())

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{index["title"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap">
<style>
{css}
html,body{{margin:0;height:100%;background:#0B1016;overflow:hidden}}
*{{box-sizing:border-box}}
h1,h2,h3,p{{margin:0}}
table{{border-collapse:collapse;width:100%}}
th,td{{text-align:left;padding:14px 18px;border-bottom:2px solid #D3D9E1;vertical-align:top}}
section.dark th,section.dark td{{border-color:#2B3846}}
th{{font-weight:600}}
.arrow-svg{{flex:none;color:#DDE3FF}}
#stage{{position:fixed;left:50%;top:50%;width:1920px;height:1080px;transform-origin:0 0}}
.slide{{position:absolute;inset:0;width:1920px;height:1080px;display:none}}
.slide.on{{display:flex}}
#bar{{position:fixed;left:0;right:0;bottom:0;display:flex;justify-content:space-between;align-items:center;
  padding:10px 18px;font:14px/1 'JetBrains Mono',monospace;color:#8392A6;background:rgba(11,16,22,.7)}}
#bar button{{background:none;border:1px solid #2B3846;color:#D6DEEA;font:inherit;padding:8px 14px;border-radius:6px;cursor:pointer}}
#bar button:focus-visible{{outline:2px solid #8FA0FF}}
</style>
</head>
<body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div id="bar"><button id="prev" aria-label="Previous slide">&larr;</button><span id="count"></span><button id="next" aria-label="Next slide">&rarr;</button></div>
<script>
const slides=[...document.querySelectorAll('.slide')];const stage=document.getElementById('stage');
let i=Math.max(0,Math.min(slides.length-1,(parseInt(location.hash.slice(1))||1)-1));
function fit(){{const s=Math.min(innerWidth/1920,(innerHeight-44)/1080);stage.style.transform=`scale(${{s}}) translate(-50%,-50%)`;stage.style.transform=`translate(${{-960*s}}px,${{-540*s-22}}px) scale(${{s}})`;}}
function show(n){{i=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,k)=>s.classList.toggle('on',k===i));
  document.getElementById('count').textContent=`${{i+1}} / ${{slides.length}}`;history.replaceState(null,'','#'+(i+1));}}
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' '].includes(e.key)){{e.preventDefault();show(i+1)}}
  if(['ArrowLeft','PageUp'].includes(e.key)){{e.preventDefault();show(i-1)}}
  if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key==='f')document.documentElement.requestFullscreen?.();}});
document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next').onclick=()=>show(i+1);
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);addEventListener('touchend',e=>{{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>40)show(i+(d<0?1:-1));x0=null}});
addEventListener('resize',fit);fit();show(i);
</script>
</body>
</html>
"""
(Path(__file__).parent / "index.html").write_text(page, encoding="utf-8")
print(f"wrote docs/index.html with {len(slides)} slides")
