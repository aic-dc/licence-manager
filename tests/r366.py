import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R366'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; S.partyMx={'https://anthropic.example/l':{matrix:mxNorm([{profile:'G',core:true}]),hand:true},'https://capgemini.example/l':{matrix:mxNorm([{profile:'R',core:true},{profile:'O',core:true,downstream:true}]),hand:true}}; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": True, "its_licence_page": "https://anthropic.example/l"}; A2 = {"name": "Anthropic", "has_own_licence": False, "its_licence_page": "https://anthropic.example/l"}
C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; C2 = {"name": "Capgemini", "related_party": True, "has_own_licence": True, "its_licence_page": "https://capgemini.example/l"}; O = {"name": "OpenAI", "has_own_licence": False}
def caps(moon_part=None):
  m = {"name": "Moon Box", "supplied": True, "supplier": dict(A)}
  if moon_part is not None: m["part"] = moon_part
  return [m, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A2)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
          {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C2)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
CARD = "(n=>[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>(x.querySelector('.cmtx>.nm')||x.querySelector('.nm')||{}).textContent===n))"
PIECE = r"""(n=>{const c=%s(n), r=c.getBoundingClientRect(), tx=c.querySelector('.cmtx'), sp=c.querySelector('.cmspine'), T=tx.getBoundingClientRect(), cs=getComputedStyle(tx), b=getComputedStyle(c,'::before');
  return {align: [cs.alignItems, cs.textAlign], textLeft: Math.round(T.left-r.left)<=2, mx: !!sp, line: sp ? getComputedStyle(sp).borderLeftWidth+' '+getComputedStyle(sp).borderLeftColor : null, mxRightOfText: sp ? sp.getBoundingClientRect().left>=T.right-1 : null, mxByEdge: sp ? r.right-sp.getBoundingClientRect().right<=4 : null, edge: b.width+' '+b.backgroundColor, w: r.width};})""" % CARD
CONNECT = r"""(()=>{const svg=document.querySelector('#view svg.cmlinks:not(.cmtop)'), o=svg.getBoundingClientRect(), bad=[]; svg.querySelectorAll('path.hd, path.dm').forEach(e=>{const t=e.dataset.to; if(t==='from'||t==='out') return; const c=document.querySelector('#view .cmcap[data-cap="'+t+'"]'); if(!c) return; const n=(e.getAttribute('d').match(/-?\d+(\.\d+)?/g)||[]).map(Number), tip=e.classList.contains('dm')?n[0]+5:n[2]; const narrow=getComputedStyle(document.querySelector('#view .cmd')).display!=='grid'; if(narrow){ if(e.classList.contains('hd')&&Math.abs(n[3]-(c.getBoundingClientRect().top-o.top))>1) bad.push(t); return; } if(Math.abs(tip-(c.getBoundingClientRect().left-o.left))>1) bad.push(t);}); return bad;})()"""
DL = "The Deliverable of this Deployment"
VIS = r"""(()=>{const c=%s('Moon Box'), dh=c.querySelector('.cmdhalf'), all=[...document.querySelectorAll('#view .cmd *')].filter(e=>e.children.length===0 && !e.closest('.cmvh') && e.offsetParent!==null && e.textContent.trim()==='%s'); return {half: dh ? dh.innerText.trim() : null, under: [...c.querySelectorAll('.cmtx>.pt')].map(x=>x.textContent), copies: all.length}})()""" % (CARD, "The Deliverable of this Deployment")
GEO = r"""(()=>{const c=%s('Moon Box'), B=c.getBoundingClientRect(), hf=c.querySelector('.cmhalf'), dh=c.querySelector('.cmdhalf'), sty=e=>getComputedStyle(e);
  if (!dh) { const s=sty(c), sp=getComputedStyle(c,'::before'); return {one: true, bg: s.backgroundColor, border: [s.borderTopWidth, s.borderTopColor, s.borderRightWidth, s.borderBottomWidth, s.borderLeftWidth, s.boxShadow], spine: sp.content}; }
  const D=dh.getBoundingClientRect(), H=hf.getBoundingClientRect(), d=sty(dh), h=sty(hf), sp=getComputedStyle(dh,'::after');
  return {one: false, bg: d.backgroundColor, yellow: [d.borderTopWidth, d.borderTopColor, d.borderRightWidth, d.borderBottomWidth, d.borderLeftWidth, d.boxShadow], edges: [D.top-B.top, B.right-D.right, B.bottom-D.bottom], spine: sp.content, half: [h.borderTopColor, h.borderLeftColor, h.borderBottomColor, h.borderTopWidth], stacked: D.top >= H.bottom-1, box: [sty(c).borderTopWidth, sty(c).backgroundColor]};})()""" % CARD
Y = "rgb(212, 167, 44)"; G = "rgb(203, 211, 220)"; SH = Y + " 0px 0px 0px 0.4px inset"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, cs):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://*.example/**", lambda r: r.fulfill(status=404, body="no"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, cs); await pg.wait_for_timeout(700); return pg
    for w in (1440, 420):
      pg = await page(w, caps()); t = await pg.evaluate(GEO)
      wide = w == 1440
      chk("%d, a supplied Deliverable - the yellow half white, a 1.4 px yellow outline (1 px border and a 0.4 px inset) on every side but where the halves meet, flush with the box's outer edges, its gold band on top, no side spine (485); the supplied half framed in grey; no box border of its own" % w, t,
          not t["one"] and t["bg"] == "rgb(255, 255, 255)" and (t["yellow"][:5] == ["5px", "rgb(201, 162, 39)", "1px", "1px", "0px"] if wide else t["yellow"][:5] == ["5px", "rgb(201, 162, 39)", "1px", "1px", "1px"]) and all(abs(x) <= 1 for x in (t["edges"] if wide else t["edges"][1:])) and t["spine"] == "none"
          and t["half"][:2] == [G, G] and t["half"][3] == "1px" and (t["half"][2] == G if wide else True) and t["box"][0] == "0px" and t["stacked"] == (not wide))
      await pg.close()
      pg = await page(w, [dict(caps()[0], supplied=False, supplier=None)] + caps()[1:]); await pg.evaluate("capsOf()[0].supplied=false; delete capsOf()[0].supplier; draw()"); await pg.wait_for_timeout(400)
      t = await pg.evaluate(GEO)
      chk("%d, a Native Deliverable - one piece on the tile's ground (512), the yellow outline, the gold band on top (485)" % w, t, t["one"] and t["bg"] == "rgb(255, 252, 244)" and t["border"][:5] == ["5px", "rgb(201, 162, 39)", "1px", "1px", "1px"] and t["spine"] == "none")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r366", "PASS" if ok else "FAIL")
asyncio.run(main())
