import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
STOP = "A filled position no longer fits your answer under The Deliverable as an AI Capability; empty it."
NONE = "1 entry is still needed here. You can go on and come back."
REV_V = "Closed by your answer under Revenue: the Deployment does not realize Deployment Revenue. The Deployment can commit to this Profile once it realizes Deployment Revenue (V.2.1)."
NOT_AI = "Closed by your answer under The Deliverable as an AI Capability: the Deliverable is not an AI Capability, so there can be no Downstream Operators in the Standard's sense (UT.2.17)."
LAST = "This position no longer fits your earlier answers; empty it."
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R304'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; remember(); gateMoved(); goId('choose');}"""
VAL, GDN, SUS = "Value: a Commitment", "Governance: a Requirement of Downstream Operators", "Sustainability: a Commitment"
async def page(b, **kw):
    pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce", **kw); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP); await pg.wait_for_timeout(400); return pg, errs
async def answer(pg, step, has_text, name):
    await pg.evaluate("goId('%s')" % step); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(100)
    await pg.locator(".f.yn", has_text=has_text).get_by_role("button", name=name, exact=True).click(); await pg.wait_for_timeout(250)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True
    pg, errs = await page(b); E = pg.evaluate
    mk = lambda n: "document.querySelector('#view [aria-label=\"%s\"]')" % n
    for n in (SUS, VAL, GDN): await pg.get_by_label(n).click(); await pg.wait_for_timeout(150)
    await E("S.decl.entries.profiles.V.parameter_values={'the remittance rate':'5 per cent'}; remember()")
    t = await E("[held().join(''), !!S.decl.entries.profiles.G.downstream, canGo('params'), stepDone('choose')]"); print("filled - held, Governance downstream, Parameters open, done:", t); ok &= t == ["SV", True, True, True]
    await answer(pg, "rev", "generate revenue", "no"); await answer(pg, "caps", "itself an AI Capability", "no")
    await E("goId('choose')"); await pg.wait_for_timeout(300)
    t = await E("[%s.className, %s.className, getComputedStyle(%s.querySelector('.face.full')).color, held().join(''), !!S.decl.entries.profiles.G.downstream]" % (mk(VAL), mk(GDN), mk(VAL))); print("answers changed - Value, Governance downstream, its colour, held, Governance kept:", t)
    ok &= "amber" in t[0].split() and "on" in t[0].split() and "shut" not in t[0].split() and "amber" in t[1].split() and t[3] == "SV" and t[4] is True
    w = await E("(()=>{const x=document.createElement('span'); x.style.color='var(--warn)'; document.body.append(x); const c=getComputedStyle(x).color; x.remove(); return c})()"); print("the warning colour:", w); ok &= t[2] == w
    t = await E("[canGo('params'), canGo('map'), stepDone('choose'), document.querySelector('#view .nav .dst').textContent, document.querySelector('#view .nav .dk.n').disabled]"); print("blocked - Parameters, Component Map, Profiles done, footer, arrow off:", t); ok &= t == [True, True, True, STOP, False]
    await E("%s.scrollIntoView({block:'center'})" % mk(VAL)); await pg.wait_for_timeout(300); await pg.hover("#view [aria-label=\"%s\"]" % VAL); await pg.wait_for_timeout(250)
    t = await E("(()=>{const c=document.querySelector('.clcard.mxcard'); return c?[c.querySelector('.clt').textContent, [...c.querySelectorAll('.clb p')].map(p=>p.textContent), clCard._pinned]:null})()"); print("hovered - the card:", t)
    ok &= t is not None and t[0] == "Value · Commitment" and t[1] == [REV_V, LAST] and t[2] is False
    await pg.mouse.move(5, 5); await pg.wait_for_timeout(450)
    t = await E("document.querySelectorAll('.clcard').length"); print("the pointer leaves - cards:", t); ok &= t == 0
    await pg.click("#view [aria-label=\"%s\"]" % VAL); await pg.wait_for_timeout(300)
    t = await E("[!!(S.decl.entries.profiles.V||{}).core, %s.className, document.querySelectorAll('.clcard').length, canGo('params')]" % mk(VAL)); print("pressed - Value held, its class, cards, Parameters open:", t)
    ok &= t[0] is False and "shut" in t[1].split() and "amber" not in t[1].split() and t[2] == 0 and t[3] is True
    await pg.click("#view [aria-label=\"%s\"]" % VAL, force=True); await pg.wait_for_timeout(250)
    t = await E("[[...document.querySelectorAll('.clcard.mxcard .clb p')].map(p=>p.textContent), !!(S.decl.entries.profiles.V||{}).core]"); print("pressed again - the ordinary closed card, Value held:", t); ok &= t == [[REV_V], False]
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(100)
    await pg.hover("#view [aria-label=\"%s\"]" % GDN); await pg.wait_for_timeout(250)
    t = await E("[...document.querySelectorAll('.clcard.mxcard .clb p')].map(p=>p.textContent)"); print("Governance downstream hovered:", t); ok &= t == [NOT_AI, LAST]
    await pg.click("#view [aria-label=\"%s\"]" % GDN); await pg.wait_for_timeout(300)
    t = await E("[!!(S.decl.entries.profiles.G||{}).downstream, document.querySelectorAll('#view .mxd.amber').length, canGo('params'), stepDone('choose'), document.querySelector('#view .nav .dst').textContent]"); print("both emptied - Governance downstream, amber marks, Parameters open, done, footer:", t)
    ok &= t == [False, 0, True, True, "This step looks complete."]
    await answer(pg, "rev", "generate revenue", "yes"); await E("goId('choose')"); await pg.wait_for_timeout(300)
    await pg.get_by_label(VAL).click(); await pg.wait_for_timeout(300)
    t = await E("[!!S.decl.entries.profiles.V.core, JSON.stringify(S.decl.entries.profiles.V.parameter_values)]"); print("Value filled again - held, its Parameters:", t); ok &= t == [True, '{"the remittance rate":"5 per cent"}']
    await E("ensureP('S').core=false; tidyP('S'); ensureP('V').core=false; tidyP('V'); draw()"); await pg.wait_for_timeout(200)
    t = await E("document.querySelector('#view .nav .dst').textContent"); print("nothing filled - footer:", t); ok &= t == NONE
    print("errors:", errs); ok &= not errs; await pg.close()
    pt, errs2 = await page(b, has_touch=True); E = pt.evaluate
    for n in (SUS, VAL): await pt.get_by_label(n).click(); await pt.wait_for_timeout(150)
    await answer(pt, "rev", "generate revenue", "no"); await E("goId('choose')"); await pt.wait_for_timeout(300)
    await pt.tap("#view [aria-label=\"%s\"]" % VAL); await pt.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('.clcard.mxcard').length, (clCard||{})._pinned, [...document.querySelectorAll('.clcard.mxcard .clb p')].map(p=>p.textContent), !!S.decl.entries.profiles.V.core]"); print("touch - first tap: cards, pinned, text, Value held:", t); ok &= t == [1, True, [REV_V, LAST], True]
    await pt.tap("#view [aria-label=\"%s\"]" % VAL); await pt.wait_for_timeout(300)
    t = await E("[!!(S.decl.entries.profiles.V||{}).core, document.querySelectorAll('.clcard').length, canGo('params')]"); print("touch - second tap: Value held, cards, Parameters open:", t); ok &= t == [False, 0, True]
    print("errors:", errs2); ok &= not errs2
    print("r304", "PASS" if ok else "FAIL")
    if not ok: raise SystemExit(1)
asyncio.run(main())
