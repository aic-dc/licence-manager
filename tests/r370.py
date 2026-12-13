import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R370'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
import os
SHOT = os.environ.get("SHOT370")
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
      A = await E("capsOf().findIndex(c=>c.name==='Astral Plane')")
      await E("i=>{capsOf()[i].supplier.has_own_licence=true; remember(); capPick(i)}", A); await pg.wait_for_timeout(400)
      Q = """(()=>{const o=document.querySelector('#view .cmopen'), l=o.querySelector('.cmlic'), q=o.querySelector('.cmlicq'), txt=s=>[...o.querySelectorAll('.cmqs *, .cmlic *')].find(e=>e.childElementCount===0 && e.textContent.trim()===s); const w=txt('Where does it come from?'), who=txt('Who supplies it?'); return l ? {bg: getComputedStyle(l).backgroundColor, inside: l.contains(q), first: l.firstElementChild===q, hair: getComputedStyle(q).borderBottomWidth, kids: l.children.length, whereOut: !!w && !l.contains(w), whoOut: !!who && !l.contains(who)} : null})()"""
      t = await E(Q)
      chk("%d - yes: the question first in the tinted panel, a hairline under it; the Capability's answers outside" % width, t, t and t["bg"] == "rgb(246, 248, 251)" and t["inside"] and t["first"] and t["hair"] == "1px" and t["kids"] > 1 and t["whereOut"] and t["whoOut"])
      if SHOT: await pg.locator("#view .cmopen").screenshot(path=SHOT + "/370 - built, %d.png" % width)
      await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
      t = await E(Q); chk("%d - no: the panel holds the question alone" % width, t, t and t["inside"] and t["first"] and t["kids"] == 1)
      await E("capClose()"); await pg.wait_for_timeout(300)
      N = await E("capsOf().findIndex(c=>c.supplied===false)"); await E("i=>capPick(i)", N); await pg.wait_for_timeout(400)
      t = await E("!!document.querySelector('#view .cmopen .cmlic')"); chk("%d - a Native Capability has no panel" % width, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r370", "PASS" if ok else "FAIL")
asyncio.run(main())
