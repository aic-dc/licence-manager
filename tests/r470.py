import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425, r451, r461
ZI = """(sel=>{let e=document.querySelector(sel); while(e&&e!==document.body){const c=getComputedStyle(e); if(c.zIndex!=='auto'&&c.position!=='static') return +c.zIndex; e=e.parentElement;} return 0})"""
DROP = """(sel=>{const b=document.querySelector(sel), dt=new DataTransfer(); dt.items.add(new File(['AI Capability,Its role in the Deployment\\nVector Store,Finds the documents\\n'], 'x.csv', {type:'text/csv'})); ['dragenter','dragover','drop'].forEach(t=>b.dispatchEvent(new DragEvent(t, {bubbles:true, cancelable:true, dataTransfer:dt})));})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("ensureP('A').core=true; cdAgs()[1].dealing='Moon Box for the Deliverable of the Deployer'; remember(); goId('agree')"); await pg.wait_for_timeout(600)
      await E("cdPick(1)"); await pg.wait_for_timeout(700); await E("cdPanSet('cdrefp')"); await pg.wait_for_timeout(400)
      t = [await E(ZI + "('#cdrefp')"), await E(ZI + "('#cdnotp')"), await E(ZI + "('#view .cdveil')")]
      chk("%d - the reference panel open over the veil, the notice panel under it (470.1)" % w, t, t[0] > t[2] and t[1] < t[2])
      t = await E("[...document.querySelectorAll('#view .term')].filter(x=>x.closest('.cdopen textarea, .cdopen input') || /for the Deliverable of the Deployer/.test(x.parentElement.textContent)).length")
      chk("%d - a dealing typed for the Deliverable of the Deployer carries no highlight (470.3)" % w, t, t == 0)
      await pg.close()
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("S.decl.entries.deployer.legal_name='Ceres Ltd'; S.decl.entries.deployer.legal_form_and_registration='a company'; S.cmView='list'; S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{}]}]; remember(); goId('map')"); await pg.wait_for_timeout(600)
    t = await E("""(()=>{const b=document.querySelector('#view .stladdrow .cdadd'), dt=new DataTransfer(); dt.items.add(new File(['a'], 'x.csv', {type:'text/csv'})); b.dispatchEvent(new DragEvent('dragover', {bubbles:true, cancelable:true, dataTransfer:dt})); const c=getComputedStyle(b); const o=[c.borderTopStyle, c.borderTopWidth]; b.dispatchEvent(new DragEvent('dragleave', {bubbles:true, cancelable:true, dataTransfer:dt, relatedTarget:document.body})); return o})()""")
    chk("a file dragged over an add box: a solid 2px frame (470.2)", t, t == ["solid", "2px"])
    await E(DROP + "('#view .stladdrow')"); await pg.wait_for_timeout(900)
    t = await E("[S.cmView, !!document.querySelector('#view .cmlist'), !!document.querySelector('#view .cmlpanel .cmsheet, #view .cmlpanel.cmlsheet'), !!document.querySelector('#view .cmlveil'), (document.querySelector('#view .cmlpanel')||{}).textContent||'']")
    chk("a sheet dropped on the Component Map's List: its preview over the List, the List behind (470.4)", [t[0], t[1], t[2], t[3], t[4][:80]], t[0] == "list" and t[1] and t[2] and t[3] and "x.csv" in t[4])
    await E("shClose()"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const e=document.querySelector('#view .term[data-term=Deployer]'); if(!e){goId('deployer');} return 1})()"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const e=document.querySelector('#view .term[data-term=Deployer]'); if(!e) return null; e.dispatchEvent(new MouseEvent('mouseover',{bubbles:true})); return [...e.querySelector('.termcard').children].map(x=>x.textContent)})()")
    chk("the Deployer card: the name alone (470.3)", t, t == ["The Deployer", "Ceres Ltd"])
    await E("goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const b=document.querySelector('#view .dnopen button.dnag'); return b && [b.getAttribute('role'), !!b.closest('.cdkdd'), !document.querySelector('#view .dnopen select.dnag')]})()")
    chk("the Operator's agreement: the Manager's own dropdown, no browser select (470.5)", t, t == ["combobox", True, True])
    await pg.locator("#view .dnopen button.dnag").focus(); await pg.keyboard.press("ArrowDown"); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view .dnopen .cdklist [role=option]')].map(x=>x.textContent)"); chk("ArrowDown opens it: the agreements, then + Add an agreement", t, t and t[-1] == "+ Add an agreement" and len(t) == 3)
    await pg.keyboard.press("End"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(400)
    t = await E("!!document.activeElement && document.activeElement.classList.contains('dnagnew')"); chk("End and Enter: the name field in place, focused (469)", t, t)
    await pg.keyboard.type("Partner terms"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(500)
    t = await E("[document.querySelector('#view .dnopen button.dnag .v').textContent, cdAgs().at(-1).form, document.activeElement.classList.contains('dnsig')]"); chk("Enter: Partner terms created and chosen, focus on the date", t, t == ["Partner terms", "Partner terms", True])
    await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .cdklist [role=option]").first.click(); await pg.wait_for_timeout(400)
    t = await E("[document.querySelector('#view .dnopen button.dnag .v').textContent, !document.querySelector('#view .dnopen .cdklist')]"); chk("a click chooses an agreement and closes the list", t, t[1] and t[0] != "Partner terms")
    print("errors:", errs); ok &= not errs
    print("r470", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
