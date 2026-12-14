import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":1300}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); const e=S.decl.entries; e.deliverable='Flowers in the Box'; e.deployer.legal_name='Ceres'; e.deployer.legal_form_and_registration='sp. z o.o.'; S.aiAtWork=true; S.hasUp=true; S.delivIsAI=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; goId('caps');}""")
    await pg.wait_for_timeout(800); ok = True; E = pg.evaluate; OPEN = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"
    await E(OPEN); await pg.wait_for_timeout(200)
    r = await E("""[[...document.querySelectorAll('#view details.sec .ti')].map(x=>x.textContent), (()=>{const f=[...document.querySelectorAll('#view .f.yn')].find(f=>/external to the/.test(f.textContent)); return [f.querySelector('label').textContent.replace(/UT\\.2\\.16$/,'').trim(), f.querySelector('.help').textContent]})()]""")
    print("AI Capabilities' boxes; the supplier question and help:", r)
    ok &= r[0] == ["AI Capability", "External Supplier", "The Deliverable as an AI Capability"] and r[1][0] == "Is at least one of these AI Capabilities supplied by a party external to the Deployer?" and r[1][1] == "Answer yes where at least one is supplied from outside the Deployer, even by a Related Party. Each such supplier is an Upstream Supplier in the Standard's sense."
    await E("goId('recip')"); await pg.wait_for_timeout(600)
    r = await E("(()=>{const d=document.querySelector('#view details.sec[data-mk$=\"/buildon\"]'); return [d.open, d.classList.contains('na'), d.querySelector('summary .st').textContent, getComputedStyle(d).backgroundColor]})()"); print("Building on it on arrival - open, greyed, its tag, its ground:", r)
    ok &= r[:3] == [False, True, "Does not apply"] and r[3] != "rgb(255, 255, 255)"
    await pg.click("#view details.sec[data-mk$='/buildon'] > summary"); await pg.wait_for_timeout(250)
    r = await E("(()=>{const d=document.querySelector('#view details.sec[data-mk$=\"/buildon\"]'), bs=[...d.querySelectorAll('.seg>button:not(.segclr)')]; return [d.open, bs.map(b=>b.getAttribute('aria-pressed')+(b.disabled?'/off':'')).join(' '), d.querySelector('p.conseq').textContent, S.buildOn, hasDown()]})()"); print("opened - the buttons, the line, the answer kept, downstream:", r)
    ok &= r[0] and r[1] == "false/off false/off" and r[2].startswith("Closed by your answer under AI Capabilities") and r[3] is True and r[4] is False
    m = await E("(()=>{const h=document.querySelector('#view details.sec[data-mk$=\"/supply\"] .help'), c=document.querySelector('#view details.sec[data-mk$=\"/buildon\"] p.conseq'); return [h.getBoundingClientRect().width <= parseFloat(getComputedStyle(h).fontSize)*100*0.62+4, getComputedStyle(c).fontSize, getComputedStyle(c).marginTop]})()"); print("help held short, teaching line size and place:", m); ok &= m[0] and m[1] == "14px" and float(m[2].replace('px','')) >= 30
    await pg.click("#view details.sec[data-mk$='/buildon'] p.conseq button.lk"); await pg.wait_for_timeout(700)
    r = await E("[S.at, document.querySelector('#view details.sec[data-mk$=\"/asai\"]').open]"); print("the link goes to:", r); ok &= r == ["caps", True]
    await E(OPEN); await pg.locator(".f.yn", has_text="itself an AI Capability").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(300)
    await E("goId('recip')"); await pg.wait_for_timeout(600); await E(OPEN)
    r = await E("(()=>{const d=document.querySelector('#view details.sec[data-mk$=\"/buildon\"]'); return [d.classList.contains('na'), d.querySelector('summary .st').textContent, d.querySelector('.seg>button[aria-pressed=true]').textContent, hasDown()]})()"); print("opened again by yes - greyed, tag, the kept answer, downstream:", r); ok &= r == [False, "Done", "yes", True]
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(300)
    z = await E("[+getComputedStyle(document.querySelector('.app>#lichead')).zIndex, +getComputedStyle(document.querySelector('.app>svg.hereline')).zIndex]"); print("menu open - the head above the red line:", z); ok &= z[0] > z[1]
    print("errors:", errs); print("r274", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
