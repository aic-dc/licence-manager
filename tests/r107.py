import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP="""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('PG'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Fresh cut flowers'; S.decl.entries.deployer={legal_name:'Bloom B.V.', legal_form_and_registration:'besloten vennootschap'}; S.decl.entries.published_at={domain:'bloom.example', page:'https://bloom.example/aic-dc/flowers/'}; S.supplied=true; S.moneyRevenue=true; ['R','V','O','S'].forEach(l=>ensureP(l).core=true); S.decl.entries.profiles.R.parameter_values={'the remuneration rate':'5 per cent'}; S.decl.entries.profiles.V.parameter_values={'the remittance rate':'7 per cent','the Selected Area':'Siaya County, Kenya'}; S.decl.entries.profiles.S.parameter_values={'the regeneration rate for climate change':'10 per cent'}; S.deployment.address_for_notices='licence@bloom.example'; S.mode='issued'; S.decl.signed={date:'2026-03-01',place:'Amsterdam',signatories:[{as:'signatory',name:'A. Example'}]}; S.published='2026-03-02'; S.issued={on:'2026-03-02'}; S.deployment.declarations=[{signed:'2026-03-01',published:'2026-03-02'}]; goId('page')}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E(SETUP); await pg.wait_for_timeout(400)
    html=await E("pageHTML(record(), S.look||{}, '')")
    print("120 heads:", await E("(()=>{const F=pageFront(record()); return ['R','S','O','V'].map(F.head)})()"))
    print("120 state:", await E("pageFront(record()).state"), "| folds:", html.count('details class="fold"'), "| meta:", 'name="description"' in html, 'application/ld+json' in html, "| no ripples:", 'ripart' not in html and 'RIPPLES' not in html)
    print("121 card:", await E("document.body.innerText.includes('Three ways onto your website')"), await E("document.body.innerText.includes('Not for display to consumers')"))
    frag=await E("fragmentHTML()"); print("121 frag:", frag.startswith('<!--'), '.aicdc-lp .w' in frag or '.aicdc-lp .w{' in frag, 'href="https://bloom.example/aic-dc/flowers/declaration-signed.pdf"' in frag, '<html' not in frag)
    chip=await E("chipHTML()"); print("121 chip text-only:", 'class="aicdc-m"' not in chip)
    await E("S.events=[{id:'s1',kind:'suspension',date:'2026-11-01'}]")
    print("120 state susp:", await E("pageFront(record()).state"))
    print(errs); await b.close()
asyncio.run(main())
