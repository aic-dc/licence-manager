import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
WANT = {"ident": ["Deliverable", "Deliverable"], "deployer": ["Deployer", "Deployer"], "caps": ["AI Capabilities", "AI Capabilities"], "recip": ["Recipients", "Recipients"], "rev": ["Revenue", "Revenue"], "choose": ["Profiles", "Profiles"], "params": ["Parameters", "Parameters"], "map": ["Component Map", "Component Map"], "agree": ["Carrying Documents", "Carrying Documents"],
  "layer-material": ["Material Layer", "Material"], "layer-contribution": ["Contribution Layer", "Contribution"], "layer-information": ["Information Layer", "Information"], "layer-economic": ["Economic Layer", "Economic"], "layer-delivery": ["Delivery Layer", "Delivery"],
  "prep-R": ["The reciprocity record", "Reciprocity record"], "prep-S": ["The sustainability record", "Sustainability record"], "prep-O": ["The Operations Pack", "Operations Pack"], "prep-G": ["The governance record", "Governance record"], "prep-A": ["The access record", "Access record"], "prep-V": ["The remittance record", "Remittance record"],
  "notes": ["Licence Notes", "Licence Notes"], "law": ["Limits set by law and withholdings", "Limits of law"]}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.moneyRevenue=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; ['R','S','O','G','A','V'].forEach(l=>ensureP(l).core=true); draw();}""")
    await pg.wait_for_timeout(800); bad = []
    for k, (title, name) in WANT.items():
      await pg.evaluate(f"goId('{k}')"); await pg.wait_for_timeout(250)
      r = await pg.evaluate("""(()=>{const v=document.getElementById('view'), k=v.querySelector('.kicker'), c=document.querySelector('#steps button[aria-current=step] .t'); return [k && k.textContent.trim(), v.querySelectorAll('h1').length, v.querySelectorAll('.secline').length, !!v.querySelector('p.lead'), c && c.textContent, c && c.getBoundingClientRect().width > 2, k && getComputedStyle(k).color]})()""")
      ok = r[:6] == [title, 0, 0, True, name, False]
      print(k, r, "" if ok else "<- want " + repr([title, name])); ok or bad.append(k)
    old = await pg.evaluate("[atOf('scope-by-scope-layer'), atOf('identify'), atOf('choose-profiles'), atOf('reciprocity'), stepSlug('layer-material')]"); print("old address, new address:", old)
    if old != ["layer-material", "ident", "choose", "prep-R", "material"]: bad.append("address")
    print("errors:", errs); print("r223", "PASS" if not bad and not errs else "FAIL " + str(bad))
    await b.close()
asyncio.run(main())
