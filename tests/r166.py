import asyncio, base64, io, re, zipfile
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate; ok=True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R166'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; ensureP('S').core=true; ensureP('O').upstream=true;}""")
    x=await E("""(async()=>{ const u=declDocx(prune(S.decl.entries)); const a=new Uint8Array(await new Blob([u]).arrayBuffer()); let s=''; for(let i=0;i<a.length;i+=8192) s+=String.fromCharCode(...a.subarray(i,i+8192)); return btoa(s)})()""")
    t=re.sub(r'<[^>]+>','',zipfile.ZipFile(io.BytesIO(base64.b64decode(x))).read('word/document.xml').decode())
    inact=[n for n in ["Reciprocity","Governance","Access","Value"] if (n+" - inactive") in t]
    print("166 (a) inactive:", inact, "not adopted left:", "not adopted" in t, "S held, O required shown plain:", "Sustainability - inactive" not in t and "Openness - inactive" not in t)
    ok = ok and len(inact)==4 and "not adopted" not in t and "Sustainability - inactive" not in t and "Openness - inactive" not in t
    r=await E("record().schema"); print("166 (b) record:", r); ok = ok and r.endswith("/aic-dc-licence-record.schema.json")
    print("errors:",errs); print("R166","PASS" if ok and not errs else "FAIL")
asyncio.run(main())
