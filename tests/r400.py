import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT400")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R400'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}]; S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}]; remember(); gateMoved(); goId('pubpage');}"""
GONE = ["The internet domain", "The address of the Licence Page", "The page the Manager builds goes here.", "which this tool does not prepare"]
HELP = "The URL where the Licence Page will be published, under a domain the Deployer controls and is publicly identified by."
STYLE = "(sel => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); return [c.fontSize, c.color, c.fontFamily, c.lineHeight]; })"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 600 else str(got)[:600] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await E(SETUP); await pg.wait_for_timeout(700)
      t = await E("[S.at, [...document.querySelectorAll('#view input:not([type=hidden]), #view textarea, #view select')].filter(e=>e.offsetParent).map(e=>[e.id, e.getAttribute('aria-label'), e.placeholder]), (document.querySelector('#view .f .help')||{}).textContent]")
      chk("%d - the step: one field with an accessible name only, the help line" % w, t, t[0] == "pubpage" and t[1] == [["pub-page", "The URL of the Licence Page", "https://example.org/aic-dc/"]] and t[2] == HELP)
      a = await E(STYLE, "#view .f .help"); await E("goId('ident')"); await pg.wait_for_timeout(400); d = await E(STYLE, "#view .f .help"); await E("goId('pubpage')"); await pg.wait_for_timeout(400)
      chk("%d - the help line in the Deliverable step's style and size" % w, [a, d], a == d and a is not None)
      t = await E("[document.querySelector('#view').innerText, (document.querySelector('#view').innerText.match(/Where the licence will be published/g)||[]).length]")
      chk("%d - none of the old texts; the lead once at most" % w, [[g for g in GONE if g in t[0]], t[1]], not [g for g in GONE if g in t[0]] and t[1] <= 1)
      await pg.locator("#pub-page").fill("https://flowers.example/aic-dc/"); await pg.wait_for_timeout(300)
      t = await E("[S.decl.entries.published_at, stepDone('pubpage'), allMissing().filter(x=>x[0]==='pubpage').length]")
      chk("%d - the URL kept, the domain taken from its host, the step done" % w, t, t == [{"page": "https://flowers.example/aic-dc/", "domain": "flowers.example"}, True, 0])
      if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/400 - built, %d.png" % w)
      await E("goId('agree')"); await pg.wait_for_timeout(600)
      t = await E("document.querySelector('#view .cdrefp .reftxt').textContent"); chk("%d - the reference panel reads the address" % w, t, "published at https://flowers.example/aic-dc/. The [Recipient]" in t)
      await E("goId('declare')"); await pg.wait_for_timeout(500)
      t = await E("[[...document.querySelectorAll('#view .pubgiven tr')].map(r=>[...r.cells].map(c=>c.textContent)), (document.querySelector('#view .pubgiven .pubchg')||{}).textContent]")
      chk("%d - the Declaration step: one row" % w, t, t == [[["The URL of the Licence Page", "https://flowers.example/aic-dc/"]], "Change in Licence Page"])
      await E("goId('pubpage')"); await pg.wait_for_timeout(400); await pg.locator("#pub-page").fill("www.flowers.example/licence"); await pg.wait_for_timeout(200)
      t = await E("S.decl.entries.published_at"); chk("%d - www kept where it is typed" % w, t, t == {"page": "www.flowers.example/licence", "domain": "www.flowers.example"})
      await E("S.decl.entries.published_at = {page: 'https://flowers.example/aic-dc/'}; remember()"); t = await E("record().published_at"); chk("%d - a licence with the URL alone records its domain" % w, t, t == {"page": "https://flowers.example/aic-dc/", "domain": "flowers.example"})
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r400", "PASS" if ok else "FAIL")
asyncio.run(main())
