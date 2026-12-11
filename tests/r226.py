import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); goId('caps');}""")
    await pg.wait_for_timeout(800); ok = True
    OPEN = "[...document.querySelectorAll('#view details.sec')].map(d=>d.open)"
    a = await pg.evaluate(OPEN); print("on arriving at AI Capabilities:", a); ok &= a == [False, False, False]
    await pg.click("#view details.sec >> nth=0 >> summary"); await pg.wait_for_timeout(200)
    await pg.click("#view details.sec >> nth=0 >> .seg button:has-text('yes')"); await pg.wait_for_timeout(200); await pg.evaluate("draw()"); await pg.wait_for_timeout(300)
    a = await pg.evaluate(OPEN); print("opened, answered, redrawn:", a); ok &= a == [True, False, False]
    st = await pg.evaluate("(()=>{const d=[...document.querySelectorAll('#view details.sec')], c=x=>getComputedStyle(x); return [c(d[0]).borderLeftWidth, c(d[0]).borderLeftColor, c(d[1]).borderLeftColor, c(d[1]).borderTopColor, c(d[0].querySelector('summary')).borderBottomStyle]})()")
    print("spine, open colour, shut colour, frame, hairline:", st); ok &= st == ["4px", "rgb(24, 95, 165)", "rgb(183, 204, 226)", "rgb(195, 205, 215)", "solid"]
    await pg.evaluate("goId('agree')"); await pg.wait_for_timeout(300); await pg.evaluate("goId('caps')"); await pg.wait_for_timeout(400)
    a = await pg.evaluate(OPEN); print("back at AI Capabilities:", a); ok &= a == [False, False, False]
    W = "(()=>{const out={}; let cur=null; [...document.getElementById('steps').children].forEach(li=>{ if(li.classList.contains('grp')){cur=li.firstChild.textContent.trim(); out[cur]=[];} else if(li.querySelector('button[data-step]')&&cur) out[cur].push(li.querySelector('.n').getBoundingClientRect()); }); const w={}; for (const k in out) w[k]=[Math.round(out[k][out[k].length-1].right-out[k][0].left), out[k].length]; return w})()"
    w0 = await pg.evaluate(W); print("before any Profile:", w0); u0 = [(x + 12) / max(1, k / 2) for x, k in w0.values()]; ok &= list(w0) == ["Deployment", "Licence", "Value Chain", "Scope Layers", "Records", "Issue"] and max(u0) / min(u0) < 1.06
    await pg.evaluate("['S','O','G','A'].forEach(l=>ensureP(l).core=true); draw();"); await pg.wait_for_timeout(500)
    w1 = await pg.evaluate(W); r = (w1["Records"][0] + 12) / (w1["Licence"][0] + 12); print("with four Profiles:", w1, round(r, 2)); ok &= abs(r - 3) < 0.3
    print("errors:", errs); print("r226", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
