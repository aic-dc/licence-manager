import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R371'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
RINGS = r"""(()=>{const out=[]; document.querySelectorAll('#view svg path.ln[data-sup="capgemini"]').forEach(ln=>{ let e=ln.nextElementSibling, rg=null; while(e && !e.classList.contains('ln')){ if(e.classList.contains('rg')) rg=e; e=e.nextElementSibling; } if(!rg) return; const sv=ln.ownerSVGElement.getBoundingClientRect(), bb=rg.getBBox(), cx=sv.left+bb.x+bb.width/2, cy=sv.top+bb.y+bb.height/2, m=ln.getAttribute('d').match(/^M\s*([\d.-]+)\s+([\d.-]+)/), sx=sv.left+ +m[1], sy=sv.top+ +m[2];
  const bx=[...document.querySelectorAll('#view .cmsup[data-sup="capgemini"]')].find(b=>b.getBoundingClientRect().width>0).getBoundingClientRect(), near=(a,b)=>Math.abs(a-b)<=1.5;
  const edge = near(cx,bx.right)&&near(cy,bx.top+bx.height/2) ? 'right' : near(cy,bx.bottom)&&cx>bx.left&&cx<bx.right ? 'bottom' : near(cy,bx.top)&&cx>bx.left&&cx<bx.right ? 'top' : null;
  out.push({edge, two: (rg.getAttribute('d').match(/M/g)||[]).length, wide: Math.round(Math.max(bb.width,bb.height)), far: Math.round(Math.hypot(sx-cx, sy-cy)*2)/2}); }); return out; })()"""
HEADS = "(n => [...document.querySelectorAll('#view svg path.hd')].filter(h=>h.dataset.to.split(' ').includes(String(n))).length)"
TEXT = "(()=>{const v=document.querySelector('#view .cmw'); return [/Related Capability/.test(v.innerText), document.querySelectorAll('#view svg path.dm').length, [...v.querySelectorAll('.cmsup .k, .cmsohead .k')].filter(k=>k.offsetParent).map(k=>k.textContent.trim()).filter(t=>/Related/.test(t))]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for width in (1440, 420):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      CP = await E("capsOf().findIndex(c=>c.name==='Control Plane')"); AP = await E("capsOf().findIndex(c=>c.name==='Astral Plane')")
      async def look(what, edge, cards):
        t = await E(TEXT); r = await E(RINGS); hs = [await E(HEADS, n) for n in cards]
        chk("%d, %s - no Related Capability, no diamonds; the kind reads Upstream Supplier · Related" % (width, what), t, t[0] is False and t[1] == 0 and t[2] and all(x == "Upstream Supplier · Related" for x in t[2]))
        chk("%d, %s - two linked rings on Capgemini's %s edge, the line from their far end" % (width, what, edge), r, r and all(x["edge"] == edge and x["two"] == 2 and 15 <= x["wide"] <= 18 and abs(x["far"] - 8) <= 1.5 for x in r))
        chk("%d, %s - an arrowhead at each of Capgemini's cards" % (width, what), hs, all(h == 1 for h in hs))
      await look("the map", "right" if width > 1000 else "bottom", [CP, AP])
      await E("i=>capPick(i)", CP); await pg.wait_for_timeout(600); await look("Control Plane open", "right" if width > 1000 else "bottom", [CP])
      await E("capClose()"); await pg.wait_for_timeout(500); await E("supPick('capgemini')"); await pg.wait_for_timeout(700)
      t = await E("(()=>{const o=document.querySelector('#view .cmsupopen'); return [o.querySelector('.cmsohead .k').textContent, /a Related Party\?/.test(o.querySelector('.cmsoq').textContent)]})()")
      chk("%d, Capgemini open - the kind short, the question in full" % width, t, t == ["Upstream Supplier · Related", True])
      await look("Capgemini open", "right" if width > 1000 else "bottom", [CP, AP])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r371", "PASS" if ok else "FAIL")
asyncio.run(main())
