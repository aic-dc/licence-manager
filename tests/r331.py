import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(ai)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R331'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=ai; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; remember(); gateMoved(); goId('ident');}"""
TOAST = "(()=>{const t=document.getElementById('toast'); return !!(t && t.classList.contains('on'))})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(w, ai=True):
      pg = await b.new_page(viewport={"width": w, "height": 1000}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, ai); await pg.wait_for_timeout(500); return pg
    pg = await page(1440); E = pg.evaluate
    t = await E("[...document.querySelectorAll('#steps li.grp')].map(g=>[g.textContent.trim().slice(0,20), g.getAttribute('title')])"); chk("no band name carries a tip", t, t and all(x[1] is None for x in t))
    t = await E("(()=>{const st=steps(); return [...document.querySelectorAll('#steps button[data-step]')].map(b=>{const x=st.find(y=>y.id===b.dataset.step); return [b.dataset.step, b.title, x.t||shortT(x)]}).filter(r=>r[1]!==r[2])})()"); chk("every segment's tip is its full name, nothing else", t, t == [])
    t = await E("[...document.querySelectorAll('#steps button[data-step]')].map(b=>b.title).filter(s=>/^(Go to|Back to|Next|Opens once|Optional and private|Not yet included|Done:|Still open|That step)/.test(s))"); chk("no other wording in the tips", t, t == [])
    await E("goId('deployer')"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const st=steps(), i=st.findIndex(x=>x.id===S.at), nm=x=>x.t||shortT(x); return [[...document.querySelectorAll('#view .nav .dk')].map(b=>b.title), [nm(st[i-1]), nm(st[i+1])]]})()"); chk("the foot's arrows: the neighbouring steps' names", t, t[0] == t[1])
    shut = await E("steps().map(x=>x.id).find(id=>NOT_IN_VERSION(id))")
    await pg.locator("#steps button[data-step='%s']" % shut).click(force=True); await pg.wait_for_timeout(250)
    t = await E("[S.at, %s]" % TOAST); chk("a click on a shut step - stays, no notice", t, t == ["deployer", False])
    await pg.locator("#steps li.grp.later").first.click(force=True); await pg.wait_for_timeout(250)
    t = await E(TOAST); chk("a click on a shut band's name - no notice", t, t is False)
    notyet = await E("steps().map(x=>x.id).find(id=>!NOT_IN_VERSION(id) && !stepOK(id))")
    await E("goId('%s')" % notyet); await pg.wait_for_timeout(250)
    t = await E("[S.at, %s]" % TOAST); chk("a step not yet open (%s) - stays, no notice" % notyet, t, t == ["deployer", False])
    await E("S.at='%s'; draw()" % shut); await pg.wait_for_timeout(400)
    t = await E("[NOT_IN_VERSION(S.at), %s]" % TOAST); chk("an address into a shut step - lands elsewhere, no notice", t, t == [False, False])
    t = await E("[typeof toast, ...[...document.querySelectorAll('body *')].filter(e=>e.id!=='toast' && /toast/i.test(e.className||'')).map(e=>e.className)]"); chk("no other notice of its kind", t, t == ["function"])
    async def card(sel):
      g = pg.locator(sel).first; await g.hover(); await pg.wait_for_timeout(200)
      return await E("(()=>{const c=document.querySelector(%r); return c && getComputedStyle(c).display!=='none'})()" % (sel + " .lockcard"))
    t = [await card("#steps .grp .glock.gclock")]; await pg.mouse.move(5, 900); await E("PRE_RELEASE=true; draw()"); await pg.wait_for_timeout(300)
    t.append(await card("#steps .grp .glock:not(.gclock):not(.gwarn)")); await pg.mouse.move(5, 900)
    await pg.close()
    pg = await page(1440, False); E = pg.evaluate
    g = pg.locator("#steps .grp .glock.gwarn").first; await g.hover(); await pg.wait_for_timeout(200)
    t.append(await E("getComputedStyle(document.querySelector('#steps .grp .glock.gwarn .lockcard')).display!=='none'")); await pg.close()
    chk("the three band cards still open - clock, lock, warning", t, t == [True, True, True])
    bad = []; seen = 0
    for w in (1440, 1024, 760, 420):
      pg = await page(w); E = pg.evaluate
      ids = await E("steps().map(x=>x.id).filter(id=>canGo(id))")
      for at in ids:
        await E("goId('%s')" % at); await pg.wait_for_timeout(120)
        n = await E("document.querySelectorAll('#steps .grp .glock').length")
        for k in range(n):
          g = pg.locator("#steps .grp .glock").nth(k)
          if not await g.is_visible(): continue
          await g.focus(); await pg.wait_for_timeout(60)
          r = await E("""(k=>{const c=document.querySelectorAll('#steps .grp .glock')[k].querySelector('.lockcard'), b=document.querySelector('#steps button[aria-current=step]'); if (!c || getComputedStyle(c).display==='none' || !b) return null; const a=c.getBoundingClientRect(), s=b.getBoundingClientRect(), li=b.closest('li').getBoundingClientRect(), z={l:Math.min(s.left,li.left), r:Math.max(s.right,li.right), t:Math.min(s.top,li.top), b:Math.max(s.bottom,li.bottom)+12}; return [a.left<z.r && a.right>z.l && a.top<z.b && a.bottom>z.t, Math.round(a.top), Math.round(z.t)]})(%d)""" % k)
          if r is None: continue
          seen += 1
          if r[0]: bad.append((w, at, k, r[1:]))
        await E("document.activeElement && document.activeElement.blur()")
      await pg.close()
    chk("band cards opened at every step and width (%d) never cover the current step's line or notch" % seen, bad[:6], seen > 20 and not bad)
    print("errors:", errs); print("r331", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
