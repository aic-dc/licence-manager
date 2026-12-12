import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); draw();}""")
    await pg.wait_for_timeout(700); ok = True; E = pg.evaluate
    shut = "[...document.querySelectorAll('#steps button[data-step]')].filter(b=>b.disabled).map(b=>b.dataset.step).join(' ')"
    s = await E(shut); print("shut at the start:", s); ok &= s == "choose map agree scope notes law declare scan decl publish"
    f0 = await E("document.querySelector('#view .nav .dst').textContent.trim()"); print("foot before typing:", f0)
    await pg.locator("#view [data-k=deliverable] textarea").fill("Flowers in the Box"); await pg.wait_for_timeout(300)
    f1 = await E("document.querySelector('#view .nav .dst').textContent.trim()"); print("foot after typing:", f1); ok &= f1 == "This step looks complete."
    await E("S.decl.entries.deployer.legal_name='Ceres'; S.decl.entries.deployer.legal_form_and_registration='sp. z o.o.'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; goId('rev')"); await pg.wait_for_timeout(500)
    r = await E("[" + shut + ", document.querySelector('#view .nav .dst').textContent.trim()]"); print("all but revenue answered - shut, foot:", r); ok &= r[0].startswith("choose ") and r[1] == "All previous entries are needed before you can go on."
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.locator(".f.yn", has_text="generate revenue").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(400)
    s = await E(shut); print("the band complete, no mark on the Matrix - shut:", s); ok &= s == "map agree scope notes law declare scan decl publish"
    await E("ensureP('S').upstream=true; draw()"); await pg.wait_for_timeout(200)
    s = await E(shut); print("the band complete, one mark - shut:", s); ok &= s in ("scope declare scan decl publish", "declare scan decl publish", "agree scope notes law declare scan decl publish")
    await E("goId('recip')"); await pg.wait_for_timeout(500); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(200)
    n = await E("[...document.querySelectorAll('#view .term')].map(t=>t.dataset.term)"); print("words that carry a card:", n); ok &= "Deliverable" in n and "Deployer" in n
    t = pg.locator("#view .term[data-term=Deployer]:visible").first; await t.hover(); await pg.wait_for_timeout(300)
    c = await E("(()=>{const c=[...document.querySelectorAll('#view .term[data-term=Deployer] .termcard')].find(x=>getComputedStyle(x).display!=='none'); return c ? [...c.children].map(x=>x.textContent) : null})()"); print("the Deployer's card:", c); ok &= c is not None and c[1] == "Ceres, sp. z o.o."
    await pg.locator("#view .term[data-term=Deliverable]:visible").first.hover(); await pg.wait_for_timeout(300)
    c = await E("(()=>{const c=[...document.querySelectorAll('#view .term[data-term=Deliverable] .termcard')].find(x=>getComputedStyle(x).display!=='none'); return c ? c.children[1].textContent : null})()"); print("the Deliverable's card:", c); ok &= c == "Flowers in the Box"
    k = await E("document.querySelectorAll('#view .kicker .term, #view input .term, #view .cl .term').length"); print("none in the title or references:", k); ok &= k == 0
    print("errors:", errs); print("r264", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
