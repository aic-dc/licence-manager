import asyncio, base64, io, re, zipfile, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate; ok=True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R173'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; ensureP('R').core=true; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.mode='issued'; S.issued={on:'2026-10-01'};}""")
    page=await E("pageHTML(record(), S.look||{}, null)"); nota=await E("notationHTML(REL.universal_terms)")
    for nm,h in [("licence page",page),("notation page",nota)]:
      mx=re.search(r'<div class="matrix"[^>]*>(.*?)</div>',h,re.S)
      lab=bool(mx) and bool(re.search(r'Up&shy;stream|>Core<|Down&shy;stream',mx.group(1)))
      aria=bool(re.search(r'<div class="matrix" role="img" aria-label="[^"]+"',h))
      print("173", nm, "labels in grid:", lab, "| screen-reader reading:", aria); ok = ok and not lab and aria
    ok = ok and "filled circle marks where a profile binds" in page.lower()
    t=json.load(open(_os.path.join(_T, "..", "src", "forms", "aic-dc-licence-record.schema.json")))["title"]; print("174:", t); ok = ok and t=="AIC-DC - the machine-readable version of one licence page"
    x=await E("""(async()=>{ const u=declDocx(null); const a=new Uint8Array(await new Blob([u]).arrayBuffer()); let s=''; for(let i=0;i<a.length;i+=8192) s+=String.fromCharCode(...a.subarray(i,i+8192)); return btoa(s)})()""")
    d=zipfile.ZipFile(io.BytesIO(base64.b64decode(x))).read('word/document.xml').decode()
    print("175, 247:", "Legal form of the Deployer, and registration number where it has one" in d, "old gone:", "Legal form and registration number" not in d and "Legal form, and registration" not in d)
    ok = ok and "Legal form of the Deployer, and registration number where it has one" in d and "Legal form and registration number" not in d and "Legal form, and registration" not in d
    print("errors:",errs); print("R173","PASS" if ok and not errs else "FAIL")
asyncio.run(main())
