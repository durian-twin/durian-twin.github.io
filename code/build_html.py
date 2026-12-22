#!/usr/bin/env python3
"""Dựng slides.html (bản trình chiếu một tệp, mở offline) từ project/ (nguồn deck: deck.json, deck.css, slides/*.html).

  python3 code/build_html.py          # chạy ở thư mục gốc gói; ghi slides.html cạnh index.html

Nguồn deck là HTML thuần: mỗi slide một <section> 1920×1080, <aside> là ghi chú diễn giả. Ảnh nằm ở assets/img/.
Chỉ dùng thư viện chuẩn của Python; không cần mạng (chữ Be Vietnam Pro tải từ Google Fonts nếu có mạng, không thì dùng Arial).
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "project"

deck = json.loads((P / "deck.json").read_text("utf-8"))
css = (P / "deck.css").read_text("utf-8")
slides, notes = [], []
for sid in deck["order"]:
    h = (P / "slides" / f"{sid}.html").read_text("utf-8")
    h = h.replace('src="../../assets/', 'src="assets/')                    # slides/ → gốc gói
    m = re.search(r"<aside>(.*?)</aside>", h, re.S)
    notes.append(m.group(1).strip() if m else "")
    h = re.sub(r"<aside>.*?</aside>", "", h, flags=re.S)
    slides.append(h)

sections = {v["start"]: v["description"] for v in deck.get("sections", {}).values()}
title = deck["title"]
font = deck.get("faces", {}).get("be-vietnam-pro", {}).get("href", "")

PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
%(font)s
<style>
%(css)s
html,body{margin:0;height:100%%;background:#0b1510;overflow:hidden;font-family:'Be Vietnam Pro',Arial,sans-serif}
#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
.slide{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;display:none}
.slide.on{display:block}
.slide>section{width:1920px;height:1080px;margin:0}
#hud{position:fixed;left:0;right:0;bottom:0;display:flex;gap:12px;align-items:center;padding:6px 14px;background:rgba(10,20,14,.82);color:#cfe3d4;font-size:14px;z-index:9}
#hud b{color:#E3B93C}#hud button{background:#1F3D2C;color:#F6F3E8;border:1px solid #2F5A43;border-radius:6px;padding:3px 10px;cursor:pointer;font:inherit}
#hud .sp{flex:1}
#notes{position:fixed;left:0;right:0;bottom:34px;max-height:34%%;overflow:auto;padding:14px 22px;background:rgba(10,20,14,.94);color:#F6F3E8;font-size:18px;line-height:1.45;display:none;z-index:8}
#notes.on{display:block}
@media print{html,body{overflow:visible;background:#fff}#hud,#notes{display:none!important}#stage{position:static;transform:none!important;width:auto;height:auto}
.slide{display:block!important;position:relative;page-break-after:always}@page{size:1920px 1080px;margin:0}}
</style></head><body>
<div id="stage">
%(slides)s
</div>
<div id="notes"></div>
<div id="hud"><button id="prev">◀</button><span><b id="cur">1</b> / <span id="tot"></span></span><button id="next">▶</button>
<span id="sec"></span><span class="sp"></span><span>← → đổi slide · N ghi chú · F toàn màn hình · P in ra PDF</span>
<button id="bn">Ghi chú</button></div>
<script>
const NOTES=%(notes)s, SEC=%(sec)s, IDS=%(ids)s;
const S=[...document.querySelectorAll('.slide')]; let i=0;
const $=id=>document.getElementById(id);
function fit(){const k=Math.min(innerWidth/1920,(innerHeight-34)/1080);$('stage').style.transform='scale('+k+')';$('stage').style.left=(innerWidth-1920*k)/2+'px';$('stage').style.top=(innerHeight-34-1080*k)/2+'px'}
function show(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,k)=>s.classList.toggle('on',k===i));$('cur').textContent=i+1;$('notes').textContent=NOTES[i]||'';
 let s='';for(let k=i;k>=0;k--) if(SEC[IDS[k]]){s=SEC[IDS[k]];break} $('sec').textContent=s?'· '+s:'';history.replaceState(null,'','#'+IDS[i])}
$('tot').textContent=S.length;addEventListener('resize',fit);fit();
$('prev').onclick=()=>show(i-1);$('next').onclick=()=>show(i+1);$('bn').onclick=()=>$('notes').classList.toggle('on');
addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='PageDown'||e.key===' ')show(i+1);else if(e.key==='ArrowLeft'||e.key==='PageUp')show(i-1);
 else if(e.key==='Home')show(0);else if(e.key==='End')show(S.length-1);else if(e.key==='n'||e.key==='N')$('notes').classList.toggle('on');
 else if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}else if(e.key==='p'||e.key==='P')print()});
addEventListener('hashchange',()=>{const k=IDS.indexOf(location.hash.slice(1));if(k>=0)show(k)});
show(Math.max(0,IDS.indexOf(location.hash.slice(1))));
</script></body></html>"""

body = "\n".join(f'<div class="slide" data-id="{escape(sid)}">\n{h}\n</div>' for sid, h in zip(deck["order"], slides))
out = PAGE % dict(title=escape(title), css=css, slides=body, notes=json.dumps(notes, ensure_ascii=False),
                  sec=json.dumps(sections, ensure_ascii=False), ids=json.dumps(deck["order"]),
                  font=f'<link rel="stylesheet" href="{font}">' if font else "")
(ROOT / "slides.html").write_text(out, "utf-8")
print(f"slides.html: {len(slides)} slide, {len(out)//1024} KB")
