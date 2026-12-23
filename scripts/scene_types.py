# -*- coding: utf-8 -*-
"""通用信息图版式库：从 scene.json 读取每幕数据，输出 1920x1080 HTML。

主题无关，含 19 种经典版式 + 3 种通用扩展版式。
通过 make_html(scene, idx, total, brand=...) 生成单幕 HTML。
"""
import html as _html

def esc(s):
    return _html.escape(str(s), quote=False)

CSS = r"""

* { margin:0; padding:0; box-sizing:border-box; }
html,body { width:1920px; height:1080px; overflow:hidden; }
body {
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",-apple-system,sans-serif;
  background:
    radial-gradient(1200px 700px at 80% -10%, rgba(34,211,238,.10), transparent 60%),
    radial-gradient(1000px 700px at 0% 110%, rgba(167,139,250,.10), transparent 60%),
    linear-gradient(160deg,#070b14 0%,#0c1322 55%,#080d18 100%);
  color:#e8edf7; position:relative; padding:88px 120px 100px;
}
body::before {
  content:""; position:absolute; inset:0;
  background-image: linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),
                    linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);
  background-size:64px 64px; mask-image:linear-gradient(180deg,#000,transparent 90%);
}
.hd { position:absolute; top:44px; left:120px; right:120px; display:flex; justify-content:space-between; align-items:center; z-index:3; }
.brand { font-size:22px; letter-spacing:3px; font-weight:700; color:#cbd5e1; }
.brand b { color:#22d3ee; }
.pg { font-size:20px; color:#64748b; letter-spacing:2px; }
.tag { display:inline-block; font-size:24px; letter-spacing:2px; color:#22d3ee; font-weight:600; margin-bottom:26px;
       padding:8px 20px; border:1px solid rgba(34,211,238,.35); border-radius:40px; background:rgba(34,211,238,.06); }
h1 { font-size:96px; line-height:1.12; font-weight:800; letter-spacing:-2px; white-space:pre-line;
     background:linear-gradient(180deg,#ffffff,#b9c6dc); -webkit-background-clip:text; color:transparent; }
h1 .accent { color:#22d3ee; -webkit-text-fill-color:#22d3ee; }
.foot { margin-top:28px; font-size:26px; color:#94a3b8; line-height:1.5; }
.note { font-size:21px; color:#64748b; }
.progress { position:absolute; left:0; bottom:0; height:6px; background:linear-gradient(90deg,#22d3ee,#a78bfa); }
.c-cyan{color:#22d3ee!important} .c-violet{color:#a78bfa!important} .c-red{color:#fb7185!important}
.c-green{color:#34d399!important} .c-amber{color:#fbbf24!important}

/* cover */
.cover-wrap{height:700px; display:flex; flex-direction:column; justify-content:center; padding-left:0;}
.cover-wrap h1{font-size:132px; letter-spacing:-4px;}
.kicker{font-size:34px; color:#94a3b8; letter-spacing:8px; margin-bottom:36px;}
.sub{font-size:38px; color:#cbd5e1; margin-top:40px; font-weight:400;}
.glow{position:absolute; width:900px; height:900px; right:-200px; top:-100px; border-radius:50%;
      background:radial-gradient(circle,rgba(34,211,238,.12),transparent 65%);}

/* tweet */
.tweet{background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.12); border-radius:24px; padding:40px 48px; max-width:1400px;}
.tweet .who{display:flex; align-items:center; gap:18px; margin-bottom:26px;}
.avatar{width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#22d3ee,#a78bfa);}
.tweet .who b{font-size:32px;} .tweet .who span{font-size:24px;color:#64748b;}
.tweet .q{font-size:44px; line-height:1.5; white-space:pre-line; font-weight:600;}
.tweet .note{margin-top:28px; font-size:26px; color:#94a3b8; line-height:1.6;}

/* two col */
.cols{display:flex; gap:40px; margin-top:8px;}
.col{flex:1; background:rgba(255,255,255,.035); border:1px solid rgba(255,255,255,.09); border-radius:22px; padding:38px 40px;}
.col h3{font-size:40px; margin-bottom:28px;}
.col ul{list-style:none;} .col li{font-size:32px; line-height:1.9; color:#cbd5e1;}
.col li::before{content:"▸"; color:#22d3ee; margin-right:16px;}

/* boundary */
.bcard{border-radius:22px; padding:34px 40px; margin-bottom:26px;}
.bcard h3{font-size:38px;margin-bottom:14px;} .bcard p{font-size:30px;line-height:1.6;color:#cbd5e1;}
.yes{background:rgba(52,211,153,.08);border:1px solid rgba(52,211,153,.35);} .yes h3{color:#34d399;}
.no{background:rgba(251,113,133,.08);border:1px solid rgba(251,113,133,.35);} .no h3{color:#fb7185;}
.punch{font-size:34px;color:#fbbf24;font-weight:700;margin-top:18px;}

/* stats */
.stats{display:flex;gap:36px;margin-top:10px;}
.stat{flex:1;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);border-radius:22px;padding:44px 38px;text-align:center;}
.stat .big{font-size:120px;font-weight:800;letter-spacing:-4px;}
.stat:nth-child(1) .big{color:#22d3ee}.stat:nth-child(2) .big{color:#a78bfa}.stat:nth-child(3) .big{color:#fbbf24}
.stat .lbl{font-size:30px;color:#e2e8f0;margin:10px 0 18px;font-weight:600;}
.stat .dsc{font-size:23px;color:#94a3b8;line-height:1.6;}

/* timeline */
.tl{margin-top:6px;position:relative;padding-left:8px;}
.tl::before{content:"";position:absolute;left:150px;top:20px;bottom:20px;width:2px;background:linear-gradient(#22d3ee,#a78bfa);}
.tlrow{display:flex;align-items:center;margin-bottom:24px;position:relative;}
.tlrow .date{width:132px;font-size:30px;font-weight:800;color:#22d3ee;}
.tlrow .dot{width:18px;height:18px;border-radius:50%;background:#22d3ee;margin:0 40px 0 10px;box-shadow:0 0 0 6px rgba(34,211,238,.15);flex:none;}
.tlrow .txt b{font-size:32px;} .tlrow .txt span{font-size:23px;color:#94a3b8;margin-left:14px;}

/* shift */
.shift{display:flex;align-items:stretch;gap:30px;margin-top:14px;}
.shift .box{flex:1;border-radius:24px;padding:44px 40px;}
.shift .l{background:rgba(148,163,184,.08);border:1px solid rgba(148,163,184,.25);}
.shift .r{background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.4);}
.shift .box .cap{font-size:24px;color:#94a3b8;letter-spacing:2px;}
.shift .box h3{font-size:46px;margin:10px 0 18px;}
.shift .r h3{color:#22d3ee;}
.shift .box .desc{font-size:30px;line-height:1.8;color:#cbd5e1;white-space:pre-line;}
.arrow{align-self:center;font-size:70px;color:#fbbf24;}

/* software3 */
.stack{margin-top:8px;display:flex;flex-direction:column;gap:20px;}
.layer{border-radius:20px;padding:28px 40px;display:flex;align-items:center;gap:40px;}
.layer .n{font-size:34px;font-weight:800;width:280px;}
.layer .t{font-size:38px;font-weight:700;width:320px;}
.layer .d{font-size:28px;color:#cbd5e1;}
.l-cyan{background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.3);} .l-cyan .n{color:#22d3ee;}
.l-violet{background:rgba(167,139,250,.08);border:1px solid rgba(167,139,250,.3);} .l-violet .n{color:#a78bfa;}
.l-amber{background:rgba(251,191,36,.1);border:1px solid rgba(251,191,36,.45);} .l-amber .n{color:#fbbf24;}

/* chapter */
.chapter{height:700px;display:flex;flex-direction:column;justify-content:center;padding-left:0;}
.chapter h1{font-size:150px;}
.chapter .sub{font-size:48px;color:#fb7185;margin-top:30px;}

/* compare */
.compare{display:flex;gap:44px;margin-top:10px;}
.cmp{flex:1;border-radius:24px;padding:48px 40px;text-align:center;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.035);}
.cmp .big{font-size:150px;font-weight:800;letter-spacing:-4px;line-height:1;}
.cmp .lbl{font-size:32px;color:#e2e8f0;margin:16px 0 8px;font-weight:600;}
.cmp .dsc{font-size:25px;color:#94a3b8;}
.extra{margin-top:30px;font-size:28px;color:#fbbf24;line-height:1.55;}

/* bars */
.bars{margin-top:14px;display:flex;flex-direction:column;gap:26px;}
.barow{display:flex;align-items:center;gap:30px;}
.barow .name{width:260px;font-size:30px;color:#cbd5e1;}
.barow .track{flex:1;height:36px;background:rgba(255,255,255,.06);border-radius:20px;overflow:hidden;}
.barow .fill{height:100%;border-radius:20px;}
.barow .val{width:150px;text-align:right;font-size:36px;font-weight:800;}
.src{margin-top:26px;font-size:22px;color:#64748b;}

/* split */
.split{display:flex;gap:44px;margin-top:16px;}
.sp{flex:1;border-radius:24px;padding:50px 40px;text-align:center;}
.sp .lbl{font-size:30px;color:#94a3b8;margin-bottom:12px;}
.sp .big{font-size:140px;font-weight:800;letter-spacing:-4px;}
.sp .tagx{font-size:36px;font-weight:700;}

/* warning */
.warns{display:flex;gap:34px;margin-top:12px;}
.warn{flex:1;border-radius:22px;padding:40px 34px;background:rgba(251,113,133,.06);border:1px solid rgba(251,113,133,.3);}
.warn .big{font-size:92px;font-weight:800;color:#fb7185;letter-spacing:-2px;}
.warn .t{font-size:29px;color:#e2e8f0;margin:14px 0;line-height:1.5;white-space:pre-line;font-weight:600;}
.warn .d{font-size:23px;color:#94a3b8;line-height:1.5;white-space:pre-line;}

/* solution */
.steps{display:flex;flex-wrap:wrap;gap:16px;margin:18px 0;}
.step{font-size:27px;padding:14px 24px;border-radius:40px;background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.35);color:#a5f3fc;}
.code{margin:10px 0 24px;font-size:34px;color:#fbbf24;font-weight:700;}
.caveat{font-size:25px;color:#94a3b8;line-height:1.6;border-left:4px solid #fbbf24;padding-left:20px;}

/* context */
.ctx{margin-top:6px;display:flex;flex-direction:column;gap:20px;}
.ctxrow{display:flex;gap:28px;align-items:flex-start;}
.ctxrow .ic{width:44px;height:44px;border-radius:12px;background:rgba(34,211,238,.15);color:#22d3ee;font-size:26px;font-weight:800;display:flex;align-items:center;justify-content:center;flex:none;}
.ctxrow .tx h4{font-size:32px;margin-bottom:4px;} .ctxrow .tx p{font-size:25px;color:#94a3b8;line-height:1.5;}

/* workflow */
.wf{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:10px;}
.wfcard{border-radius:20px;padding:30px 32px;background:rgba(167,139,250,.07);border:1px solid rgba(167,139,250,.3);}
.wfcard .no{font-size:26px;color:#a78bfa;font-weight:800;}
.wfcard h4{font-size:34px;margin:6px 0;} .wfcard p{font-size:25px;color:#cbd5e1;}

/* role */
.rolebox{display:flex;gap:40px;margin:26px 0;}
.rb{flex:1;border-radius:24px;padding:54px 40px;text-align:center;}
.rb .cap{font-size:28px;color:#94a3b8;} .rb .big{font-size:56px;font-weight:800;margin-top:14px;}
.rb.ai{background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.35);} .rb.ai .big{color:#22d3ee;}
.rb.hu{background:rgba(251,191,36,.08);border:1px solid rgba(251,191,36,.4);} .rb.hu .big{color:#fbbf24;}

/* tools */
.groups{display:flex;gap:40px;margin-top:10px;}
.grp{flex:1;border-radius:22px;padding:36px 40px;}
.grp h3{font-size:36px;margin-bottom:22px;}
.grp p{font-size:26px;line-height:1.85;color:#cbd5e1;}
.grp.cy{background:rgba(34,211,238,.06);border:1px solid rgba(34,211,238,.3);} .grp.cy h3{color:#22d3ee;}
.grp.vi{background:rgba(167,139,250,.06);border:1px solid rgba(167,139,250,.3);} .grp.vi h3{color:#a78bfa;}

/* ending */
.ending{height:700px;display:flex;flex-direction:column;justify-content:center;padding-left:0;}
.ending h1{font-size:104px;}
.ending .lines{font-size:38px;color:#cbd5e1;line-height:1.7;margin-top:34px;white-space:pre-line;}
.ending .quote{font-size:56px;color:#22d3ee;font-weight:800;letter-spacing:4px;margin-top:32px;}
.ending .sign{font-size:28px;color:#94a3b8;margin-top:30px;}

/* 通用扩展版式 */
.quote-big{font-size:76px;line-height:1.45;font-weight:800;letter-spacing:-1px;white-space:pre-line;
  background:linear-gradient(180deg,#ffffff,#b9c6dc);-webkit-background-clip:text;color:transparent;max-width:1500px;}
.quote-who{font-size:32px;color:#22d3ee;margin-top:48px;letter-spacing:2px;}
.flow{display:flex;gap:24px;margin-top:20px;align-items:stretch;}
.flow .wfcard{flex:1;} .flow .wfcard .no{font-size:44px;}
"""

def body_html(s):
    k = s["kind"]
    c = lambda key, default="": esc(str(s.get(key, default)))
    if k == "cover":
        return f'<div class="cover-wrap"><div class="glow"></div><div class="kicker">{c("kicker")}</div><h1>{c("title")}</h1><div class="sub">{c("sub")}</div></div>'
    if k == "tweet":
        return f'''<div class="tweet"><div class="who"><div class="avatar"></div><div><b>{c("handle")}</b><br><span>{c("meta")}</span></div></div><div class="q">{c("quote")}</div><div class="note">{c("note")}</div></div><div class="foot note">▸ {c("foot")}</div>'''
    if k == "define":
        li1 = "".join(f"<li>{esc(x)}</li>" for x in s["left"])
        li2 = "".join(f"<li>{esc(x)}</li>" for x in s["right"])
        return f'''<div class="cols"><div class="col"><h3 class="c-violet">{c("left_t")}</h3><ul>{li1}</ul></div><div class="col" style="border-color:rgba(34,211,238,.4)"><h3 class="c-cyan">{c("right_t")}</h3><ul>{li2}</ul></div></div><div class="foot" style="color:#fbbf24;font-weight:700">{c("bottom")}</div>'''
    if k == "boundary":
        return f'''<div class="src note" style="margin-bottom:20px">{c("src")}</div><div class="bcard yes"><h3>{c("yes_t")}</h3><p>{c("yes")}</p></div><div class="bcard no"><h3>{c("no_t")}</h3><p>{c("no")}</p></div><div class="punch">{c("punch")}</div>'''
    if k == "stats":
        cards = "".join(f'<div class="stat"><div class="big">{esc(b)}</div><div class="lbl">{esc(l)}</div><div class="dsc">{esc(d)}</div></div>' for b,l,d in s["cards"])
        return f'<div class="stats">{cards}</div>'
    if k == "timeline":
        rows = "".join(f'<div class="tlrow"><div class="date">{esc(d)}</div><div class="dot"></div><div class="txt"><b>{esc(t)}</b><span>{esc(x)}</span></div></div>' for d,t,x in s["items"])
        return f'<div class="tl">{rows}</div>'
    if k == "shift":
        return f'''<div class="shift"><div class="box l"><div class="cap">{c("left_cap", "FROM")}</div><h3>{c("left_t")}</h3><div class="cap" style="color:#94a3b8">{c("left_sub")}</div><div class="desc">{c("left_desc")}</div></div><div class="arrow">→</div><div class="box r"><div class="cap">{c("right_cap", "TO")}</div><h3>{c("right_t")}</h3><div class="cap">{c("right_sub")}</div><div class="desc">{c("right_desc")}</div></div></div>'''
    if k == "software3":
        lay = "".join(f'<div class="layer {cl}"><div class="n">{esc(n)}</div><div class="t">{esc(t)}</div><div class="d">{esc(d)}</div></div>' for n,t,d,cl in s["layers"])
        return f'<div class="stack">{lay}</div><div class="foot" style="color:#fbbf24">{c("foot")}</div>'
    if k == "chapter":
        return f'<div class="chapter"><h1>{c("title")}</h1><div class="sub">{c("sub")}</div></div>'
    if k == "compare":
        items = "".join(f'<div class="cmp"><div class="big {cl}">{esc(b)}</div><div class="lbl">{esc(l)}</div><div class="dsc">{esc(d)}</div></div>' for b,l,d,cl in s["items"])
        return f'''<div class="compare">{items}</div><div class="src">{c("src")}</div><div class="extra">{c("extra")}</div><div class="note" style="font-size:19px;margin-top:14px">▸ {c("note")}</div>'''
    if k == "bars":
        palette = {"c-cyan":("#22d3ee","#67e8f9"),"c-amber":("#fbbf24","#fde68a"),"c-red":("#fb7185","#fda4af")}
        rows=""
        for n,v,w,cl in s["bars"]:
            c1,c2 = palette.get(cl,("#22d3ee","#67e8f9"))
            rows += f'<div class="barow"><div class="name">{esc(n)}</div><div class="track"><div class="fill" style="width:{w}%;background:linear-gradient(90deg,{c1},{c2})"></div></div><div class="val {cl}">{esc(v)}</div></div>'
        return f'<div class="bars">{rows}</div><div class="src">{c("src")}</div><div class="foot" style="font-size:24px">{c("foot")}</div>'
    if k == "split":
        a,b=s["actual"],s["felt"]
        return f'''<div class="split"><div class="sp" style="background:rgba(251,113,133,.07);border:1px solid rgba(251,113,133,.35)"><div class="lbl">{esc(a[0])}</div><div class="big {a[3]}">{esc(a[1])}</div><div class="tagx {a[3]}">{esc(a[2])}</div></div><div class="sp" style="background:rgba(52,211,153,.07);border:1px solid rgba(52,211,153,.35)"><div class="lbl">{esc(b[0])}</div><div class="big {b[3]}">{esc(b[1])}</div><div class="tagx {b[3]}">{esc(b[2])}</div></div></div><div class="src">{c("src")}</div><div class="foot" style="font-size:24px;color:#fbbf24">{c("foot")}</div>'''
    if k == "warning":
        cards="".join(f'<div class="warn"><div class="big">{esc(b)}</div><div class="t">{esc(t)}</div><div class="d">{esc(d)}</div></div>' for b,t,d in s["cards"])
        return f'<div class="warns">{cards}</div>'
    if k == "solution":
        steps="".join(f'<div class="step">{esc(x)}</div>' for x in s["steps"])
        return f'''<div class="kicker" style="font-size:26px;color:#a78bfa;letter-spacing:3px;margin-bottom:16px">{c("kicker")}</div><div class="steps">{steps}</div><div class="code">{c("code")}</div><div class="caveat">{c("caveat")}</div>'''
    if k == "context":
        rows="".join(f'<div class="ctxrow"><div class="ic">{i+1}</div><div class="tx"><h4>{esc(h)}</h4><p>{esc(p)}</p></div></div>' for i,(h,p) in enumerate(s["items"]))
        return f'<div class="ctx">{rows}</div><div class="src">{c("src")}</div>'
    if k == "workflow":
        cards="".join(f'<div class="wfcard"><div class="no">{esc(n)}</div><h4>{esc(t)}</h4><p>{esc(d)}</p></div>' for n,t,d in s["cards"])
        return f'<div class="wf">{cards}</div><div class="foot" style="font-size:24px;color:#fbbf24">{c("foot")}</div>'
    if k == "role":
        return f'''<div class="rolebox"><div class="rb ai"><div class="cap">{c("left_t")}</div><div class="big">{c("left")}</div></div><div class="rb hu"><div class="cap">{c("right_t")}</div><div class="big">{c("right")}</div></div></div><div class="foot" style="font-size:32px;color:#22d3ee;font-weight:700;text-align:center">{c("foot")}</div>'''
    if k == "tools":
        groups=""
        for title,lines,cl in s["groups"]:
            ps="".join(f"<p>{esc(x)}</p>" for x in lines)
            groups+=f'<div class="grp {cl}"><h3>{esc(title)}</h3>{ps}</div>'
        return f'<div class="groups">{groups}</div><div class="foot" style="font-size:23px;color:#fbbf24">{c("foot")}</div>'
    if k == "ending":
        lines="\n".join(s["lines"])
        return f'''<div class="ending"><h1>{c("title")}</h1><div class="lines">{esc(lines)}</div><div class="quote">{c("quote")}</div><div class="sign">{c("sign")}</div></div>'''
    # ---------- 通用扩展版式（非综述主题同样适用） ----------
    if k == "bullets":
        rows="".join(f'<div class="ctxrow"><div class="ic">{i+1}</div><div class="tx"><h4>{esc(h)}</h4><p>{esc(p)}</p></div></div>' for i,(h,p) in enumerate(s["items"]))
        return f'<div class="ctx">{rows}</div>' + (f'<div class="foot">{c("foot")}</div>' if s.get("foot") else "")
    if k == "quote":
        return f'''<div class="chapter" style="align-items:flex-start"><div class="quote-big">{c("quote")}</div><div class="quote-who">{c("who")}</div></div>'''
    if k == "flow":
        cards="".join(f'<div class="wfcard"><div class="no">{esc(n)}</div><h4>{esc(t)}</h4><p>{esc(d)}</p></div>' for n,t,d in s["cards"])
        return f'<div class="flow">{cards}</div>' + (f'<div class="foot" style="font-size:24px;color:#fbbf24">{c("foot")}</div>' if s.get("foot") else "")
    return ""

DEFAULT_BRAND = "EXPLAINER"

def make_html(s, idx, total, brand=DEFAULT_BRAND):
    """生成一幕完整 HTML。brand 为顶栏品牌文字，可用 <b> 标出高亮部分。"""
    tag = esc(s.get("tag", ""))
    content = body_html(s)
    prog = int((idx + 1) / total * 100)
    brand_html = brand if "<b>" in brand else f"<b>{esc(brand)}</b>"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="hd"><div class="brand">{brand_html}　·　科技科普</div><div class="pg">{idx+1:02d} / {total:02d}</div></div>
<div class="tag" style="position:relative;z-index:2">{tag}</div>
<div style="position:relative;z-index:2">{content}</div>
<div class="progress" style="width:{prog}%"></div></body></html>"""
