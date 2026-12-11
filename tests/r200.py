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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    r = await pg.evaluate("""(async()=>{const c=document.querySelector('.app>.paintc'), s=getComputedStyle(c), u=s.backgroundImage.slice(5,-2); const im=new Image(); im.src=u; await im.decode(); const cv=document.createElement('canvas'); cv.width=im.width; cv.height=im.height; const x=cv.getContext('2d'); x.drawImage(im,0,0);
      const px=(a,b)=>[...x.getImageData(a,b,1,1).data].slice(0,3); const m=(s.maskImage||s.webkitMaskImage||''), bar=getComputedStyle(document.querySelector('.app>.appbar')).backgroundColor;
      return [im.width, im.height, m.includes('radial-gradient(circle') && (s.maskSize||s.webkitMaskSize||'').startsWith('9px 9px') && parseFloat(s.opacity) < 1 && bar === 'rgba(0, 0, 0, 0)', getComputedStyle(document.querySelector('#paint')).backgroundImage === s.backgroundImage, px(1180,207), px(300,2), px(1099,2)]})()""")
    print("strip size, faint dotted corner seen through the bar, line and corner one image, a grey ring pixel, two pixels of the top line:", r)
    ring = r[4]; assert r[0] == 1400 and r[1] == 640 and r[2] and r[3], r
    assert max(ring) - min(ring) < 40, ring
    print("errors:", errs); assert not errs, errs
    print("r200 PASS")
    await b.close()
asyncio.run(main())
