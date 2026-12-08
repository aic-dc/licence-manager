import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R167'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; ensureP('S').core=true; S.mode='issued'; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.issued={on:'2026-10-01'}; draw();}""")
    got={}
    for k in ["records","transfer"]:
      await E(f"goId({k!r})"); await pg.wait_for_timeout(200); got[k]=await E("document.querySelector('#view h1').textContent")
    rail=await E("document.body.innerText")
    print("167:", got, "rail has new name:", "Passing the Deployment to another party" in rail)
    ok = got.get("records")=="Keeping the records" and got.get("transfer")=="Passing the Deployment to another party" and "Passing the Deployment on" not in rail
    print("errors:",errs); print("R167","PASS" if ok and not errs else "FAIL")
asyncio.run(main())
