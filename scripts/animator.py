# -*- coding: utf-8 -*-
"""通用内容动画引擎：为每一幕生成「入场段 + 无缝循环段」的逐帧动画。

- 入场：错峰淡入、数字滚动计数、条形图生长、时间线逐行点亮
- 循环：关键数字/金句依次高亮放大 + 辉光、背景光斑漂移、扫描线、时间线光点脉冲

焦点推导：优先读取 scene["focus"]（CSS 选择器列表）；未指定则自动从
AUTO_FOCUS 选择器收集关键元素（最多 max_focus 个）。
"""
import scene_types as st

# 自动高亮候选（按优先级排列，JS 端会按 DOM 顺序去重）
AUTO_FOCUS = (
    ".stat .big, .cmp .big, .barow .val, .sp .big, .warn .big, "
    ".quote-big, .punch, .code, .tweet .q, .ending .quote, "
    ".cover-wrap h1, .chapter h1, .ending h1, .hl-focus"
)

NUM_SELECTOR = ".stat .big,.cmp .big,.barow .val,.sp .big,.warn .big"

EXTRA_CSS = r"""
<style>
.hl-glow { will-change: transform, filter; }
#__orb1,#__orb2 { position:absolute; border-radius:50%; pointer-events:none; z-index:0; }
#__orb1 { width:640px;height:640px; right:-120px; top:-120px;
  background:radial-gradient(circle,rgba(34,211,238,.16),transparent 65%); }
#__orb2 { width:620px;height:620px; left:-140px; bottom:-160px;
  background:radial-gradient(circle,rgba(167,139,250,.14),transparent 65%); }
#__scan { position:absolute; left:0; right:0; height:3px; z-index:1; pointer-events:none;
  background:linear-gradient(90deg,transparent,rgba(34,211,238,.55),transparent);
  box-shadow:0 0 26px rgba(34,211,238,.35); }
</style>
"""

JS = r"""
<script>
const INTRO = %INTRO%, LOOP = %LOOP%;
const SEL = %SEL%;
const FOCUS = %FOCUS%;
const MAXFOCUS = %MAXFOCUS%;
const GLOW = %GLOW%;
const els = [...document.querySelectorAll(SEL)];
els.forEach((e,i)=>{ e.dataset.i = i; e.dataset.d = Math.min(i*0.055, 1.15); });

// 数字滚动：记录目标数字元素
const numEls = [...document.querySelectorAll(%NUMSEL%)];
numEls.forEach(e=>{
  const m = e.textContent.match(/^(.*?)(\d+(?:\.\d+)?)(.*)$/);
  if(m){ e.dataset.pre=m[1]; e.dataset.num=m[2]; e.dataset.suf=m[3];
         e.dataset.dec = (m[2].split('.')[1]||'').length; }
});
const bars = [...document.querySelectorAll('.barow .fill')];
bars.forEach((e,i)=> e.dataset.bd = 0.35 + i*0.14);
const tlrows = [...document.querySelectorAll('.tlrow')];
const tldots = [...document.querySelectorAll('.tlrow .dot')];
let focuses = FOCUS.length ? FOCUS : (%AUTOSEL%);
focuses = [...new Set(focuses)].slice(0, MAXFOCUS);
focuses.forEach(e=> e.classList.add('hl-glow'));

// 背景光斑 + 扫描线
const bg = document.body;
const o1=document.createElement('div'); o1.id='__orb1';
const o2=document.createElement('div'); o2.id='__orb2';
const sc=document.createElement('div'); sc.id='__scan';
bg.appendChild(o1); bg.appendChild(o2); bg.appendChild(sc);

function ease(x){ return 1-Math.pow(1-Math.max(0,Math.min(1,x)),3); }
function fmt(v,dec){ return dec? v.toFixed(dec) : String(Math.round(v)); }

window.__setTime = function(ms){
  const t = ms/1000;
  const intro = t < INTRO;
  // 入场元素
  for(const e of els){
    const d = parseFloat(e.dataset.d);
    let p = intro ? ease((t-d)/0.5) : 1;
    e.style.opacity = p;
    e.style.transform = intro ? `translateY(${(1-p)*24}px) scale(${0.98+0.02*p})` : 'none';
    if(!intro && e.style.transform!=='none') e.style.transform='none';
  }
  // 条形生长
  for(const e of bars){
    const p = intro ? ease((t-parseFloat(e.dataset.bd))/0.8) : 1;
    e.style.transform = `scaleX(${p})`;
    e.style.transformOrigin = 'left center';
  }
  // 时间线逐行点亮
  for(let i=0;i<tlrows.length;i++){
    const p = intro ? ease((t-(0.3+i*0.16))/0.45) : 1;
    tlrows[i].style.opacity = p;
    tlrows[i].style.transform = intro ? `translateX(${(1-p)*22}px)` : 'none';
  }
  // 数字滚动
  for(const e of numEls){
    if(e.dataset.num===undefined) continue;
    const target = parseFloat(e.dataset.num), dec = parseInt(e.dataset.dec);
    const p = intro ? ease((t-0.35)/1.15) : 1;
    e.textContent = e.dataset.pre + fmt(target*p, dec) + e.dataset.suf;
  }
  // 背景光斑漂移 + 扫描线（循环段无缝）
  const ph = intro ? t : (t-INTRO)%LOOP;
  const ang = ph/LOOP*Math.PI*2;
  o1.style.transform = `translate(${Math.sin(ang)*46}px, ${Math.cos(ang)*34}px)`;
  o2.style.transform = `translate(${Math.cos(ang)*-40}px, ${Math.sin(ang)*30}px)`;
  sc.style.top = (ph/LOOP*1080) + 'px';
  sc.style.opacity = intro ? 0.5 : 0.55;
  // 时间线光点脉冲
  tldots.forEach((d,i)=>{
    const w = 0.5 + 0.5*Math.sin(ang - i*0.7);
    d.style.boxShadow = `0 0 ${8+16*w}px ${3+5*w}px rgba(34,211,238,${0.2+0.45*w})`;
  });
  // 循环段焦点依次高亮放大 + 辉光
  if(!intro && focuses.length){
    const m = focuses.length;
    const slot = LOOP/m;
    for(let j=0;j<m;j++){
      const center = (j+0.5)*slot;
      let dist = Math.abs(ph-center);
      dist = Math.min(dist, LOOP-dist);
      const w = Math.exp(-Math.pow(dist/(slot*0.42),2));
      const e = focuses[j];
      const sc2 = 1 + GLOW*w;
      e.style.transform = `scale(${sc2.toFixed(4)})`;
      const col = e.className && e.className.includes('red') ? '251,113,133'
                : (e.className && e.className.includes('amber') ? '251,191,36' : '34,211,238');
      e.style.filter = w>0.02 ? `drop-shadow(0 0 ${(16*w).toFixed(1)}px rgba(${col},${(0.85*w).toFixed(2)}))` : 'none';
    }
  } else {
    focuses.forEach(e=>{ e.style.transform='none'; e.style.filter='none'; });
  }
};
</script>
"""

SELECTOR = ('.tag, .kicker, h1, .sub, .lines, .quote, .quote-big, .quote-who, .sign, .tweet, '
            '.cols .col, .bcard, .punch, .stats .stat, .tlrow, .shift .box, .arrow, .layer, '
            '.chapter .sub, .compare .cmp, .src, .extra, .barow, .split .sp, .warn, '
            '.steps .step, .code, .caveat, .ctxrow, .wfcard, .rolebox .rb, .groups .grp, '
            '.flow .wfcard, .foot, .note')


def animated_html(s, idx, total, cfg=None, brand=None):
    """生成带时间轴控制函数 window.__setTime(ms) 的单幕 HTML。"""
    cfg = cfg or {}
    intro = cfg.get("intro_sec", 2.4)
    loop = cfg.get("loop_sec", 3.6)
    glow = cfg.get("glow_scale", 0.085)
    max_focus = cfg.get("max_focus", 4)
    # 作者显式指定的高亮焦点（CSS 选择器列表）；未指定时由 AUTO_FOCUS 自动推导
    focus_sels = s.get("focus", [])
    focus_expr = (f"[...document.querySelectorAll({repr(focus_sels)})]"
                  if focus_sels else "[]")
    js = (JS.replace("%INTRO%", str(intro))
            .replace("%LOOP%", str(loop))
            .replace("%GLOW%", str(glow))
            .replace("%MAXFOCUS%", str(max_focus))
            .replace("%SEL%", repr(SELECTOR))
            .replace("%NUMSEL%", repr(NUM_SELECTOR))
            .replace("%AUTOSEL%", f"[...document.querySelectorAll({repr(AUTO_FOCUS)})]")
            .replace("%FOCUS%", focus_expr))
    html = st.make_html(s, idx, total, brand=brand or st.DEFAULT_BRAND)
    return html.replace("</head>", EXTRA_CSS + "</head>").replace("</body>", js + "</body>")
