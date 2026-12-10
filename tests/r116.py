import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false")
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R116'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; for (const l of 'RSOGAV') ensureP(l).core=true; S.deployment.ai_capabilities=[{name:'Scheduler', role:'plans'}]; S.profiles.O={evaluations:[{capability:'Scheduler'}]}; goId('ident')}""")
    await pg.wait_for_timeout(400)
    items=await E("todoItems().filter(x=>canGo(x[0]))")
    landed=0; miss=[]
    for step,what in items:
      await E(f"goId({step!r})"); await pg.wait_for_timeout(120)
      await E(f"landOn({what!r})"); await pg.wait_for_timeout(60)
      ok=await E("!!document.querySelector('.landed')")
      if ok: landed+=1
      else: miss.append(what[:70])
    print("156a landed:", landed, "of", len(items)); [print("   miss:",m) for m in miss[:12]]
    ev=[w for s,w in items if 'Scheduler' in w]; print("scheduler lines:", ev[:3])
    if ev:
      await E("openTodo()"); await pg.wait_for_timeout(200)
      await pg.locator("#todo button.linkish", has_text=ev[0][:30]).first.click(); await pg.wait_for_timeout(400)
      print("156a via panel:", await E("[S.at, document.activeElement && (document.activeElement.closest('.f')||{}).textContent?.slice(0,40), !!document.querySelector('.landed')]"))
    await E("goId('ident')"); await pg.wait_for_timeout(200)
    await pg.locator("aside.corner input[type=file]").set_input_files(_os.path.join(_T, "fixtures", "not-a-pdf.txt")); await pg.wait_for_timeout(400)
    print("156b shortcut:", await E("(document.querySelector('aside.corner.ask .ch')||{}).textContent"))
    await E("dropPending(); goId('scan')"); await pg.wait_for_timeout(300)
    await pg.locator("#view input[type=file]").first.set_input_files(_os.path.join(_T, "fixtures", "not-a-pdf.txt")); await pg.wait_for_timeout(400)
    print("156b scan:", await E("(document.querySelector('#view [role=alert]')||{}).textContent"))
    await E("window.showDirectoryPicker=undefined; HOME=true; store.kind=null; choose(document.getElementById('view'))"); await pg.wait_for_timeout(300)
    print("156c:", await E("[CAN.folder, document.getElementById('view').textContent.includes('This browser cannot keep a folder')]"))
    print(errs); await b.close()
asyncio.run(main())
