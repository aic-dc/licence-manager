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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R168'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; for (const l of ['R','G','V']) ensureP(l).core=true; S.mode='issued'; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.issued={on:'2026-10-01'}; draw();}""")
    T={}
    for k in ["records","assure","change"]:
      await E(f"goId({k!r})"); await pg.wait_for_timeout(250); T[k]=await E("document.getElementById('view').innerText")
    want={"records":["Update the records when something changes"],
          "assure":["Each year, the records of the Deployment and each Profile's records are assured.","Standard, 6.4 and Chapter 7","Where you use the marks of yourself, name the Deployment and give the address of its licence page (UT.1.3)."],
          "change":["The re-issue the record calls for","A strengthening the Governance Body resolves is a re-issue (G.4.3)","is no re-issue: each is a change to the records"]}
    ok=True
    vn=await E("SMALL.V.note"); print("169 (a):", vn)
    if not vn.endswith("the Deployer's revenue did not exceed SDR 10 million in its last financial year."): ok=False
    for k,ws in want.items():
      for w in ws:
        if w not in T[k]: print("MISSING", k, "|", w); ok=False
    for bad in ["Update the record when","each Profile's records are assured. Say" if False else "Each year, each Profile's","marks of the Deployer only","Re-issues the record calls for","for the year did not exceed SDR 10"]:
      if any(bad in t for t in T.values()): print("LEFT", bad); ok=False
    print("errors:",errs); print("R168","PASS" if ok and not errs else "FAIL")
asyncio.run(main())
