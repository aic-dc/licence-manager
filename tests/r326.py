import asyncio
from playwright.async_api import async_playwright
import os as _os, sys
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = sys.argv[1] if len(sys.argv) > 1 else None
AL = "the per-person Allowance"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R326'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; for (const l of ['R','G','A']) ensureP(l).core=true; remember(); gateMoved(); goId('params');}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1800}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    opn = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"
    val = "((S.decl.entries.profiles.A||{}).parameter_values||{})['%s']" % AL
    await E(SETUP); await pg.wait_for_timeout(400); await E(opn)
    t = await E("[document.querySelector('#view .allow .prow>span').textContent, document.querySelector('#view').textContent.includes('per-person Allowance'), !!document.querySelector('#view .allow .prow .term, #view .allow .prow [data-term]'), getComputedStyle(document.querySelector('#view .allow .prow>span')).textDecorationLine, document.querySelector('#view details.sec:has(.allow) summary').textContent.includes('A.5.1, UT.2.6')]")
    chk("the name, the old one gone, no term mark, no underline, the citations", t, t[:3] == ["The Open Envelope", False, False] and "underline" not in t[3] and t[4] is True)
    await pg.locator("#view .allow .prow>span").first.hover(); await pg.wait_for_timeout(400)
    await pg.locator("#view .allow .prow>span").first.click(); await pg.wait_for_timeout(300); t = await E("[...document.querySelectorAll('.termdef')].some(e=>e.offsetParent!==null)"); chk("no card on hover or click", t, t is False)
    t = await E("(()=>{const r=document.querySelector('#view .allow .prow'), o=r.querySelector('.opts'); return [o.textContent.replace(/\\s+/g,' ').trim(), r.querySelector('span').getBoundingClientRect().left < o.getBoundingClientRect().left, Math.abs(r.querySelector('span').getBoundingClientRect().top - o.getBoundingClientRect().top) < 12]})()")
    chk("one line: the name left, the answers right", t, t[0].startswith("Unlimited An Allowance") and t[1] and t[2])
    await pg.locator("#view .allow input[type=radio]").nth(0).click(); await pg.wait_for_timeout(300); await E(opn)
    t = await E("[document.querySelectorAll('#view .allow input[type=text]').length, %s]" % val); chk("Unlimited - fields, stored", t, t == [0, "unlimited"])
    if SHOT: await pg.locator("#view details.sec:has(.allow)").screenshot(path=SHOT + "-u.png")
    await pg.locator("#view .allow input[type=radio]").nth(1).click(); await pg.wait_for_timeout(300); await E(opn)
    await pg.fill("#view .allow input[aria-label=Allowance]", "100 queries"); await pg.fill("#view .allow input[aria-label=Period]", "day"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(300); await E(opn)
    t = await E("(()=>{const r=document.querySelector('#view .allow .prow'), l=document.querySelector('#view .allow .allowline'), f=[...document.querySelectorAll('#view .allow input[type=text]')]; return [f.length, f.map(i=>[i.placeholder, i.getAttribute('aria-label')]), !!l && !r.contains(f[0]) && l.getBoundingClientRect().top >= r.getBoundingClientRect().bottom - 1, l.textContent.trim(), Math.abs(l.getBoundingClientRect().right - r.querySelector('.opts').getBoundingClientRect().right) < 2, document.querySelectorAll('#view .allow label input[type=text], #view .allow .f>label').length]})()")
    chk("An Allowance - two fields on a line after the first row, per between, right-aligned, no labels above", t, t[0] == 2 and t[1] == [["Allowance", "Allowance"], ["Period", "Period"]] and t[2] and t[3] == "per" and t[4] and t[5] == 0)
    t = await E(val); chk("stored under the old key", t, t == "100 queries per day")
    t = await E("paramMissing('A').some(x=>/Allowance/i.test(x))"); chk("not missing", t, t is False)
    t = await E("[...document.querySelectorAll('#view details.sec')].map(d=>{const r=d.querySelector('.prow'); return [d.querySelector('summary').firstChild.textContent.trim(), getComputedStyle(r).borderTopWidth]})"); chk("no top border on any box's first row", t, all(x[1] == "0px" for x in t) and len(t) == 3)
    t = await E("[...document.querySelectorAll('#view details.sec')].map(d=>getComputedStyle(d.querySelector('.prow>span')).fontSize)"); chk("Governance's name the size of Reciprocity's", t, t[0] == t[1])
    t = await E("[...document.querySelectorAll('#view details.sec')].map(d=>d.querySelector('summary').firstChild.textContent.trim())"); print("boxes:", t)
    if SHOT: await pg.locator("#view").screenshot(path=SHOT + "-page.png")
    print("errors:", errs); print("r326", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
