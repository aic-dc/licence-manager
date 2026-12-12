import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R334'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ['R','S','V'].forEach(l=>ensureP(l).core=true); remember(); gateMoved(); goId('params');}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 2400}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP); await pg.wait_for_timeout(500)
    E = pg.evaluate
    async def open_sec(name):
      sm = pg.locator("#view details.sec > summary", has_text=name)
      if not await sm.evaluate("e=>e.parentElement.open"): await sm.click(); await pg.wait_for_timeout(250)
    need = "held().reduce((k,l)=>k+paramMissing(l).length,0)"
    await open_sec("Reciprocity")
    row = pg.locator("#view details.sec[open] .pv .prow").first
    clr = row.locator("button.pvclr")
    vis = "(e=>getComputedStyle(e).visibility)"
    t = await clr.evaluate(vis); chk("an empty rate - no Clear shown", t, t == "hidden")
    x0 = await row.locator("input.pvin").evaluate("e=>[e.getBoundingClientRect().left, e.getBoundingClientRect().width]")
    n0 = await E(need)
    await row.locator("input.pvin").fill("12"); await pg.wait_for_timeout(200)
    t = [await clr.evaluate(vis), await row.locator("input.pvin").evaluate("e=>[e.getBoundingClientRect().left, e.getBoundingClientRect().width]")]
    chk("a rate with a value - Clear shown, the field where it was", t, t[0] == "visible" and t[1] == x0)
    await clr.click(); await pg.wait_for_timeout(200)
    t = [await row.locator("input.pvin").input_value(), await E(need), await clr.evaluate(vis), await E("(S.decl.entries.profiles.R.parameter_values||{})")]
    chk("Clear - the field empty, one more entry needed, Clear hidden, no value", t, t[0] == "" and t[1] == n0 and t[2] == "hidden" and t[3] == {})
    await row.locator("button.pvmin").click(); await pg.wait_for_timeout(200)
    t = [await row.locator("button.pvmin").get_attribute("aria-pressed"), await clr.evaluate(vis), await E(need)]
    chk("the minimum chip pressed - on, Clear shown, one entry fewer", t, t[0] == "true" and t[1] == "visible" and t[2] == n0 - 1)
    await clr.click(); await pg.wait_for_timeout(200)
    t = [await row.locator("button.pvmin").get_attribute("aria-pressed"), await row.locator("input.pvin").input_value(), await E("(S.decl.entries.profiles.R.parameter_values||{})"), await E(need)]
    chk("then cleared - the chip released, nothing left", t, t == ["false", "", {}, n0])
    await open_sec("Sustainability")
    rows = pg.locator("#view details.sec[open] .pv .prow")
    k = await rows.count(); good = 0
    for i in range(k):
      r = rows.nth(i)
      if not await r.locator("input.pvin").count(): continue
      await r.locator("input.pvin").fill("3"); await pg.wait_for_timeout(80)
      if await r.locator("button.pvclr").evaluate(vis) != "visible": continue
      await r.locator("button.pvclr").click(); await pg.wait_for_timeout(80)
      if await r.locator("input.pvin").input_value() == "": good += 1
    chk("each of Sustainability's rates shows Clear and clears", [good, k], good == k and k >= 8)
    await open_sec("Value")
    ar = pg.locator("#view details.sec[open] .prow.areas .arow").first
    t = await ar.locator("button.pvclr").evaluate(vis); chk("an empty Area - no Clear shown", t, t == "hidden")
    u0 = await ar.locator("textarea, input[type=text]").first.evaluate("e=>[e.getBoundingClientRect().left, e.getBoundingClientRect().width]")
    await E("S.areas=[{country:'Kenya',unit:'Siaya County'}]; ensureP('V').parameter_values=Object.assign(ensureP('V').parameter_values||{}, {'the Selected Area':'Siaya County, Kenya'}); draw()"); await pg.wait_for_timeout(300)
    await open_sec("Value")
    ar = pg.locator("#view details.sec[open] .prow.areas .arow").first
    t = [await ar.locator("button.pvclr").evaluate(vis), await ar.locator("textarea, input[type=text]").first.evaluate("e=>[e.getBoundingClientRect().left, e.getBoundingClientRect().width]")]
    chk("an Area entered - Clear shown, the field where it was", t, t[0] == "visible" and t[1] == u0)
    await E("S.areas.push({}); draw()"); await pg.wait_for_timeout(300); await open_sec("Value")
    rs = pg.locator("#view details.sec[open] .prow.areas .arow")
    t = await E("[...document.querySelectorAll('#view details.sec[open] .prow.areas .arow')].map(r=>{const u=r.querySelector('textarea, input[type=text]').getBoundingClientRect(); return [Math.round(u.left), Math.round(u.width)]})")
    chk("the Areas' fields line up, Clear or Remove", t, len(t) == 2 and t[0] == t[1])
    await rs.nth(1).get_by_role("button", name="Remove this Area").click(); await pg.wait_for_timeout(300)
    t = await E("document.querySelectorAll('#view details.sec[open] .prow.areas .arow').length"); chk("an empty second Area removed in one click", t, t == 1)
    await pg.locator("#view details.sec[open] .prow.areas .arow").first.locator("button.pvclr").click(); await pg.wait_for_timeout(300)
    t = await E("[(S.decl.entries.profiles.V.parameter_values||{})['the Selected Area'], S.areas]"); chk("the Area's Clear - its row empty", t, t[0] is None and t[1] == [{}])
    t = await E("[...document.querySelectorAll('button.pvclr, button.segclr')].filter(b=>b.dataset.sure).length"); chk("no Clear arms", t, t == 0)
    await E("S.aiAtWork=true; S.delivIsAI=false; S.deployment.ai_capabilities=[]; goId('map')"); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="Remove this AI Capability").click(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities.length"); chk("an unnamed, unanswered Capability removed in one click", t, t == 0)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
    await pg.get_by_label("Name", exact=True).fill("Fault predictor"); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(300)
    rm = pg.locator("#view .cmed .cmrm button")
    await rm.click(); await pg.wait_for_timeout(200)
    t = [await E("S.deployment.ai_capabilities.length"), await rm.text_content(), await rm.evaluate("e=>getComputedStyle(e).color")]
    chk("a named one - the first click asks, in red", t, t[0] == 1 and t[1] == "Remove this AI Capability for good?" and t[2] == "rgb(161, 42, 42)")
    await rm.click(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities.length"); chk("the second removes it", t, t == 0)
    print("errors:", errs); print("r334", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
