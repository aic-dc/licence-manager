import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT465")
CARD = """(w=>{const e=[...document.querySelectorAll('#view .term')].find(x=>x.dataset.term===w); if(!e) return null; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
    await E("ensureP('A').core=true; S.decl.entries.deployer=Object.assign(S.decl.entries.deployer||{}, {legal_name:'Ceres Ltd', legal_form_and_registration:'a company, no. 123'}); remember()")
    bad = []; dep = []
    for sid in await E("steps().map(x=>x.id)"):
      await E("goId('%s')" % sid); await pg.wait_for_timeout(250)
      t = await E("[document.querySelectorAll('.termdef').length, [...document.querySelectorAll('[title]')].filter(x=>x.title==='What this means').length, document.body.innerText.includes('What this means'), [...document.querySelectorAll('#view .term')].map(x=>x.dataset.term).filter(x=>!['Deliverable','Deployer'].includes(x))]")
      if t[0] or t[1] or t[2] or t[3]: bad.append([sid, t])
      if await E("!!document.querySelector('#view .term[data-term=Deployer]')"): dep.append(sid)
    chk("every step: no .termdef, nothing reading What this means, no highlight but Deliverable and Deployer", bad, not bad)
    t = await E("typeof TERMS === 'undefined' && typeof glossTerms === 'undefined'"); chk("the glossary is gone", t, t)
    await E("goId('agree')"); await pg.wait_for_timeout(600)
    t = await E("[[...document.querySelectorAll('#view .lead .term')].map(x=>x.dataset.term), (cdPick(0), 1)]"); await pg.wait_for_timeout(500)
    t2 = await E("[...document.querySelectorAll('#view .cdopen .cdacc .term, #view .cdopen .cdq .term')].map(x=>x.dataset.term)")
    acc = await E("(()=>{const l=[...document.querySelectorAll('#view .cdopen label')].find(x=>/Open Envelope/.test(x.textContent)); return l ? [l.querySelectorAll('.term').length, l.textContent.replace(/\\s+/g,' ').trim()] : null})()")
    chk("Carrying the Licence: the lead highlights only the Deliverable; the Access question carries no highlight", [t[0], acc], t[0] == ["Deliverable"] and acc and acc[0] == 0 and acc[1].startswith("Does this agreement set the terms of uptake within the Open Envelope?"))
    await E("cdClose(); goId('map')"); await pg.wait_for_timeout(600)
    t = await E("[...document.querySelectorAll('#view .lead .term')].map(x=>x.dataset.term)"); chk("Component Map: the lead highlights only the Deliverable", t, t == ["Deliverable"])
    x, y = await E(CARD + "('Deliverable')"); await pg.mouse.move(x, y); await pg.wait_for_timeout(500)
    t = await E("[...document.querySelector('#view .term:hover .termcard').children].map(x=>x.textContent)"); chk("hovering Deliverable: The Deliverable and Moon Box, nothing more", t, t == ["The Deliverable", "Moon Box"])
    if SHOT: await pg.screenshot(path=SHOT + "/465 - built, Deliverable, 1440.png")
    await pg.mouse.move(2, 2); chk("a step with a Deployer highlight", dep[:1], dep)
    await E("goId('%s')" % dep[0]); await pg.wait_for_timeout(600); r = await E(CARD + "('Deployer')")
    if r:
      await pg.mouse.move(*r); await pg.wait_for_timeout(500)
      t = await E("(()=>{const e=document.querySelector('#view .term[data-term=Deployer]'); e.dispatchEvent(new MouseEvent('mouseover',{bubbles:true})); return [...e.querySelector('.termcard').children].map(x=>x.textContent)})()"); chk("hovering Deployer: The Deployer and the Deployer's name alone", t, t == ["The Deployer", "Ceres Ltd"])
      if SHOT: await pg.screenshot(path=SHOT + "/465 - built, Deployer, 1440.png")
    await pg.mouse.move(2, 2); await E("goId('agree')"); await pg.wait_for_timeout(600); await E("cdPick(0)"); await pg.wait_for_timeout(500)
    x, y = await E("(()=>{const e=[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent==='reference'); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()")
    await pg.mouse.move(x, y); await pg.wait_for_timeout(800)
    t = await E("cdPan"); chk("hovering reference still opens its panel", t, t == "cdrefp")
    print("errors:", errs); ok &= not errs
    print("r465", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
