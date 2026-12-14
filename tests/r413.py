import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT413")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R413'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  const caps=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}]; for (let n=1;n<=24;n++) caps.push({name:'Helper '+n, part:'Helps with task '+n, supplied:false}); caps.push({name:'Chat GPT', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O', core:true}])}});
  S.deployment.ai_capabilities=caps; _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; S.cmView='list'; remember(); gateMoved(); S.at='map'; draw();}"""
ROW = """(()=>{const r=[...document.querySelectorAll('#view .cmlist tbody tr')].find(r=>r.children[0].textContent==='Chat GPT'); return r ? {i:+r.dataset.cap, role:r.querySelector('.cmlrole').textContent, open:r.querySelector('.cmlop').textContent, out:r.style.outline||getComputedStyle(r).outlineStyle, back:r.classList.contains('cmlback')} : null})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 800 else str(got)[:800] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      if w == 1440:
        t = await E("(()=>{const l=document.querySelector('#view .cmlist'); return [l.scrollWidth, l.clientWidth, getComputedStyle(l).overflowX]})()")
        chk("1440 - the list's columns fit: no horizontal scroll bar", t, t[0] <= t[1])
      await E("(()=>{const l=document.querySelector('#view .cmlist'), r=[...l.querySelectorAll('tbody tr')].find(r=>r.children[0].textContent==='Chat GPT'); l.scrollTop=l.scrollHeight; window.scrollTo(0, 0); window.scrollTo(0, Math.max(0, r.getBoundingClientRect().top - 400))})()"); await pg.wait_for_timeout(200)
      before = await E("[window.scrollY, document.querySelector('#view .cmlist').scrollTop]")
      r0 = await E(ROW); chk("%d - Chat GPT's row: no role, its role still open" % w, r0, r0["role"] == "" and "role" in r0["open"].lower())
      await E("document.querySelector(\"#view .cmlist tbody tr[data-cap='%d'] > th\").click()" % r0["i"]); await pg.wait_for_timeout(700)
      t = await E("""(()=>{const p=document.querySelector('#view .cmlpanel'), l=document.querySelector('#view .cmlist'), r=document.querySelector('#view .cmlist tr.cmlfrom'), o=[...l.querySelectorAll('tbody tr:not(.cmlfrom)')][0]; const P=p&&p.getBoundingClientRect(), R=r&&r.getBoundingClientRect(); return [!!p && !!p.querySelector('.cmopencard'), !!l, !document.querySelector('#view .cmd:not(.cmlpanel)'), (document.querySelector('#view .cmbar .cmvw button[data-v=list]')||{}).getAttribute && document.querySelector('#view .cmbar .cmvw button[data-v=list]').getAttribute('aria-pressed'), S.cmView, getComputedStyle(o).opacity, !!R && !!P && P.top >= R.bottom - 1, (p.querySelector('.cmhf.nm')||{}).value]})()""")
      chk("%d - a click on Chat GPT opens its card over the list: the list behind, List still pressed, the rest dimmed, the row in view above" % w, t, t[0] and t[1] and t[2] and t[3] == "true" and t[4] == "list" and t[5] == "0.55" and t[6] and t[7] == "Chat GPT")
      if SHOT: await pg.screenshot(path=SHOT + "/413 - built, Chat GPT open over the list, %d.png" % w)
      await pg.locator("#view .cmlpanel .cmhf.pt").fill("Answers the public"); await pg.wait_for_timeout(200)
      await pg.locator("#view .cmlpanel .cmclose").first.click(); await pg.wait_for_timeout(300)
      after = await E("[window.scrollY, document.querySelector('#view .cmlist').scrollTop, !!document.querySelector('#view .cmlpanel'), S.cmView]")
      r1 = await E(ROW)
      chk("%d - Close: back in the list at the same scroll" % w, [before, after], after[2] is False and after[3] == "list" and abs(after[0] - before[0]) <= 2 and abs(after[1] - before[1]) <= 2)
      chk("%d - the row outlined, showing the role, its Still open emptied" % w, r1, r1["back"] and r1["role"] == "Answers the public" and r1["open"] == "")
      if SHOT: await pg.wait_for_timeout(100); await pg.screenshot(path=SHOT + "/413 - built, closed into the list, %d.png" % w)
      await pg.wait_for_timeout(1100); t = await E(ROW); chk("%d - the outline gone after a second" % w, t["back"], t["back"] is False)
      await pg.locator("#view .cmlist tbody tr[data-cap='%d'] .cmls" % r0["i"]).click(); await pg.wait_for_timeout(700)
      t = await E("[!!document.querySelector('#view .cmlpanel .cmsupopen'), (document.querySelector('#view .cmlpanel .cmhf.nm')||{}).value, !!document.querySelector('#view .cmlist'), S.cmView]")
      chk("%d - a click on OpenAI opens its box over the list" % w, t, t == [True, "OpenAI", True, "list"])
      if SHOT: await pg.screenshot(path=SHOT + "/413 - built, OpenAI open over the list, %d.png" % w)
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)
      t = await E("[!!document.querySelector('#view .cmlpanel'), !!document.querySelector('#view .cmlist'), S.cmView]")
      chk("%d - Escape closes it into the list" % w, t, t == [False, True, "list"])
      await pg.locator("#view .cmlist tbody tr[data-cap='%d'] > th" % r0["i"]).click(); await pg.wait_for_timeout(600)
      await pg.locator("#view .cmlveil").click(position={"x": 5, "y": 5}, force=True); await pg.wait_for_timeout(400)
      t = await E("[!!document.querySelector('#view .cmlpanel'), S.cmView]"); chk("%d - a click on the dimmed list closes it into the list" % w, t, t == [False, "list"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r413", "PASS" if ok else "FAIL")
asyncio.run(main())
