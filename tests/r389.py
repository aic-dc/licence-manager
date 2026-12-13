import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R389'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os
SHOT = os.environ.get("SHOT389")
AGR = "[{form:'Terms of service', dealing:'To consumers, on the website', refers_to_licence:true}, {form:'Enterprise agreement', dealing:'To businesses', refers_to_licence:true}, {form:'Reseller agreement', dealing:'To resellers', refers_to_licence:true}]"
PREP = "ensureP('A').core=true; S.supplied=true; S.decl.entries.published_at={domain:'flowers.example', page:'https://flowers.example/aic-dc/flowers'}; S.deployment.supply_agreements=" + AGR + "; remember(); goId('agree')"
ITEMS = "[...document.querySelectorAll('#view .item')].filter(x=>x.querySelector('.accq')||/agreement|Terms of service/.test(x.textContent))"
QS = "(()=>{const its=[...document.querySelectorAll('#view .item')]; return its.map(x=>{const q=x.querySelector('.accq'); return q ? [...q.querySelectorAll('.f.yn label')].map(l=>l.childNodes[0].textContent.trim()) : null})})()"
Q1 = "Does a Person take the Deliverable up under it free, within the Open Envelope?"
Q2 = "Do its terms narrow nothing Access commits, and are they the terms common to every Recipient, save the one requiring payment?"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(600); E = pg.evaluate
      await E(PREP); await pg.wait_for_timeout(500)
      code = await E("stateOf(S).code")
      want = "This agreement incorporates by reference the AIC-DC licence issued by Orbit Works for its Deployment Moon Box, Licence Code %s, with its Licence Matrix, in its current version, published at https://flowers.example/aic-dc/flowers. The [Recipient] takes up the Deliverable as a Recipient under that licence and accepts the rights it confers on Recipients, including the right to enforce it against Orbit Works." % code
      t = await E("[document.querySelector('#view .refcard .reftxt').textContent, document.querySelectorAll('#view .refcard .refph').length]")
      chk("%d - the reference card: the agreed clause, filled; [Recipient] marked" % w, t, t[0] == want and t[1] == 1)
      await E("navigator.clipboard.writeText=async x=>{window._copied=x}; 0"); await pg.locator("#view .refcard button", has_text="Copy").click(); await pg.wait_for_timeout(100)
      t = await E("window._copied"); chk("%d - Copy copies it" % w, t == want, t == want)
      await E("ensureP('R').downstream=true; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E("[document.querySelector('#view .refcard .reftxt').textContent, document.querySelectorAll('#view .refcard .refph').length]")
      chk("%d - a Profile bound Downstream: its term added" % w, t, t[0].endswith(" The [Recipient] holds Reciprocity as its own Commitment; failing to do so is a breach of this agreement.") and t[1] == 2)
      if SHOT: await pg.locator("#view .refcard").screenshot(path=SHOT + "/389 - built, the reference, %d.png" % w)
      seen = []
      for st in ("choose", "agree", "map", "publish", "declare"):
        await E("goId('%s')" % st); await pg.wait_for_timeout(300); seen.append(await E("/Deployment Code/.test(document.body.innerText)"))
      chk("%d - no visible Deployment Code on the Profiles, Carrying Documents, map, declaring and publishing steps" % w, seen, not any(seen))
      t = await E("document.querySelector('#view .mxck') ? document.querySelector('#view .mxck').textContent : null"); await E("goId('choose')"); await pg.wait_for_timeout(300)
      t = await E("document.querySelector('#view .mxck') && document.querySelector('#view .mxck').textContent"); chk("%d - the Matrix's code reads Licence Code" % w, t, t == "Licence Code")
      await E("goId('agree')"); await pg.wait_for_timeout(400)
      await E("document.querySelectorAll('#view .item.shut').forEach(x=>x.classList.remove('shut'))")
      t = await E(QS); chk("%d - Access: each of the three documents asks the first question only" % w, t, t == [[Q1], [Q1], [Q1]])
      t = await E("document.querySelectorAll('#view .ftcard, #view select').length"); chk("%d - the single-agreement card is gone" % w, t, t == 0)
      t = await E("[stepDone('agree'), allMissing().filter(x=>x[0]==='agree'&&/^Access/.test(x[1])).length]"); chk("%d - unanswered: the step not done, three items to answer" % w, t, t == [False, 3])
      async def ans(i, q, yes):
        await E("(()=>{const it=[...document.querySelectorAll('#view .item')][%d]; it.classList.remove('shut'); const f=it.querySelectorAll('.accq .f.yn')[%d]; [...f.querySelectorAll('.seg button')].find(b=>b.textContent.trim()==='%s').click()})()" % (i, q, "yes" if yes else "no")); await pg.wait_for_timeout(250)
        await E("document.querySelectorAll('#view .item.shut').forEach(x=>x.classList.remove('shut'))")
      await ans(0, 0, True)
      t = await E(QS); chk("%d - yes to the first: the second appears on that document alone" % w, t, t == [[Q1, Q2], [Q1], [Q1]])
      await ans(0, 1, False)
      t = await E("[stepBlocked('agree'), !!document.querySelector('#steps li.blocked button[data-step=agree]'), (document.querySelector('#view .item .accbad')||{}).textContent]")
      chk("%d - no to the second: the step blocked, its line with the citations" % w, t, t[0] and t[1] and t[2] and "A.2.6, A.2.7" in t[2])
      if SHOT: await pg.locator("#view .item").first.screenshot(path=SHOT + "/389 - built, Access blocked, %d.png" % w)
      await ans(0, 1, True); await ans(1, 0, False); await ans(2, 0, True); await ans(2, 1, True)
      t = await E("[stepBlocked('agree'), stepDone('agree'), allMissing().filter(x=>x[0]==='agree').length, !!document.querySelector('#view .accbad')]")
      chk("%d - all answered, every yes conforming: not blocked, done, nothing missing" % w, t, t == [False, True, 0, False])
      if SHOT: await pg.locator("#view .item").first.screenshot(path=SHOT + "/389 - built, Access answered, %d.png" % w)
      t = await E("[JSON.stringify(record()).includes('_access'), (record().deployment||record()).supply_agreements ? true : JSON.stringify(record()).includes('Terms of service'), S.deployment.supply_agreements.map(a=>a._access)]")
      chk("%d - the published record carries none of these answers; the tool keeps them" % w, t, t[0] is False and t[1] and t[2] == [{"free": True, "terms": True}, {"free": False}, {"free": True, "terms": True}])
      await E("S.decl.entries.profiles.A.core=false; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("[document.querySelectorAll('#view .accq').length, allMissing().filter(x=>/^Access/.test(x[1])).length]"); chk("%d - without Access: neither question" % w, t, t == [0, 0])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r389", "PASS" if ok else "FAIL")
asyncio.run(main())
