# -*- coding: utf-8 -*-
"""《月幕万象》可视化牌桌 · 五页版（CedarToy 风格）

    主界面 —— 这一局走到哪、构筑、称号、难度
    牌桌   —— 打牌的那一刻：饰物、手牌、分数、播报
    商店   —— 货架、月币、卡包
    收藏   —— 题记、成就墙、信物、共鸣
    往事   —— 名人堂

外观对齐 CedarToy 小游戏厅：淡紫粉配色、网格底、方角粗边框和实色投影、
像素字（用内联 SVG 画，不加载任何外部字体或图片），牌桌区做成小游戏机的屏幕。

零依赖，只用标准库。接口和旧版完全一样：
    dump_one(state, 输出路径, **ctx)   —— 五页合成一个 html（游戏的「牌桌」命令用这个）
    dump_all(state, 输出目录, **ctx)   —— 五页各一个 html
"""
from pathlib import Path

SUIT_SYM = {"H": "♥", "D": "♦", "C": "♣", "S": "♠"}
SUIT_RED = {"H", "D"}
RANK_TXT = {11: "J", 12: "Q", 13: "K", 14: "A"}
ENH_TXT = {"bonus": "加值", "mult": "倍率", "wild": "百搭", "glass": "琉璃",
           "steel": "钢铸", "stone": "石像", "gold": "鎏金", "lucky": "幸运"}
SEAL_COLOR = {"gold": "#D9B45A", "red": "#D9707F", "blue": "#7FA3D6", "purple": "#9B8DB5"}
# 版本（银箔/幻彩/棱光/负片）：用实色描边+错位投影表现，不用发光
EDITION_GLOW = {
    "foil": "0 0 0 3px #A9D3E8, 4px 4px 0 #A9D3E8",
    "holo": "0 0 0 3px #EDB3CF, 4px 4px 0 #EDB3CF",
    "poly": "0 0 0 3px #B9A2E0, 4px 4px 0 #B9A2E0",
    "negative": "0 0 0 3px #5C5463, 4px 4px 0 #5C5463",
}
EDITION_TXT = {"foil": "银箔", "holo": "幻彩", "poly": "棱光", "negative": "负片"}
PAGES = [("主界面", "主界面.html"), ("牌桌", "牌桌.html"),
         ("商店", "商店.html"), ("收藏", "收藏.html"), ("往事", "往事.html")]


def esc(t):
    return (str(t).replace("&", "&amp;").replace('"', "&quot;")
            .replace("<", "&lt;").replace(">", "&gt;"))


def rank_txt(r):
    return RANK_TXT.get(r, str(r))


# ─────────────────────────── 像素字 ───────────────────────────
# CedarToy 首页的像素字是外部字体，这里不能加载外部资源，所以用 5×7 点阵画成内联 SVG。
# 只用于英文标签和数字；中文照常用系统字体。

_G = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "###|.#.|.#.|.#.|.#.|.#.|###",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": ".#.|##.|.#.|.#.|.#.|.#.|###",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    ",": "..|..|..|..|.#|.#|#.",
    ".": ".|.|.|.|.|.|#",
    ":": ".|#|#|.|#|#|.",
    "/": "....#|...#.|...#.|..#..|.#...|.#...|#....",
    "-": "...|...|...|###|...|...|...",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
    "%": "##..#|##.#.|...#.|..#..|.#...|.#.##|#..##",
    "×": ".....|#...#|.#.#.|..#..|.#.#.|#...#|.....",
    "·": ".|.|.|#|.|.|.",
    "#": ".#.#.|#####|.#.#.|.#.#.|.#.#.|#####|.#.#.",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "→": ".....|..#..|...#.|#####|...#.|..#..|.....",
    "!": "#|#|#|#|#|.|#",
    " ": "..|..|..|..|..|..|..",
}


def px(text, h=14, gap=1, cls="px"):
    """把一段英文/数字画成像素字 SVG。h 是字高（像素），颜色跟随 currentColor。"""
    text = str(text).upper()
    x, rects = 0, []
    for ch in text:
        g = _G.get(ch)
        if g is None:
            g = _G["?"]
        rows = g.split("|")
        w = len(rows[0])
        for y, row in enumerate(rows):
            run = None
            for i, c in enumerate(row + "."):
                if c == "#" and run is None:
                    run = i
                elif c != "#" and run is not None:
                    rects.append(f'<rect x="{x + run}" y="{y}" width="{i - run}" height="1"/>')
                    run = None
        x += w + gap
    width = max(1, x - gap)
    scale = h / 7
    return (f'<svg class="{cls}" viewBox="0 0 {width} 7" width="{width * scale:.1f}" height="{h}" '
            f'aria-label="{esc(text)}" role="img" shape-rendering="crispEdges" '
            f'fill="currentColor">{"".join(rects)}</svg>')


def pnum(n, h=22):
    """大号像素数字（带千分位）。"""
    try:
        txt = f"{int(n):,}"
    except (TypeError, ValueError):
        txt = str(n)
    return px(txt, h=h)


CSS = """
:root{--bg:#FDF6F7;--lav:#BEB1D1;--lav-d:#9B8DB5;--lav-dd:#8678A0;--lav-l:#E6DFF0;--lav-ll:#F5F1FA;
  --pink:#E6A8B1;--pink-d:#C28B93;--pink-l:#FBEDEF;--text:#5C5463;--muted:#8B8392;--faint:#B5AEBB;
  --screen:#2D2D2D;--ok:#7FA98A;--warn:#C9A24E;--bad:#C96A7A;--red-suit:#C95B6E;--blk-suit:#4A4359}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{background-color:var(--bg);
  background-image:linear-gradient(rgba(190,177,209,.1) 1px,transparent 1px),
    linear-gradient(90deg,rgba(190,177,209,.1) 1px,transparent 1px);
  background-size:20px 20px;
  font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  color:var(--text);padding:0 0 calc(28px + env(safe-area-inset-bottom,0px));min-height:100vh;line-height:1.5}
svg.px{display:inline-block;vertical-align:middle;overflow:visible}
/* 顶栏：和 CedarToy 首页同款淡紫条 */
.nav{background:var(--lav);border-bottom:4px solid var(--lav-d);padding:12px clamp(14px,3vw,30px);
  display:flex;align-items:center;gap:14px;position:sticky;top:0;z-index:50;flex-wrap:wrap}
.nav .logo{display:flex;align-items:center;gap:12px;color:#fff;font-weight:700;font-size:17px;letter-spacing:2px;margin-right:6px}
.nav .logo .mark{width:22px;height:16px;border:4px solid #fff;box-shadow:7px 7px 0 -4px #fff;flex:none}
.nav .logo small{font-size:12px;letter-spacing:3px;opacity:.92}
.nav .tabs{display:flex;gap:6px;flex-wrap:wrap}
.nav a{color:var(--lav-dd);text-decoration:none;font-size:13px;font-weight:700;padding:7px 14px;
  background:#fff;border:3px solid var(--lav-d);min-height:38px;display:inline-flex;align-items:center;justify-content:center}
.nav a.on{color:#fff;background:var(--lav-dd);border-color:var(--lav-dd)}
.nav a:hover:not(.on){background:var(--lav-ll)}
.nav .right{margin-left:auto;color:#fff;display:flex;gap:14px;align-items:center;font-size:12px;white-space:nowrap}
.nav .right .it{display:inline-flex;align-items:center;gap:6px}
.nav .right .dot{width:8px;height:8px;background:#86efac;display:inline-block}
.wrap{max-width:1240px;margin:18px auto;padding:0 16px}
/* 面板：白底 + 淡紫粗框 + 实色投影（同 deeptalk / 首页卡片） */
.panel{background:#fff;border:4px solid var(--lav);box-shadow:6px 6px 0 var(--lav-l);padding:14px 16px;margin-bottom:16px;position:relative}
.ptitle{font-size:12px;color:var(--lav-dd);font-weight:700;letter-spacing:2px;margin-bottom:10px;display:flex;align-items:center;gap:8px}
.ptitle::before{content:"";width:8px;height:8px;background:var(--pink);flex:none}
.hint{font-size:11px;color:var(--muted);font-weight:400;letter-spacing:0}
.empty{color:var(--faint);font-size:12px;padding:4px 0}
/* 扑克牌 */
.card{width:78px;height:110px;background:#FFFDFC;border:3px solid var(--lav-dd);border-radius:4px;
  position:relative;color:var(--blk-suit);flex-shrink:0;box-shadow:3px 3px 0 var(--lav-l)}
.card.red{color:var(--red-suit)}
.card.debuff{filter:grayscale(1);opacity:.5}
.card .corner{position:absolute;display:flex;flex-direction:column;align-items:center;line-height:1}
.card .tl{top:5px;left:6px} .card .br{bottom:5px;right:6px;transform:rotate(180deg)}
.card .r{font-size:17px;font-weight:800} .card .s{font-size:13px}
.card .pip{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);font-size:34px}
.card .enh{position:absolute;top:-10px;left:50%;transform:translateX(-50%);background:var(--pink-l);
  color:var(--pink-d);font-size:10px;font-weight:700;padding:0 5px;border:2px solid var(--pink);white-space:nowrap}
.card .ed{position:absolute;bottom:-10px;left:50%;transform:translateX(-50%);background:var(--lav-l);
  color:var(--lav-dd);font-size:10px;font-weight:700;padding:0 5px;border:2px solid var(--lav);white-space:nowrap}
.card .seal{position:absolute;top:6px;right:6px;width:10px;height:10px;border:2px solid var(--text)}
.card.stone{background:#CFC8D6}
.stone-face{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);font-size:24px;font-weight:800;color:#8B8392}
.cards{display:flex;gap:10px;flex-wrap:wrap}
/* 饰物：首页游戏卡的缩小版 */
.joker{width:100px;height:132px;background:#fff;border:3px solid var(--lav);box-shadow:3px 3px 0 var(--lav-l);
  color:var(--text);padding:8px;position:relative;display:flex;flex-direction:column}
.joker::before{content:"";position:absolute;inset:2px;border:1px solid var(--lav-l);pointer-events:none}
.joker.empty{background:transparent;border:3px dashed var(--lav-l);box-shadow:none}
.joker.empty::before{display:none}
.jname{font-size:13px;font-weight:800;line-height:1.2;margin-bottom:5px;color:var(--pink-d)}
.jdesc{font-size:10px;line-height:1.4;color:var(--muted);flex:1;overflow:hidden}
.jed{position:absolute;top:-10px;right:-6px;background:var(--lav-l);color:var(--lav-dd);font-size:10px;
  padding:0 5px;border:2px solid var(--lav);font-weight:700}
.jflag{font-size:9px;background:var(--lav-ll);color:var(--lav-dd);border:1px solid var(--lav);padding:0 4px;margin-top:3px;align-self:flex-start}
/* 能点开看题记的东西：右下角一个粉色像素点 */
[data-lore]{cursor:pointer}
[data-lore]::after{content:"";position:absolute;bottom:5px;right:5px;width:6px;height:6px;background:var(--pink)}
#loremask{position:fixed;inset:0;background:rgba(50,40,60,.45);display:none;align-items:center;
  justify-content:center;z-index:99;padding:24px}
#loremask.on{display:flex}
#lorecard{max-width:480px;width:100%;background:#fff;color:var(--text);border:4px solid var(--lav);
  box-shadow:8px 8px 0 var(--lav-l);padding:22px 24px;position:relative}
#lorecard::before{content:"";position:absolute;inset:3px;border:2px solid var(--lav-l);pointer-events:none}
#lorename{font-size:19px;font-weight:800;color:var(--pink-d);margin-bottom:12px;letter-spacing:1px}
#loretext{font-size:15px;line-height:1.85;color:var(--text);white-space:pre-wrap}
#lorehint{font-size:11px;color:var(--muted);margin-top:16px;text-align:right}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:16px}
/* 数字格 */
.stat{background:#fff;border:3px solid var(--lav);box-shadow:4px 4px 0 var(--lav-l);padding:12px;text-align:center;color:var(--text)}
.stat .lbl{font-size:11px;color:var(--muted);letter-spacing:2px}
.stat .val{margin-top:6px;display:flex;justify-content:center;align-items:center;min-height:24px;color:var(--text)}
.stat .val .sub{font-size:12px;color:var(--faint);margin-left:4px}
.stat.pink{border-color:var(--pink);box-shadow:4px 4px 0 rgba(230,168,177,.35)}
.stat.pink .val{color:var(--pink-d)}
.stat.deep .val{color:var(--lav-dd)}
/* 小标签（同首页 .tag） */
.tag{display:inline-block;color:var(--lav-dd);background:var(--lav-l);border:1px solid var(--lav);padding:1px 6px;font-size:10px;font-weight:700}
.tag.pink{color:var(--pink-d);background:var(--pink-l);border-color:var(--pink)}
/* 像素按钮（同首页 .pixel-btn，这里只做展示，不可点） */
.pbtn{display:flex;align-items:center;justify-content:center;gap:8px;color:#fff;background:var(--pink);
  border-right:4px solid var(--pink-d);border-bottom:4px solid var(--pink-d);padding:10px 14px;min-height:44px;
  font-size:14px;font-weight:700}
.pbtn.sec{color:var(--lav-dd);background:#fff;border:3px solid var(--lav);box-shadow:4px 4px 0 rgba(190,177,209,.4)}

@media (max-width:820px){
  html,body{overflow-x:hidden}
  .wrap,.panel,.shopwrap,.shopside,.shopmain,.tablegrid,.console,.screen,.shelfbox,.jokerbar,
  .signbox,.pbtn,.sgrid,.stat,.grid2,.grid3{max-width:100%;min-width:0}
  .nav{padding:10px 12px;gap:8px}
  .nav .logo{font-size:15px;margin-right:0}
  .nav .right{margin-left:auto;gap:10px;font-size:11px}
  .nav .tabs{width:100%;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;order:3}
  .nav a{font-size:12px;padding:5px 2px;min-height:36px;border-width:2px}
  .wrap{padding:0 12px;margin:12px auto}
  .panel{padding:11px 12px;margin-bottom:12px;border-width:3px;box-shadow:4px 4px 0 var(--lav-l)}
  .grid2,.grid3{grid-template-columns:1fr 1fr;gap:10px}
  .grid3{margin-bottom:12px}
  .grid3 > :first-child:nth-last-child(3){grid-column:1 / -1}
  .grid2:has(> .panel){grid-template-columns:1fr;gap:0}
  .stat{padding:9px 6px;border-width:2px;box-shadow:3px 3px 0 var(--lav-l)}
  /* 牌桌：两列变一列 */
  .tablegrid{grid-template-columns:1fr!important;gap:12px}
  .statusbar{padding:8px 10px;gap:8px}
  .stext{font-size:12px} .stime{font-size:10px}
  .console{padding:8px 8px 0;border-width:3px}
  .screen{padding:12px 10px}
  .cards{gap:5px}
  .card{width:52px;height:74px;border-width:2px;box-shadow:2px 2px 0 var(--lav-l)}
  .played-row .card{width:54px;height:77px}
  .played-row .card .pip{font-size:22px} .played-row .card .r{font-size:12px}
  .handzone .card{width:44px;height:63px}
  .handzone .card .pip{font-size:18px} .handzone .card .r{font-size:11px}
  .stage{padding:12px 8px;min-height:104px}
  .card .r{font-size:12px} .card .s{font-size:9px} .card .pip{font-size:22px}
  .card .tl{top:3px;left:3px} .card .br{bottom:3px;right:3px}
  .card .enh,.card .ed{font-size:8px;padding:0 3px;border-width:1px}
  .joker{width:74px;height:106px;padding:6px;border-width:2px}
  .jname{font-size:11px} .jdesc{font-size:9px}
  .scoreline{gap:7px;margin-bottom:10px}
  .chip{font-size:20px;padding:3px 12px;min-width:72px}
  .mult{font-size:17px;padding:3px 10px}
  .logbox{max-height:300px}
  .cmdbox{max-height:200px}
  .cmdrow{font-size:11px} .ct{font-size:9px}
  .lg{font-size:11px;padding:4px 7px}
  /* 商店：侧栏塌到上面 */
  .shopwrap{grid-template-columns:1fr!important;gap:12px}
  .shopside{flex-direction:row;flex-wrap:wrap;gap:8px}
  .signbox{flex:1 1 100%;padding:10px}
  .pbtn{flex:1;padding:8px;font-size:13px}
  .sgrid{flex:1 1 100%;gap:8px}
  .jokerbar{padding:8px;gap:6px;overflow-x:auto}
  .shelfbox{padding:12px 10px}
  .shelf{gap:18px 12px;justify-content:center}
  .sc{width:132px;min-height:158px;padding:12px 8px 10px}
  .scname{font-size:12px} .scdesc{font-size:10px}
  /* 成就墙、题记 */
  .achwall,.stkwrap,.chlwrap{grid-template-columns:1fr 1fr;gap:6px}
  .stkn{font-size:12px} .stkd,.chd{font-size:9px} .chn{font-size:11px}
  .an{font-size:11px} .ad{font-size:9px}
  .lit{font-size:11px;padding:4px 9px}
  .litwrap{gap:5px}
  #lorecard{padding:18px}
  #lorename{font-size:16px} #loretext{font-size:14px;line-height:1.75}
  .kv{font-size:12px}
  .lvrow{font-size:12px}
  .hrow{font-size:11px;gap:8px}
}
@media (max-width:420px){
  .nav .logo small{display:none}
  .card{width:44px;height:63px}
  .card .pip{font-size:18px} .card .r{font-size:11px}
  .joker{width:62px;height:96px}
  .sc{width:calc(50% - 6px);min-height:150px}
  .shelf{gap:20px 8px}
}
"""

SCRIPT = """
<div id="loremask"><div id="lorecard">
  <div id="lorename"></div><div id="loretext"></div>
  <div id="lorehint">点任意处关闭</div></div></div>
<script>
(function(){
  var mask=document.getElementById('loremask'),
      nm=document.getElementById('lorename'),
      tx=document.getElementById('loretext'),timer=null;
  function show(el){ if(!el.dataset.lore)return;
    nm.textContent=el.dataset.name||''; tx.textContent=el.dataset.lore; mask.classList.add('on'); }
  mask.addEventListener('click',function(){mask.classList.remove('on')});
  document.querySelectorAll('[data-lore]').forEach(function(el){
    el.addEventListener('mouseenter',function(){timer=setTimeout(function(){show(el)},600)});
    el.addEventListener('mouseleave',function(){clearTimeout(timer)});
    el.addEventListener('touchstart',function(){timer=setTimeout(function(){show(el)},500)},{passive:true});
    el.addEventListener('touchend',function(){clearTimeout(timer)});
    el.addEventListener('touchmove',function(){clearTimeout(timer)});
    el.addEventListener('click',function(){clearTimeout(timer);show(el)});
  });
})();
</script>
"""


def _logo():
    return ('<div class="logo"><span class="mark"></span>'
            f'<span>月幕万象</span><small>{px("MOONLIT", h=11, gap=2)}</small></div>')


def _right(st):
    return (f'<div class="right"><span class="it"><span class="dot"></span>{px("ANTE", h=9, gap=2)}'
            f'&nbsp;{px(st.get("ante", 1), h=11)}</span>'
            f'<span class="it">{px("$", h=11)}{px(st.get("money", 0), h=11)}</span>'
            f'<span class="it">总分&nbsp;{px(format(st.get("run_score", 0), ","), h=11)}</span></div>')


def shell(title, active, body, state=None, live=False):
    nav = "".join(
        f'<a href="{href}"{" class=on" if name == active else ""}>{name}</a>'
        for name, href in PAGES)
    right = _right(state) if state else ""
    refresh = '<meta http-equiv="refresh" content="5">' if live else ""
    return f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 月幕万象</title><style>{CSS}</style></head><body>
<div class="nav">{_logo()}<div class="tabs">{nav}</div>{right}</div>
<div class="wrap">{body}</div>
{SCRIPT}
</body></html>"""


def card_html(c, lore="", debuffed=False, fly=None, sel=False, fresh=None):
    suit = c.get("suit", "S")
    cls = "card" + (" red" if suit in SUIT_RED else "") + (" debuff" if debuffed else "")
    if sel:
        cls += " sel"
    if fly is not None:
        cls += " fly"
        style_fly = f' style="--i:{fly}"'
    elif fresh is not None:
        cls += " fresh"
        style_fly = f' style="--i:{fresh}"'
    else:
        style_fly = ""
    label = f'{rank_txt(c.get("rank"))}{SUIT_SYM.get(suit, "")}'
    attr = f' data-lore="{esc(lore)}" data-name="{esc(label)}"' if lore else ""
    style = f' style="box-shadow:{EDITION_GLOW[c.get("edition")]}"' if c.get("edition") in EDITION_GLOW else ""
    if c.get("enhancement") == "stone":
        return f'<div class="{cls} stone"{attr}{style}{style_fly}><div class="stone-face">石</div></div>'
    tags = ""
    if c.get("enhancement"):
        tags += f'<div class="enh">{ENH_TXT.get(c["enhancement"], c["enhancement"])}</div>'
    if c.get("edition"):
        tags += f'<div class="ed">{EDITION_TXT.get(c["edition"], c["edition"])}</div>'
    if c.get("seal"):
        tags += f'<div class="seal" style="background:{SEAL_COLOR.get(c["seal"], "#B5AEBB")}"></div>'
    return (f'<div class="{cls}"{attr}{style}{style_fly}>'
            f'<div class="corner tl"><span class="r">{rank_txt(c.get("rank"))}</span>'
            f'<span class="s">{SUIT_SYM.get(suit, suit)}</span></div>'
            f'<div class="pip">{SUIT_SYM.get(suit, suit)}</div>'
            f'<div class="corner br"><span class="r">{rank_txt(c.get("rank"))}</span>'
            f'<span class="s">{SUIT_SYM.get(suit, suit)}</span></div>{tags}</div>')


def joker_html(meta, inst):
    flags = "".join(f'<div class="jflag">{t}</div>' for t, k in
                    (("永恒", "eternal"), ("易逝", "perishable"), ("租赁", "rental")) if inst.get(k))
    ed = inst.get("edition", "")
    style = f' style="box-shadow:{EDITION_GLOW[ed]}"' if ed in EDITION_GLOW else ""
    badge = f'<div class="jed">{EDITION_TXT.get(ed, ed)}</div>' if ed else ""
    lore = meta.get("lore", "")
    attr = f' data-lore="{esc(lore)}" data-name="{esc(meta.get("name", ""))}"' if lore else ""
    return (f'<div class="joker"{attr}{style}><div class="jname">{esc(meta.get("name", "?"))}</div>'
            f'<div class="jdesc">{esc(meta.get("desc", ""))}</div>{badge}{flags}</div>')


def _stat(label, value, cls="", h=22):
    """一个数字格。value 是数字时画成像素数字。"""
    if isinstance(value, (int, float)):
        val = pnum(value, h=h)
    else:
        val = value
    return (f'<div class="stat{(" " + cls) if cls else ""}"><div class="lbl">{label}</div>'
            f'<div class="val">{val}</div></div>')


# ─────────────────────────── 五个页面 ───────────────────────────

def _lore_read(p):
    v = p.get("lore_read")
    if isinstance(v, int):
        return v
    if isinstance(v, (list, set, tuple)):
        return len(v)
    if isinstance(v, dict):
        return sum(len(x) for x in v.values() if hasattr(x, "__len__"))
    return 0


def page_home(state, ctx):
    """主界面：这一局走到哪"""
    hands, bosses = ctx.get("hands", {}), ctx.get("bosses", {})
    stakes, decks = ctx.get("stakes", {}), ctx.get("decks", {})
    titles = ctx.get("titles", {})
    p = state.get("profile") or {}

    levels = state.get("hand_levels") or {}
    usage = state.get("hand_usage") or {}
    lv_rows = ""
    for key, row in hands.items():
        nm = row[0] if isinstance(row, (list, tuple)) else row
        lore = (ctx.get("lore_hands") or {}).get(key, "")
        attr = f' data-lore="{esc(lore)}" data-name="{esc(nm)}"' if lore else ""
        lv_rows += (f'<div class="lvrow"{attr}><span class="lvname">{esc(nm)}</span>'
                    f'<span class="lvn">LV.{levels.get(key, 1)}</span>'
                    f'<span class="lvu">{usage.get(key, 0)}次</span></div>')

    stake_row = stakes.get(state.get("stake", 1))
    stake_nm = stake_row[0] if isinstance(stake_row, (list, tuple)) else f'难度{state.get("stake",1)}'
    deck_row = decks.get(state.get("deck_id", "moon"))
    deck_nm = deck_row[0] if isinstance(deck_row, (list, tuple)) else state.get("deck_id", "")
    title_row = titles.get(p.get("equipped_title", "beloved")) or {}

    cur_stake = state.get("stake", 1)
    stake_cells = ""
    for k in sorted(stakes):
        row = stakes[k]
        nm = row[0] if isinstance(row, (list, tuple)) else str(k)
        dsc = row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else ""
        lore = (ctx.get("lore_stakes") or {}).get(k, "")
        attr = f' data-lore="{esc(lore)}" data-name="{esc(nm)}"' if lore else ""
        cls = "stk on" if k == cur_stake else ("stk done" if k < cur_stake else "stk")
        stake_cells += (f'<div class="{cls}"{attr}><div class="stkn">{esc(nm)}</div>'
                        f'<div class="stkd">{esc(dsc)}</div></div>')

    chs = ctx.get("challenges") or {}
    cur_ch = state.get("challenge", "none")
    ch_cells = ""
    for k, row in chs.items():
        nm = row[0] if isinstance(row, (list, tuple)) else str(k)
        dsc = row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else ""
        lore = (ctx.get("lore_challenges") or {}).get(k, "")
        attr = f' data-lore="{esc(lore)}" data-name="{esc(nm)}"' if lore else ""
        ch_cells += (f'<div class="chl{" on" if k == cur_ch else ""}"{attr}>'
                     f'<div class="chn">{esc(nm)}</div><div class="chd">{esc(dsc)}</div></div>')

    vouchers_meta = ctx.get("vouchers") or {}
    v_cells = ""
    for vid in (state.get("vouchers") or []):
        vm = vouchers_meta.get(vid) or {}
        lore = vm.get("lore", "") if isinstance(vm, dict) else ""
        attr = f' data-lore="{esc(lore)}" data-name="{esc(vm.get("name", vid))}"' if lore else ""
        v_cells += (f'<div class="vch"{attr}><div class="vn">{esc(vm.get("name", vid))}</div>'
                    f'<div class="vd">{esc(vm.get("desc", ""))}</div></div>')

    usage = state.get("hand_usage") or {}
    top_used = sorted(usage.items(), key=lambda kv: -kv[1])[:6]
    use_cells = "".join(
        f'<div class="ucell"><div class="un">{esc((hands.get(k) or [k])[0])}</div>'
        f'<div class="uv">{pnum(v, h=16)}</div></div>' for k, v in top_used if v)

    hist = state.get("hand_history") or []
    hist_rows = "".join(
        f'<div class="hrow"><span class="tag">第{h.get("ante")}幕</span>'
        f'<span>{esc((hands.get(h.get("hand")) or [h.get("hand")])[0])}</span>'
        f'<span class="hs">{h.get("score", 0):,}</span>'
        f'<span class="ht">/ {h.get("target", 0):,}</span></div>'
        for h in hist[-12:])

    return f"""
<div class="grid3">
  {_stat("当前幕", state.get('ante', 1), "deep")}
  {_stat("本局总分", state.get('run_score', 0))}
  {_stat("月币", px(f"${state.get('money', 0)}", h=22), "pink")}
</div>
<div class="grid2">
  <div class="panel"><div class="ptitle">这一局</div>
    <div class="kv"><span>难度</span><b class="tag pink">{esc(stake_nm)}</b></div>
    <div class="kv"><span>牌组</span><b>{esc(deck_nm)}</b></div>
    <div class="kv"><span>称号</span><b class="pk">👑 {esc(title_row.get('name','—'))}</b></div>
    <div class="kv"><span>构筑名</span><b>{esc(state.get('build_name') or '未命名')}</b></div>
    <div class="kv"><span>seed</span><b class="mono">{state.get('seed','—')}</b></div>
    <div class="kv"><span>连胜</span><b>{state.get('win_streak',0)}</b></div>
    <div class="kv"><span>已读题记</span><b class="pk">{_lore_read(p)} 条</b></div>
  </div>
  <div class="panel"><div class="ptitle">牌型等级 <span class="hint">有粉点的能点开看题记</span></div>{lv_rows}</div>
</div>
<div class="grid2">
  <div class="panel"><div class="ptitle">设施 · 这一局买下的（{len(state.get('vouchers') or [])} 件）</div>
    <div class="vchwrap">{v_cells or '<div class="empty">还没买过设施</div>'}</div></div>
  <div class="panel"><div class="ptitle">本局战绩</div>
    <div class="grid2" style="gap:10px">
      {_stat("单手最高", state.get('run_best_hand', 0), "pink", h=18)}
      {_stat("赢下的盲注", state.get('rounds_won', 0), "deep", h=18)}
    </div>
    <div class="ptitle" style="margin:14px 0 8px">打过哪些牌型</div>
    <div class="usewrap">{use_cells or '<div class="empty">还没出过牌</div>'}</div>
  </div>
</div>
<div class="panel"><div class="ptitle">难度 · 八档 <span class="hint">粉框是当前，打勾是走过的</span></div>
  <div class="stkwrap">{stake_cells}</div></div>
<div class="panel"><div class="ptitle">挑战模式 · {len(chs)} 种</div>
  <div class="chlwrap">{ch_cells}</div></div>
<div class="panel"><div class="ptitle">这一局打过的每一手</div>
  {hist_rows or '<div class="empty">还没出牌</div>'}</div>
<style>
.kv{{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:13px;padding:7px 2px;
  border-bottom:2px dashed var(--lav-l);color:var(--muted)}}
.kv:last-child{{border-bottom:0}}
.kv b{{color:var(--text);font-weight:700;text-align:right;overflow-wrap:anywhere}}
.kv b.pk{{color:var(--pink-d)}}
.kv b.mono{{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;font-weight:400}}
.lvrow{{display:flex;justify-content:space-between;align-items:center;font-size:13px;padding:6px 18px 6px 8px;
  color:var(--text);position:relative;border-bottom:1px solid var(--lav-ll)}}
.lvrow:hover{{background:var(--lav-ll)}}
.lvname{{flex:1}}
.lvn{{color:var(--lav-dd);font-weight:800;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px}}
.lvu{{color:var(--faint);width:40px;text-align:right;font-size:12px}}
.vchwrap{{display:flex;flex-direction:column;gap:8px}}
.vch{{background:var(--lav-ll);border:2px solid var(--lav-l);border-left:4px solid var(--lav);padding:8px 10px;position:relative}}
.vn{{font-size:13px;font-weight:800;color:var(--lav-dd)}}
.vd{{font-size:11px;color:var(--muted);margin-top:2px;line-height:1.45}}
.usewrap{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}
.ucell{{background:var(--lav-ll);border:2px solid var(--lav-l);padding:6px;text-align:center}}
.un{{font-size:11px;color:var(--muted)}}
.uv{{color:var(--lav-dd);margin-top:2px}}
.stkwrap{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
.stk{{background:#fff;border:3px solid var(--lav-l);padding:9px 10px;position:relative;color:var(--faint)}}
.stk.on{{border-color:var(--pink);background:var(--pink-l);box-shadow:3px 3px 0 rgba(230,168,177,.4);color:var(--text)}}
.stk.done{{border-color:var(--lav);color:var(--muted)}}
.stk.done::before{{content:"✓";position:absolute;top:4px;right:8px;color:var(--lav-dd);font-weight:900;font-size:12px}}
.stkn{{font-size:13px;font-weight:800}}
.stk.on .stkn{{color:var(--pink-d)}}
.stk.done .stkn{{color:var(--lav-dd)}}
.stkd{{font-size:10px;line-height:1.45;margin-top:4px}}
.chlwrap{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}}
.chl{{background:#fff;border:2px solid var(--lav-l);padding:8px 10px;position:relative}}
.chl.on{{border-color:var(--pink);background:var(--pink-l)}}
.chn{{font-size:12px;font-weight:800;color:var(--lav-dd)}}
.chl.on .chn{{color:var(--pink-d)}}
.chd{{font-size:10px;color:var(--muted);line-height:1.4;margin-top:3px}}
.hrow{{display:flex;gap:12px;align-items:center;font-size:12px;padding:7px 4px;border-bottom:2px dashed var(--lav-l);color:var(--muted)}}
.hrow:last-child{{border-bottom:0}}
.hrow .hs{{margin-left:auto;color:var(--text);font-weight:800}} .hrow .ht{{color:var(--faint)}}
@media (max-width:820px){{
  .stkwrap,.chlwrap{{grid-template-columns:1fr 1fr;gap:6px}}
  .stk{{padding:7px 8px;border-width:2px}}
}}
</style>"""


def page_table(state, ctx):
    """牌桌：打牌的那一刻"""
    hands, bosses = ctx.get("hands", {}), ctx.get("bosses", {})
    jokers_meta, log = ctx.get("jokers", {}), ctx.get("log", "")
    cards = {c["uid"]: c for c in state.get("cards", [])}
    hand = [cards[u] for u in (state.get("hand") or []) if u in cards]
    this_hand = ctx.get("this_hand") or []
    played = [cards[u] for u in this_hand if u in cards]

    sel_uids = set(ctx.get("selected") or [])
    fresh_uids = set(ctx.get("fresh_uids") or [])
    score, target = state.get("score", 0), state.get("target", 0)
    pct = min(100, int(score * 100 / target)) if target else 0
    blind = {0: "小盲注", 1: "大盲注", 2: "幕主"}.get(state.get("blind", 0), "—")
    blind_en = {0: "SMALL BLIND", 1: "BIG BLIND", 2: "BOSS"}.get(state.get("blind", 0), "BLIND")
    bkey = state.get("boss") or ""
    brow = bosses.get(bkey)
    bname = brow[0] if brow else bkey
    brule = brow[1] if brow and len(brow) > 1 else ""
    blore = (ctx.get("lore_bosses") or {}).get(bkey, "")
    battr = f' data-lore="{esc(blore)}" data-name="{esc(bname)}"' if blore else ""

    jk = "".join(joker_html(jokers_meta.get(i.get("id"), {}), i) for i in state.get("jokers", []))
    jk += '<div class="joker empty"></div>' * max(0, 5 - len(state.get("jokers", [])))

    hist = state.get("hand_history") or []
    last = (hist[-1] if hist else {}) if this_hand else {}   # 台上空着时分数也归零
    lkey = state.get("last_hand") or last.get("hand", "")
    lrow = hands.get(lkey)
    lname = lrow[0] if lrow else lkey
    llore = (ctx.get("lore_hands") or {}).get(lkey, "")
    lattr = f' data-lore="{esc(llore)}" data-name="{esc(lname)}"' if llore else ""

    log_html = ""
    for line in (log or "").split("\n"):
        t = line.strip()
        if not t or t.startswith("[STATE]"):
            continue
        cls = ("lg star" if t.startswith("★") else
               "lg lore" if t[:1] in "💌💕" else
               "lg ach" if t[:1] in "💍🏆" else
               "lg call" if t[:1] in "💬💞" else
               "lg good" if t[:1] in "✨🎁💡" else
               "lg play" if t.startswith(("打出：", "结算")) else "lg")
        log_html += f'<div class="{cls}">{esc(t)}</div>'

    cmd_log = ctx.get("cmd_log") or [{}]
    last_cmd = cmd_log[-1] if cmd_log else {}

    return f"""
<div class="statusbar">
  <span class="sdot"></span>
  <span class="stext"><code>{esc(last_cmd.get("c", "还没动手"))}</code>{
    (' <span class="sarrow">→</span> <b>' + esc(last_cmd["cards"]) + '</b>')
    if last_cmd.get("cards") else ''}</span>
  <span class="stime">{esc(last_cmd.get("t", ""))}</span>
</div>
<div class="tablegrid">
  <div>
    <div class="panel"><div class="ptitle">饰物 {len(state.get('jokers',[]))}/5</div>
      <div style="display:flex;gap:9px">{jk}</div></div>
    <div class="console">
      <div class="screen">
        <div class="screen-in">
          <div class="shead">
            <div><div class="mission">{px(f"ANTE {state.get('ante', 1)} · {blind_en}", h=13, gap=2)}</div>
              <div class="loc">第 {state.get('ante', 1)} 幕 · {blind}</div></div>
            <div class="cases"><div class="loc">本轮</div><div class="cnum">{pnum(score, h=20)}</div></div>
          </div>
          <div class="handname"{lattr}>{esc(lname) or '&nbsp;'}</div>
          <div class="scoreline">
            <div class="chip" data-count="{last.get('score',0)}">{last.get('score',0):,}</div><div class="x">分</div>
            <div class="mult">Lv.{(state.get('hand_levels') or {}).get(lkey,1)}</div></div>
          <div class="stage">
            <div class="cards played-row" style="justify-content:center">
              {"".join(card_html(c, fly=i) for i, c in enumerate(played)) or '<div class="stageempty">' + px("WAITING FOR CARDS", h=9, gap=2) + '</div>'}</div>
          </div>
          <div class="sfoot"><span>○ □ ⚡</span>{px("PRESS START TO CONTINUE_", h=8, gap=2)}</div>
        </div>
      </div>
      <div class="cbar"><i class="b1"></i><i class="b2"></i><i class="b3"></i>
        <span class="cpct">{px(f"{pct}%", h=11)}</span></div>
    </div>
    <div class="panel handzone">
      <div class="hlabel">手牌 {len(hand)} 张</div>
      <div class="cards" style="justify-content:center">
        {"".join(card_html(c, sel=(c["uid"] in sel_uids), fresh=(i if c["uid"] in fresh_uids else None)) for i, c in enumerate(hand))}</div>
    </div>
  </div>
  <div>
    <div class="panel">
      <div class="blindbox{' boss' if bkey else ''}"{battr}>
        <div class="bname">{blind}</div>
        {f'<div class="bossname">👑 {esc(bname)}</div><div class="brule">{esc(brule)}</div>' if bkey else ''}
      </div>
      <div class="grid2" style="margin-top:12px;gap:10px">
        {_stat("目标", target, "pink", h=18)}
        {_stat("本轮得分", score, "", h=18)}
      </div>
      <div class="bar"><i style="width:{pct}%"></i></div>
      <div class="grid2" style="margin-top:12px;gap:10px">
        {_stat("出手", state.get('hands_left', 0), "deep", h=20)}
        {_stat("弃牌", state.get('discards_left', 0), "pink", h=20)}
      </div>
    </div>
    <div class="panel cmdbox"><div class="ptitle">我敲的命令 <span class="hint">最近 {len(ctx.get("cmd_log") or [])} 条</span></div>
      {"".join('<div class="cmdrow"><span class="ct">' + esc(r.get("t","")) + '</span><code>' + esc(r.get("c","")) + '</code>' + ('<span class="cc">→ ' + esc(r["cards"]) + '</span>' if r.get("cards") else '') + '</div>' for r in reversed((ctx.get("cmd_log") or [])[-14:])) or '<div class="empty">还没敲过命令</div>'}
    </div>
    <div class="panel logbox"><div class="ptitle">这一手发生了什么</div>
      {log_html or '<div class="empty">还没出牌</div>'}</div>
  </div>
</div>
<style>
.statusbar{{background:#fff;border:3px solid var(--lav);border-left:8px solid var(--pink);box-shadow:4px 4px 0 var(--lav-l);
  padding:10px 14px;margin-bottom:16px;display:flex;align-items:center;gap:10px}}
.sdot{{width:9px;height:9px;background:#86efac;flex-shrink:0;animation:blip 1.8s steps(2) infinite}}
@keyframes blip{{50%{{opacity:.2}}}}
.stext{{font-size:13px;color:var(--text);flex:1;line-height:1.5;min-width:0;overflow-wrap:anywhere}}
.stext code{{font-family:ui-monospace,Menlo,Consolas,monospace;color:var(--lav-dd);
  background:var(--lav-ll);border:1px solid var(--lav-l);padding:1px 7px}}
.stext b{{color:var(--pink-d);font-size:14px;letter-spacing:1px}}
.sarrow{{color:var(--faint);margin:0 4px}}
.stime{{font-size:11px;color:var(--faint);flex-shrink:0;font-variant-numeric:tabular-nums}}
.tablegrid{{display:grid;grid-template-columns:1fr 330px;gap:16px;align-items:start}}
/* 牌桌 = 小游戏机：淡紫机身 + 深色 CRT 屏 */
.console{{background:var(--lav);border:4px solid var(--lav-d);box-shadow:8px 8px 0 var(--lav-l);padding:14px 14px 0;margin-bottom:16px}}
.screen{{position:relative;overflow:hidden;background:var(--screen);border:4px solid #1A1A1A;
  color:rgba(255,255,255,.72);padding:16px 20px}}
.screen::before{{content:"";position:absolute;inset:0;pointer-events:none;z-index:1;
  background:linear-gradient(rgba(18,16,16,0) 50%,rgba(0,0,0,.22) 50%),
    linear-gradient(90deg,rgba(255,0,0,.05),rgba(0,255,0,.02),rgba(0,0,118,.05));
  background-size:100% 4px,3px 100%}}
.screen-in{{position:relative;z-index:2}}
.shead{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:6px}}
.mission{{color:var(--pink);line-height:1}}
.loc{{font-size:11px;color:rgba(255,255,255,.55);letter-spacing:2px;margin-top:6px}}
.cases{{text-align:right;color:#fff}}
.cases .loc{{margin-top:0;margin-bottom:5px}}
.handname{{text-align:center;font-size:16px;font-weight:800;color:var(--pink);letter-spacing:4px;
  margin:6px 0 8px;min-height:24px;position:relative}}
.handname[data-lore]::after{{bottom:8px;right:auto;margin-left:6px;position:relative;display:inline-block}}
.scoreline{{display:flex;align-items:center;justify-content:center;gap:12px;margin-bottom:14px}}
.chip{{background:var(--lav);color:#fff;border-right:4px solid var(--lav-dd);border-bottom:4px solid var(--lav-dd);
  padding:4px 18px;font-size:26px;font-weight:900;min-width:100px;text-align:center;font-variant-numeric:tabular-nums}}
.mult{{background:var(--pink);color:#fff;border-right:4px solid var(--pink-d);border-bottom:4px solid var(--pink-d);
  padding:4px 16px;font-size:23px;font-weight:900}}
.x{{font-size:20px;font-weight:900;color:rgba(255,255,255,.8)}}
.card.sel{{transform:translateY(-18px);box-shadow:0 0 0 3px var(--pink),4px 4px 0 3px var(--pink-d);
  animation:lift .25s ease backwards}}
@keyframes lift{{from{{transform:translateY(0)}}to{{transform:translateY(-18px)}}}}
.card.fly{{animation:flyin .42s cubic-bezier(.2,.9,.3,1.3) backwards;animation-delay:calc(var(--i) * .09s)}}
@keyframes flyin{{
  0%{{transform:translateY(120px) scale(.72) rotate(-8deg);opacity:0}}
  70%{{transform:translateY(-8px) scale(1.06) rotate(2deg);opacity:1}}
  100%{{transform:none;opacity:1}}
}}
.card.fresh{{animation:dealin .38s cubic-bezier(.25,.9,.3,1.2) backwards;animation-delay:calc(var(--i) * .07s)}}
@keyframes dealin{{
  0%{{transform:translateY(-70px) rotate(6deg);opacity:0}}
  100%{{transform:none;opacity:1}}
}}
.chip.pop{{animation:pop .3s steps(3)}}
@keyframes pop{{50%{{transform:scale(1.14)}}}}
.stage{{background:rgba(255,255,255,.03);border:2px dashed rgba(190,177,209,.35);
  padding:16px 12px;min-height:130px;display:flex;align-items:center;justify-content:center}}
.stageempty{{color:rgba(255,255,255,.4)}}
.played-row .card{{width:70px;height:99px;box-shadow:4px 4px 0 rgba(0,0,0,.45);border-color:#fff}}
.played-row .card .r{{font-size:16px}} .played-row .card .pip{{font-size:30px}}
.sfoot{{display:flex;justify-content:space-between;align-items:center;margin-top:12px;padding-top:10px;
  border-top:1px solid rgba(255,255,255,.12);color:rgba(255,255,255,.55);font-size:12px}}
.sfoot span{{letter-spacing:6px;color:rgba(255,255,255,.35)}}
.cbar{{display:flex;align-items:center;gap:14px;padding:12px 4px 14px}}
.cbar i{{display:block;flex:none}}
.cbar .b1{{width:30px;height:30px;border-radius:50%;background:var(--pink);box-shadow:inset -3px -3px 0 var(--pink-d)}}
.cbar .b2{{width:30px;height:30px;border-radius:50%;background:#F1ECF7;box-shadow:inset -3px -3px 0 var(--lav-d)}}
.cbar .b3{{width:52px;height:10px;background:var(--lav-dd)}}
.cpct{{margin-left:auto;color:#fff;background:var(--pink);border-right:4px solid var(--pink-d);border-bottom:4px solid var(--pink-d);padding:5px 12px}}
.handzone .card{{width:62px;height:88px}}
.handzone .card .r{{font-size:14px}} .handzone .card .s{{font-size:10px}}
.handzone .card .pip{{font-size:26px}}
.hlabel{{text-align:center;font-size:12px;color:var(--muted);letter-spacing:4px;margin-bottom:12px}}
.blindbox{{background:var(--lav-ll);border:3px solid var(--lav);padding:12px;text-align:center;position:relative}}
.blindbox.boss{{background:var(--pink-l);border-color:var(--pink)}}
.bname{{font-size:19px;font-weight:800;letter-spacing:3px;color:var(--lav-dd)}}
.blindbox.boss .bname{{color:var(--pink-d)}}
.bossname{{font-size:14px;font-weight:800;color:var(--text);margin-top:5px}}
.brule{{font-size:12px;color:var(--pink-d);margin-top:3px;line-height:1.45}}
.bar{{height:10px;background:var(--lav-ll);border:2px solid var(--lav);overflow:hidden;margin-top:12px}}
.bar>i{{display:block;height:100%;background:repeating-linear-gradient(90deg,var(--pink) 0 8px,var(--pink-d) 8px 10px)}}
.cmdbox{{max-height:270px;overflow-y:auto}}
.cmdrow{{display:flex;gap:9px;align-items:baseline;font-size:12px;padding:4px 7px;margin-bottom:3px;
  background:var(--lav-ll);border-left:3px solid transparent}}
.cmdrow:nth-child(2){{background:var(--pink-l);border-left-color:var(--pink)}}
.ct{{color:var(--faint);font-size:10px;flex-shrink:0;font-variant-numeric:tabular-nums}}
.cmdrow code{{color:var(--lav-dd);font-family:ui-monospace,Menlo,Consolas,monospace;word-break:break-all}}
.cmdrow:nth-child(2) code{{color:var(--pink-d);font-weight:700}}
.cc{{color:var(--pink-d);font-size:11px;margin-left:auto;letter-spacing:1px;white-space:nowrap}}
.logbox{{max-height:540px;overflow-y:auto}}
.logbox .lg{{margin-bottom:6px}}
.lg{{font-size:12px;line-height:1.6;color:var(--text);padding:5px 9px;background:var(--lav-ll);border-left:3px solid var(--lav-l)}}
.lg.play{{font-weight:800;background:#fff;border:2px solid var(--lav);border-left-width:3px}}
.lg.star{{background:var(--pink-l);border-left-color:var(--pink);color:var(--pink-d)}}
.lg.ach{{background:#FBF5E6;border-left-color:var(--warn);color:#9A7A33;font-weight:700}}
.lg.lore{{background:var(--lav-ll);border-left-color:var(--lav-dd);color:var(--lav-dd);line-height:1.8}}
.lg.call{{background:#EEF5F0;border-left-color:var(--ok);color:#5E8669}}
.lg.good{{background:#EEF2F9;border-left-color:#8FA8D3;color:#5F77A3}}
@media (max-width:820px){{
  .console{{padding:8px 8px 0;box-shadow:4px 4px 0 var(--lav-l);margin-bottom:12px}}
  .shead .loc{{font-size:10px}}
  .sfoot{{display:none}}
  .cbar{{padding:8px 2px 10px;gap:10px}}
  .cbar .b1,.cbar .b2{{width:22px;height:22px}}
  .cbar .b3{{width:38px;height:8px}}
  .played-row .card{{width:54px;height:77px}}
  .handzone .cards{{flex-wrap:nowrap;gap:4px}}
  .handzone .card{{flex:1 1 0;width:auto;max-width:58px;height:auto;aspect-ratio:5 / 7}}
  .handzone .card .pip{{font-size:16px}}
  .handzone .card .r{{font-size:10px}} .handzone .card .s{{font-size:7px}}
  .handzone .card .tl{{top:2px;left:3px}} .handzone .card .br{{bottom:2px;right:3px}}
  .scoreline{{gap:7px}}
}}
</style>"""


def page_shop(state, ctx):
    """商店：货架、月币、卡包"""
    shop = state.get("shop") or {}
    items = (shop.get("offers") or []) + (shop.get("packs") or [])
    if shop.get("voucher"):
        items = items + [shop["voucher"]]
    rows = ""
    for it in items:
        kind = it.get("kind")
        lore = ""
        if kind == "joker":
            meta = (ctx.get("jokers") or {}).get(it.get("id"), {})
            name, desc = meta.get("name", it.get("id")), meta.get("desc", "")
            lore = meta.get("lore", "")
            tag, tcls = "饰物", "pink"
        elif kind == "pack":
            prow = (ctx.get("packs") or {}).get(it.get("id"))
            name = prow[0] if prow else it.get("id")
            size = {"normal": "标准", "jumbo": "加量", "mega": "巨型"}.get(it.get("size", "normal"), "")
            name, desc = f"{size}{name}", ""
            lore = (ctx.get("lore_packs") or {}).get(it.get("id"), "")
            tag, tcls = "卡包", ""
        elif kind == "voucher":
            vrow = (ctx.get("vouchers") or {}).get(it.get("id")) or {}
            name, desc = vrow.get("name", it.get("id")), vrow.get("desc", "")
            lore = (ctx.get("lore_vouchers") or {}).get(it.get("id"), "")
            tag, tcls = "设施", "deep"
        else:
            src = {"arcana": ctx.get("arcana"), "planet": ctx.get("planets"),
                   "spectral": ctx.get("spectrals")}.get(kind) or {}
            row = src.get(it.get("id"))
            name = row[0] if row else it.get("id")
            desc = row[1] if row and len(row) > 1 else ""
            tag = {"arcana": "秘仪", "planet": "星图", "spectral": "幻灵"}.get(kind, kind)
            tcls = ""
        attr = f' data-lore="{esc(lore)}" data-name="{esc(name)}"' if lore else ""
        rows += (f'<div class="sc"{attr}><div class="scno">{px(it.get("shop_id","?"), h=9)}</div>'
                 f'<div class="sccost">{px("$" + str(it.get("cost", 0)), h=11)}</div>'
                 f'<div class="sctag {tcls}">{tag}</div>'
                 f'<div class="scname">{esc(name)}</div>'
                 f'<div class="scdesc">{esc(desc)}</div></div>')

    pack = state.get("pack_state")
    pack_html = ""
    if pack:
        opts = ""
        for i, o in enumerate(pack.get("options", []), 1):
            nm = (o.get("card") and f'{rank_txt(o["card"]["rank"])}{SUIT_SYM.get(o["card"]["suit"],"")}') or o.get("id", "")
            opts += f'<div class="popt"><span class="tag">{i}</span> {esc(nm)}</div>'
        pack_html = (f'<div class="panel"><div class="ptitle">正在拆包 · 还可选 {pack.get("picks",0)} 项</div>'
                     f'{opts}</div>')

    reroll = 0 if state.get("free_rerolls") else state.get("reroll_cost", 0)
    jokers_row = ""
    for inst in state.get("jokers", []):
        jokers_row += joker_html((ctx.get("jokers") or {}).get(inst.get("id"), {}), inst)
    jokers_row += '<div class="joker empty"></div>' * max(0, 5 - len(state.get("jokers", [])))

    return f"""
<div class="shopwrap">
  <div class="shopside">
    <div class="signbox"><div class="sign">{px("SHOP", h=28, gap=2)}</div><div class="signsub">来变强吧！</div></div>
    <div class="pbtn">下一个回合 →</div>
    <div class="pbtn sec">重掷 {px("$" + str(reroll), h=12)}</div>
    <div class="sgrid">
      {_stat("月币", px(f"${state.get('money', 0)}", h=20), "pink")}
      {_stat("饰物位", px(f"{len(state.get('jokers', []))}/5", h=20), "deep")}
    </div>
    <div class="sgrid">
      {_stat("幕", state.get('ante', 1), "deep", h=20)}
      {_stat("总分", state.get('run_score', 0), "", h=14)}
    </div>
  </div>
  <div class="shopmain">
    <div class="panel jokerbar">{jokers_row}<div class="deckcnt">牌库<br>{px(f"{len(state.get('draw', []) or [])}/{len(state.get('cards', []))}", h=12)}</div></div>
    <div class="panel shelfbox">
      <div class="ptitle">货架 <span class="hint">有粉点的能点开看题记</span></div>
      <div class="shelf">{rows or '<div class="empty">当前不在商店</div>'}</div>
    </div>
    {pack_html}
  </div>
</div>
<style>
.shopwrap{{display:grid;grid-template-columns:240px 1fr;gap:16px;align-items:start}}
.shopside{{display:flex;flex-direction:column;gap:12px}}
.signbox{{background:var(--screen);border:4px solid #1A1A1A;outline:4px solid var(--lav);
  box-shadow:8px 8px 0 4px var(--lav-l);padding:16px 10px;text-align:center;position:relative;overflow:hidden;margin:4px}}
.signbox::before{{content:"";position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(rgba(18,16,16,0) 50%,rgba(0,0,0,.22) 50%);background-size:100% 4px}}
.sign{{color:var(--pink);position:relative}}
.signsub{{font-size:13px;color:rgba(255,255,255,.7);margin-top:8px;letter-spacing:3px;position:relative}}
.sgrid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.shopmain{{display:flex;flex-direction:column;gap:0}}
.jokerbar{{display:flex;gap:9px;align-items:center}}
.deckcnt{{margin-left:auto;font-size:11px;color:var(--muted);text-align:center;line-height:1.8;padding-left:8px}}
.deckcnt svg{{color:var(--lav-dd)}}
.shelf{{display:flex;gap:22px 18px;flex-wrap:wrap;padding-top:18px}}
.sc{{width:140px;min-height:180px;background:#fff;border:4px solid var(--lav);box-shadow:4px 4px 0 rgba(190,177,209,.4);
  padding:16px 11px 12px;position:relative;color:var(--text);display:flex;flex-direction:column;transition:transform .1s,box-shadow .1s}}
.sc::before{{content:"";position:absolute;inset:2px;border:2px solid var(--lav-l);pointer-events:none}}
.sc:hover{{transform:translate(-2px,-2px);box-shadow:6px 6px 0 rgba(190,177,209,.4)}}
.scno{{position:absolute;top:-14px;left:-10px;min-width:26px;height:26px;padding:0 4px;background:var(--lav-dd);color:#fff;
  display:flex;align-items:center;justify-content:center}}
.sccost{{position:absolute;top:-16px;left:50%;transform:translateX(-50%);background:var(--pink);color:#fff;
  border-right:3px solid var(--pink-d);border-bottom:3px solid var(--pink-d);padding:4px 9px;white-space:nowrap;line-height:0}}
.sctag{{align-self:flex-start;font-size:10px;font-weight:700;padding:1px 6px;margin-bottom:8px;
  color:var(--lav-dd);background:var(--lav-l);border:1px solid var(--lav)}}
.sctag.pink{{color:var(--pink-d);background:var(--pink-l);border-color:var(--pink)}}
.sctag.deep{{color:#fff;background:var(--lav-dd);border-color:var(--lav-dd)}}
.scname{{font-size:14px;font-weight:800;line-height:1.25;margin-bottom:6px;color:var(--pink-d)}}
.scdesc{{font-size:11px;line-height:1.45;color:var(--muted);flex:1}}
.sc[data-lore]::after{{bottom:8px;right:8px}}
.popt{{font-size:13px;color:var(--text);padding:7px 10px;background:var(--lav-ll);border:2px solid var(--lav-l);margin-bottom:6px}}
@media (max-width:820px){{
  .signbox{{margin:4px 4px 8px;box-shadow:5px 5px 0 4px var(--lav-l)}}
  .sign svg{{height:22px;width:auto}}
}}
</style>"""


def page_lore(state, ctx):
    """收藏：题记 + 成就墙"""
    p = state.get("profile") or {}
    got = set(p.get("achievements") or [])
    ach = ctx.get("achievements") or {}
    seen = p.get("seen") or {}

    ach_on, ach_off = "", ""
    for key, a in sorted(ach.items(), key=lambda kv: (kv[0] not in got, kv[0])):
        on = key in got
        if on:
            attr = (f' data-lore="{esc(a.get("lore",""))}" data-name="{esc(a.get("name",key))}"'
                    if a.get("lore") else "")
            ach_on += (f'<div class="ac on"{attr}><div class="an">{esc(a.get("name", key))}</div>'
                       f'<div class="ad">{esc(a.get("desc",""))}</div></div>')
        else:
            ach_off += (f'<div class="ac"><div class="an">？？？</div>'
                        f'<div class="ad">{esc(a.get("hint","") or a.get("desc",""))}</div></div>')
    ach_pct = int(len(got) * 100 / len(ach)) if ach else 0

    # 信物碎片：一句话拆成四片，各自挂在不同成就上
    got_pieces = set(p.get("keepsakes") or [])
    ks_html = ""
    for sid, st_ in (ctx.get("keepsake_sets") or {}).items():
        pieces = st_.get("pieces") if isinstance(st_, dict) else ()
        rows = ""
        have = 0
        for pid, text, need in pieces:
            on = pid in got_pieces
            if on:
                have += 1
            rows += (f'<div class="kp{" on" if on else ""}">'
                     f'{esc(text) if on else "▫▫▫▫▫▫"}</div>')
        ks_html += (f'<div class="kset"><div class="kname">{esc(st_.get("name", sid))}'
                    f'<span class="tag">{have}/{len(pieces)}</span></div>{rows}</div>')

    # 构筑共鸣：触发过的才亮出长文（seen_combos 里混存了构筑命名，得分开数）
    seen_all = set(p.get("seen_combos") or [])
    combo_table = ctx.get("combo_lore") or {}
    seen_combos = seen_all & set(combo_table)
    build_names = sorted(seen_all - set(combo_table))
    cb_html = ""
    for name, texts in combo_table.items():
        on = name in seen_combos
        txt = (texts[0] if isinstance(texts, (list, tuple)) else str(texts)) if on else ""
        attr = f' data-lore="{esc(txt)}" data-name="{esc(name)}"' if on else ""
        cb_html += (f'<div class="cb{" on" if on else ""}"{attr}>'
                    f'{esc(name) if on else "？？？"}</div>')
    bn_html = "".join(f'<div class="bn">{esc(x)}</div>' for x in build_names)

    # 宿敌录：跟哪个幕主结过账
    riv = p.get("rivalry") or {}
    bosses_meta = ctx.get("bosses") or {}
    riv_html = ""
    for bid, r in sorted(riv.items(), key=lambda kv: -kv[1].get("encounters", 0)):
        row = bosses_meta.get(bid)
        nm = row[0] if row else bid
        riv_html += (f'<div class="riv"><span class="rn">{esc(nm)}</span>'
                     f'<span class="tag">{r.get("wins",0)}胜</span>'
                     f'<span class="tag pink">{r.get("losses",0)}负</span>'
                     f'<span class="re">遭遇{r.get("encounters",0)}次</span></div>')

    # 只有这四类真的有题记（挂在各自表的 lore 字段上）
    LORE_TABLES = [("jokers", "饰物"), ("vouchers", "设施"),
                   ("titles", "称号"), ("achievements", "成就")]
    sections = ""
    total = 0
    for cat, label in LORE_TABLES:
        table = ctx.get(cat) or {}
        items = ""
        n = 0
        for key, row in table.items():
            lore = row.get("lore", "") if isinstance(row, dict) else ""
            if not lore:
                continue
            n += 1
            total += 1
            nm = row.get("name", key) if isinstance(row, dict) else key
            items += (f'<div class="lit" data-lore="{esc(lore)}" data-name="{esc(nm)}">'
                      f'{esc(nm)}</div>')
        if items:
            sections += (f'<div class="panel"><div class="ptitle">{label}（{n} 条）</div>'
                         f'<div class="litwrap">{items}</div></div>')

    return f"""
<div class="grid3">
  {_stat("成就", px(f"{len(got)}/{len(ach)}", h=22), "pink")}
  {_stat("题记总数", total, "deep")}
  {_stat("信物碎片", len(p.get('keepsakes') or []))}
</div>
<div class="panel">
  <div class="ptitle">成就 · 已解锁 {len(got)} / {len(ach)}</div>
  <div class="pbar"><i style="width:{ach_pct}%"></i><span>{px(f"{ach_pct}%", h=10)}</span></div>
  <div class="achwall" style="margin-top:14px">{ach_on or '<div class="empty">一个都还没解锁</div>'}</div>
  <details class="drawer"><summary>还没解锁的 {len(ach)-len(got)} 个（点开看条件）</summary>
    <div class="achwall" style="margin-top:10px">{ach_off}</div></details>
</div>
<div class="panel"><div class="ptitle">信物碎片 · 拼成一句话 <span class="hint">{len(got_pieces)} 片已得</span></div>
  {ks_html}</div>
{f'<div class="panel"><div class="ptitle">构筑命名 · 游戏给我的牌组起过的名字（{len(build_names)} 个）</div><div class="cbwrap">{bn_html}</div></div>' if bn_html else ''}
<div class="panel"><div class="ptitle">构筑共鸣 · 触发过 {len(seen_combos)}/{len(combo_table)} <span class="hint">关键组件真实联动+高分才显形，没触发的不剧透名字</span></div>
  <div class="cbwrap">{cb_html}</div></div>
{f'<div class="panel"><div class="ptitle">宿敌录 · 跟幕主的旧账</div>{riv_html}</div>' if riv_html else ''}
{sections}
<style>
.pbar{{height:24px;background:var(--lav-ll);border:3px solid var(--lav);overflow:hidden;position:relative}}
.pbar>i{{display:block;height:100%;background:repeating-linear-gradient(90deg,var(--pink) 0 10px,var(--pink-d) 10px 12px)}}
.pbar>span{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--lav-dd)}}
.drawer{{margin-top:14px;border-top:2px dashed var(--lav-l);padding-top:12px}}
.drawer summary{{cursor:pointer;font-size:13px;color:var(--lav-dd);padding:8px 12px;min-height:40px;
  background:#fff;border:3px solid var(--lav);box-shadow:3px 3px 0 var(--lav-l);list-style:none;user-select:none;display:inline-flex;align-items:center}}
.drawer summary:hover{{background:var(--lav-ll)}}
.drawer summary::-webkit-details-marker{{display:none}}
.drawer summary::before{{content:"▸";color:var(--pink-d);margin-right:6px}}
.drawer[open] summary::before{{content:"▾"}}
.kset{{background:var(--lav-ll);border:2px solid var(--lav-l);padding:11px 13px;margin-bottom:10px}}
.kname{{font-size:13px;font-weight:800;color:var(--lav-dd);margin-bottom:7px;display:flex;gap:8px;align-items:center}}
.kp{{font-size:13px;line-height:1.9;color:var(--faint);letter-spacing:2px}}
.kp.on{{color:var(--pink-d)}}
.cbwrap{{display:flex;flex-wrap:wrap;gap:8px}}
.cb{{font-size:12px;padding:6px 18px 6px 12px;background:#fff;color:var(--faint);border:2px dashed var(--lav-l);position:relative}}
.cb.on{{background:var(--pink-l);color:var(--pink-d);border:2px solid var(--pink);font-weight:700}}
.bn{{font-size:13px;padding:6px 14px;background:var(--lav-dd);color:#fff;font-weight:700;letter-spacing:1px;
  box-shadow:3px 3px 0 var(--lav-l)}}
.riv{{display:flex;gap:10px;align-items:center;font-size:12px;padding:7px 8px;border-bottom:2px dashed var(--lav-l);color:var(--muted)}}
.riv:last-child{{border-bottom:0}}
.rn{{color:var(--text);font-weight:800;min-width:70px}}
.re{{margin-left:auto;color:var(--faint);font-size:11px}}
.achwall{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}}
.ac{{background:#fff;border:2px dashed var(--lav-l);padding:8px 10px;position:relative}}
.ac.on{{border:3px solid var(--pink);background:var(--pink-l);box-shadow:3px 3px 0 rgba(230,168,177,.35)}}
.an{{font-size:12px;font-weight:800;color:var(--pink-d);line-height:1.25}}
.ac:not(.on) .an{{color:var(--faint)}}
.ad{{font-size:10px;color:var(--muted);line-height:1.4;margin-top:3px}}
.ac:not(.on) .ad{{color:var(--faint)}}
.litwrap{{display:flex;flex-wrap:wrap;gap:6px}}
.lit{{font-size:12px;padding:4px 11px;background:var(--lav-ll);color:var(--lav-dd);border:1px solid var(--lav);position:relative}}
.lit:hover{{background:var(--pink-l);border-color:var(--pink);color:var(--pink-d)}}
.lit.dim{{opacity:.45}}
.lit::after{{display:none}}
@media (max-width:820px){{
  .achwall{{grid-template-columns:1fr 1fr;gap:6px}}
}}
</style>"""


def dump_all(state, outdir, **ctx):
    """一次生成五页。ctx 里塞游戏的各种表（jokers/hands/bosses/achievements/log/...）"""
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    live = ctx.pop("live", False)
    pages = [("主界面", page_home), ("牌桌", page_table),
             ("商店", page_shop), ("收藏", page_lore), ("往事", page_hall)]
    for name, fn in pages:
        html = shell(name, name, fn(state, ctx), state=state, live=live)
        (out / f"{name}.html").write_text(html, encoding="utf-8")
    return [str(out / f"{n}.html") for n, _ in pages]


def page_hall(state, ctx):
    """往事：名人堂——每一局的构筑名、结局、战绩、留信"""
    p = state.get("profile") or {}
    rows = p.get("hall_of_fame") or p.get("history") or []
    jk = ctx.get("jokers") or {}
    hands = ctx.get("hands") or {}
    decks = ctx.get("decks") or {}
    stakes = ctx.get("stakes") or {}

    wins = sum(1 for r in rows if r.get("outcome") == "通关")
    best = max((int(r.get("best_hand") or 0) for r in rows), default=0)

    cards = ""
    for r in reversed(rows[-60:]):
        oc = r.get("outcome", "")
        cls = ("hw" if oc == "通关" else "hl" if oc == "落败" else "hr")
        jnames = "、".join(jk.get(x, {}).get("name", x) for x in (r.get("jokers") or [])[:5])
        fav = hands.get(r.get("favorite_hand"))
        fav = fav[0] if fav else (r.get("favorite_hand") or "—")
        dk = decks.get(r.get("deck"))
        dk = dk[0] if dk else r.get("deck", "")
        stk = stakes.get(r.get("stake"))
        stk = stk[0] if stk else ""
        letter = r.get("letter") or ""
        cards += (
            f'<div class="hcard {cls}">'
            f'<div class="hhead"><span class="hno">{px("#" + str(r.get("attempt", "?")), h=9)}</span>'
            f'<span class="hbuild">{esc(r.get("build_name") or "未命名构筑")}</span>'
            f'<span class="houtcome">{esc(oc)}</span></div>'
            f'<div class="hmeta">第{r.get("ante","?")}幕 · {esc(dk)} · {esc(stk)}'
            f' · 主牌型 {esc(fav)} · seed {r.get("seed","?")}</div>'
            f'<div class="hnums"><span>总分 <b>{int(r.get("score") or 0):,}</b></span>'
            f'<span>最高单手 <b>{int(r.get("best_hand") or 0):,}</b></span></div>'
            + (f'<div class="hjk">{esc(jnames)}</div>' if jnames else "")
            + (f'<div class="hletter">💌 “{esc(letter)}”</div>' if letter else "")
            + "</div>")

    return f"""
<div class="grid3">
  {_stat("打过多少局", len(rows), "deep")}
  {_stat("通关", wins, "pink")}
  {_stat("历史最高单手", best, "", h=20)}
</div>
<div class="panel"><div class="ptitle">月下名人堂 · 每一局都记着 <span class="hint">最近 {min(60, len(rows))} 条，新的在上</span></div>
  <div class="hwrap">{cards or '<div class="empty">还没有任何一局被记下来</div>'}</div>
</div>
<style>
.hwrap{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.hcard{{background:#fff;border:3px solid var(--lav-l);border-left:8px solid var(--lav);padding:11px 13px}}
.hcard.hw{{border-color:var(--pink);border-left-color:var(--pink-d);background:var(--pink-l)}}
.hcard.hl{{border-left-color:var(--lav-dd)}}
.hcard.hr{{opacity:.7;border-style:dashed}}
.hhead{{display:flex;gap:8px;align-items:center;margin-bottom:5px}}
.hno{{color:var(--faint)}}
.hbuild{{font-size:15px;font-weight:800;color:var(--pink-d);flex:1;min-width:0;overflow-wrap:anywhere}}
.houtcome{{font-size:11px;color:var(--lav-dd);background:var(--lav-l);border:1px solid var(--lav);padding:0 7px;flex:none}}
.hcard.hw .houtcome{{color:#fff;background:var(--pink-d);border-color:var(--pink-d);font-weight:700}}
.hmeta{{font-size:11px;color:var(--muted);line-height:1.5}}
.hnums{{display:flex;gap:14px;font-size:12px;color:var(--muted);margin-top:6px}}
.hnums b{{color:var(--text);font-size:14px}}
.hjk{{font-size:11px;color:var(--lav-dd);margin-top:6px;line-height:1.45}}
.hletter{{font-size:13px;color:var(--pink-d);margin-top:8px;line-height:1.65;border-top:2px dashed var(--lav-l);padding-top:7px}}
@media (max-width:820px){{
  .hwrap{{grid-template-columns:1fr}}
  .hbuild{{font-size:14px}}
}}
</style>"""


def dump_one(state, outpath, **ctx):
    """五页合成一个 html：页内 tab 切换，一个文件就是全部。"""
    live = ctx.pop("live", False)
    pages = [("主界面", page_home), ("牌桌", page_table),
             ("商店", page_shop), ("收藏", page_lore), ("往事", page_hall)]
    tabs = "".join(
        f'<a href="#" class="tab{" on" if i == 1 else ""}" data-tab="{n}">{n}</a>'
        for i, (n, _) in enumerate(pages))
    bodies = "".join(
        f'<div class="tabpage" data-page="{n}"'
        f'{"" if n == "牌桌" else " style=display:none"}>{fn(state, ctx)}</div>'
        for n, fn in pages)
    refresh = '<meta http-equiv="refresh" content="5">' if live else ""
    html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>月幕万象</title><style>{CSS}
.tab{{cursor:pointer}}
</style></head><body>
<div class="nav">{_logo()}<div class="tabs">{tabs}</div>{_right(state)}</div>
<div class="wrap">{bodies}</div>
{SCRIPT}
<script>
(function(){{
  var KEY='moonlit_tab', SCR='moonlit_scroll', PK='moonlit_play';
  function go(name, keep){{
    document.querySelectorAll('.tab').forEach(function(x){{
      x.classList.toggle('on', x.dataset.tab===name);
    }});
    document.querySelectorAll('.tabpage').forEach(function(p){{
      p.style.display = (p.dataset.page===name)?'':'none';
    }});
    if(!keep) window.scrollTo(0,0);
  }}
  // 自动刷新后回到刚才那一页、刚才那个位置
  try{{
    var saved=localStorage.getItem(KEY);
    if(saved && document.querySelector('[data-page="'+saved+'"]')) go(saved, true);
    var y=parseInt(localStorage.getItem(SCR)||'0',10);
    if(y>0) window.scrollTo(0,y);
  }}catch(e){{}}
  document.querySelectorAll('.tab').forEach(function(t){{
    t.addEventListener('click',function(e){{
      e.preventDefault();
      try{{ localStorage.setItem(KEY,t.dataset.tab); localStorage.setItem(SCR,'0'); }}catch(err){{}}
      go(t.dataset.tab,false);
    }});
  }});
  var tick=null;
  window.addEventListener('scroll',function(){{
    clearTimeout(tick);
    tick=setTimeout(function(){{
      try{{ localStorage.setItem(SCR,String(window.scrollY||0)); }}catch(e){{}}
    }},120);
  }},{{passive:true}});
  // 内容没变就不重播动画（治整页刷新的抖动）
  var chip=document.querySelector('.chip[data-count]');
  var sig=(document.querySelector('.handname')||{{}}).textContent||'';
  sig += '|' + (chip?chip.dataset.count:'');
  document.querySelectorAll('.played-row .card, .handzone .card').forEach(function(c){{
    sig += '|' + (c.textContent||'').trim();
  }});
  var isNew=false;
  try{{ isNew=(localStorage.getItem(PK)!==sig); localStorage.setItem(PK,sig); }}catch(e){{ isNew=true; }}
  if(!isNew){{
    document.querySelectorAll('.card.fly, .card.fresh').forEach(function(c){{c.style.animation='none'}});
  }} else if(chip){{
    var end=parseInt(chip.dataset.count||'0',10), t0=null, dur=620;
    if(end>0){{
      chip.classList.add('pop');
      var step=function(ts){{
        if(!t0) t0=ts;
        var k=Math.min(1,(ts-t0)/dur), e=1-Math.pow(1-k,3);
        chip.textContent=Math.round(end*e).toLocaleString();
        if(k<1) requestAnimationFrame(step);
      }};
      requestAnimationFrame(step);
    }}
  }}
}})();
</script>
</body></html>"""
    Path(outpath).write_text(html, encoding="utf-8")
    return str(outpath)
