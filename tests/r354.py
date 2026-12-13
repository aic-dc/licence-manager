import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R354'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; caps.forEach(c=>{ if (c.supplier) c.supplier.ut74={R:true}; }); remember(); gateMoved(); goId('map');}"""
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
    async def page(width, motion):
      pg = await b.new_page(viewport={"width": width, "height": 2000}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(600); return pg
    async def settle(pg):
      for _ in range(100):
        if not await pg.evaluate("document.getAnimations().some(a=>a.playState==='running' && a.effect && a.effect.getTiming().iterations!==Infinity)"): break
        await pg.wait_for_timeout(50)
      await pg.wait_for_timeout(120)
    pg = await page(1440, "no-preference"); E = pg.evaluate
    cap = lambda k: '#view .cmd>.cmsup[data-sup="%s"]' % k
    await pg.locator(cap("capgemini")).click(); await settle(pg)
    t = await E("(()=>{const b=document.querySelector('#view .cmd>.cmsupopen'), cs=getComputedStyle(b); return [b.dataset.sup, cs.gridColumnStart, cs.borderTopWidth+' '+cs.borderTopColor, !!document.querySelector('.cmsuped'), !!document.querySelector('#view .cmveil'), b.querySelector('.k').textContent, !!b.querySelector('.cmclose'), !!b.querySelector('.cmhf.nm'), b.querySelector('.cmsohelp').textContent]})()")
    chk("Capgemini opens in place: in the Supplier column, the 2 px border, no editor below, the veil; kind, Close, the name in place, the Supplies line", t, t == ["capgemini", "1", "2px rgb(24, 95, 165)", False, True, "Upstream Supplier · Related", True, True, "Supplies Control Plane and Astral Plane."])
    t = await E(LIT)
    chk("its cards and connector above the veil; Anthropic's and OpenAI's under it", t, t["cards"] == {"cp": "lit", "ap": "lit", "sun": "veiled", "gpt": "veiled"} and t["top"] == ["capgemini"] and "capgemini" not in t["under"] and "anthropic" in t["under"] and "openai" in t["under"])
    nm = pg.locator("#view .cmsupopen .cmhf.nm")
    await nm.fill(""); await nm.press("Tab"); await pg.wait_for_timeout(200)
    t = await E("[document.querySelector('#view .cmsupopen .cmhf.nm').value, capsOf()[3].supplier.name, capsOf()[4].supplier.name]"); chk("clearing the name restores Capgemini", t, t == ["Capgemini", "Capgemini", "Capgemini"])
    await nm.fill("Capgemini SE"); await pg.wait_for_timeout(150)
    t = await E("[capsOf()[3].supplier.name, capsOf()[4].supplier.name]"); chk("renamed Capgemini SE - both Capabilities' Supplier", t, t == ["Capgemini SE", "Capgemini SE"])
    await pg.keyboard.press("Escape"); await settle(pg)
    t = await E("[!!document.querySelector('#view .cmsupopen'), !!document.querySelector('#view .cmveil'), (document.activeElement||{}).dataset ? document.activeElement.dataset.sup : null, document.querySelector('#view .cmd>.cmsup[data-sup=\"capgemini se\"] .nm').textContent]")
    chk("Escape closes it and focuses the box; the box on the map reads Capgemini SE", t, t == [False, False, "capgemini se", "Capgemini SE"])
    await pg.locator(cap("capgemini se")).click(); await settle(pg)
    await pg.locator("#view .cmsupopen .cmsoq").get_by_role("button", name="no").click(); await pg.wait_for_timeout(150)
    t = await E("[document.querySelectorAll('#view svg.cmtop path.rg').length, document.querySelectorAll('#view svg.cmtop path.hd').length, !!document.querySelector('#view .cmsupopen')]"); chk("no to the Related Party question - both connectors turn from diamonds to heads at once, the box stays open", t, t == [0, 2, True])
    await E("capPick(5)"); await settle(pg)
    t = await E("[!!document.querySelector('#view .cmsupopen'), supSel, document.querySelector('#view .cmopencard .cmhf.nm').value]"); chk("opening Chat GPT while Capgemini is open closes Capgemini", t, t == [False, None, "Chat GPT"])
    await E("capClose()"); await settle(pg)
    await pg.locator(cap("openai")).click(); await settle(pg)
    await pg.locator("#view .cmveil").click(position={"x": 6, "y": 6}); await settle(pg)
    t = await E("[!!document.querySelector('#view .cmsupopen'), !!document.querySelector('#view .cmveil'), !!document.querySelector('#view .cmghost')]"); chk("the veil closes it, nothing left behind", t, t == [False, False, False])
    await pg.locator(cap("openai")).click(); await settle(pg); await pg.locator("#view .cmsupopen .cmclose").click(); await settle(pg)
    t = await E("[!!document.querySelector('#view .cmsupopen'), !!document.querySelector('#view .cmveil')]"); chk("Close closes it", t, t == [False, False])
    await pg.locator(cap("openai")).focus(); await pg.keyboard.press("Enter"); await settle(pg)
    t = await E("!!document.querySelector('#view .cmsupopen[data-sup=\"openai\"]')"); chk("Enter on the box opens it", t, t is True)
    await pg.close()
    pg = await page(1440, "reduce"); E = pg.evaluate
    await pg.locator(cap("capgemini")).click(); t = await E("document.getAnimations().filter(a=>a.playState==='running').length")
    chk("with reduced motion no animation runs", t, t == 0)
    await pg.close()
    pg = await page(420, "no-preference"); E = pg.evaluate
    await pg.locator(cap("capgemini")).click(); await settle(pg)
    t = await E("(()=>{const b=document.querySelector('#view .cmsupopen').getBoundingClientRect(), c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm').textContent==='Control Plane').getBoundingClientRect(); return [Math.round(b.width), Math.round(c.width), b.bottom<=c.top]})()")
    chk("at 420 - the box opens at full width, its cards beneath it, indented 26 px under it", t, abs(t[0] - t[1] - 26) <= 2 and t[2])
    t = await E(LIT); chk("at 420 - its cards lit", [t["cards"]["cp"], t["cards"]["ap"]], [t["cards"]["cp"], t["cards"]["ap"]] == ["lit", "lit"])
    await pg.close()
    src = open(_os.path.join(_T, "..", "src", "manager.js")).read()
    chk("the editor below the map is gone from the source", ["supEditor" in src, "cmsuped" in src], "supEditor" not in src and "cmsuped" not in src)
    print("errors:", errs); ok &= not errs
    print("r354", "PASS" if ok else "FAIL")
asyncio.run(main())
