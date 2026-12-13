import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R380'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, motion="reduce"):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    for w in (1440, 420):
      pg = await page(w); E = pg.evaluate
      CITE = """(sel=>{const q=document.querySelector(sel); if(!q) return null; const c=q.querySelector('.cl'), cs=c?getComputedStyle(c):null, ref=document.querySelector('#view .card .cl, #view h3 .cl, #view details.sec summary .cl'); return {text: c ? c.textContent.trim() : null, links: c ? [...c.querySelectorAll('a')].map(a=>a.textContent) : [], ias: /IAS 24/.test(q.innerText), font: cs ? [cs.fontFamily, cs.fontSize] : null}})"""
      await E("supPick('capgemini')"); await pg.wait_for_timeout(500)
      t = await E(CITE + "('#view .cmsupopen .cmsoq')"); chk("%d - Capgemini's open box: the question cites UT.2.15 alone" % w, t, t and t["text"] == "UT.2.15" and t["links"] == ["UT.2.15"])
      await E("supClose()"); await pg.wait_for_timeout(400); await E("capPick(5)"); await pg.wait_for_timeout(400)
      await pg.locator("#view .cmopen select").select_option("__new"); await pg.wait_for_timeout(400)
      t = await E(CITE + "('#view .cmnewbox .cmnq')"); chk("%d - a new Supplier's box: the question cites UT.2.15 alone" % w, t, t and t["text"] == "UT.2.15" and t["links"] == ["UT.2.15"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r380", "PASS" if ok else "FAIL")
asyncio.run(main())
