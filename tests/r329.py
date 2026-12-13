import asyncio, sys
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = sys.argv[1] if len(sys.argv) > 1 else None
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R329'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; for (const l of ['R','S','G','A']) ensureP(l).core=true; ensureP('O').upstream=true; S.deployment.ai_capabilities=[{name:'Vision model', part:'Reads photos', supplied:true, supplier:{name:'Nimbus', its_licence_page:'https://nimbus.example/licence'}}]; S.deployment.supply_agreements=[{form:'General terms', dealing:'the API', refers_to_licence:true}]; remember(); gateMoved(); goId('ident');}"""
FIELDS = """[...document.querySelectorAll('#view textarea, #view input')].filter(e=>e.offsetParent!==null && !['checkbox','radio','file','hidden','button'].includes(e.type)).map(e=>{const cs=getComputedStyle(e); return {tag:e.tagName, type:e.type||'', mode:e.getAttribute('inputmode')||'', list:!!e.getAttribute('list'), resize:cs.resize, h:Math.round(e.getBoundingClientRect().height), many:e.dataset.lines==='1', pvin:e.classList.contains('pvin'), uri:!!e.dataset.uri||e.dataset.input==='1', hf:e.classList.contains('cmhf'), lab:(e.getAttribute('aria-label')||e.placeholder||(e.closest('.f')&&e.closest('.f').querySelector('label')||{}).textContent||'').slice(0,40)}})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1400}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.route("https://nimbus.example/**", lambda r: r.abort())
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    await E(SETUP); await pg.wait_for_timeout(500)
    ids = await E("steps().map(x=>x.id).filter(canGo)"); print("open steps:", ids)
    areas, kept, bad = 0, 0, []
    for i in ids:
      await E("goId('%s')" % i); await pg.wait_for_timeout(250)
      await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(150)
      for _ in range(4):
        n = await E("(()=>{const x=document.querySelector('#view .item.shut .ih'); if (x) x.click(); return !!x})()"); await pg.wait_for_timeout(150)
        if not n: break
      if i == "map": await E("capPick(0)"); await pg.wait_for_timeout(200)
      if i == "agree": await E("(S.deployment.supply_agreements||[]).length && (cdSel=0, draw())"); await pg.wait_for_timeout(200)
      fl = await E(FIELDS)
      if "--list" in sys.argv: print(i, [(f["tag"][0], f["type"], f["lab"][:22], f["h"], f["many"]) for f in fl])
      for f in fl:
        one_line_kind = f["type"] in ("date", "number", "email", "url") or f["mode"] or f["list"] or f["uri"]
        if f["tag"] == "TEXTAREA":
          areas += 1
          if f["hf"]: continue
          if f["resize"] != "vertical" or (not f["pvin"] and abs(f["h"] - 44) > 1) or one_line_kind: bad.append((i, "area", f))
        else:
          kept += 1
          if not one_line_kind: bad.append((i, "input", f))
    chk("free-text fields as text areas, one-line kinds kept as inputs - areas, inputs, wrong", (areas, kept, bad[:6]), areas >= 9 and kept > 0 and not bad)
    await E("goId('ident')"); await pg.wait_for_timeout(300)
    nm = await E("(()=>{const t=[...document.querySelectorAll('#view textarea')].find(e=>!e.dataset.lines); return t ? (t.getAttribute('aria-label')||(t.closest('.f')&&t.closest('.f').querySelector('label')||{}).textContent||'').slice(0,50) : null})()")
    loc = pg.locator("#view textarea.one").first; await loc.click(); await loc.press("End"); await loc.press("Enter"); await loc.type(" Lines"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view textarea.one').value, JSON.stringify(S.decl.entries).includes('\\\\n')]"); chk("Enter in a one-line field (%s) - value, a break stored" % nm, t, "\n" not in t[0] and t[1] is False)
    await E("goId('agree')"); await pg.wait_for_timeout(300); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await E("(()=>{ if (!(S.deployment.supply_agreements||[]).length) S.deployment.supply_agreements=[{}]; cdSel=0; draw(); })()"); await pg.wait_for_timeout(300)
    many = pg.locator("#view textarea[data-lines='1']").first
    lab = await many.evaluate("e=>(e.closest('.f')&&e.closest('.f').querySelector('label')||{}).textContent")
    await many.fill(""); await many.type("First line"); await many.press("Enter"); await many.type("second line"); await pg.wait_for_timeout(300)
    t = await E("JSON.stringify(S.deployment.supply_agreements)"); chk("a field of several lines (%s) stores its break" % lab, t, "First line\\nsecond line" in t)
    if SHOT:
      await many.evaluate("e=>{e.style.height='9rem'}"); await pg.wait_for_timeout(200)
      await many.evaluate("e=>e.closest('details.sec').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200)
      await pg.screenshot(path=SHOT)
    print("errors:", errs); print("r329", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
