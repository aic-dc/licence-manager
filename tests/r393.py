import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT393")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R383'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; caps.forEach(c=>{ if (c.supplier) c.supplier.ut74={R:true}; }); remember(); gateMoved(); goId('map');}"""
def full(): return {l: {"upstream": True, "core": True, "downstream": True} for l in "RSOGAV"}
def caps393():
  A = lambda: {"name": "Anthropic", "has_own_licence": True, "hand_matrix": {"G": {"core": True}}}
  return [
    {"name": "Moon Box", "part": "The Deliverable of this Deployment", "supplied": True, "supplier": {"name": "Anthropic", "has_own_licence": False}},
    {"name": "Sun Box", "part": "", "supplied": True, "supplier": A()},
    {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": {"name": "Capgemini"}},
    {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": {"name": "OpenAI", "has_own_licence": True, "hand_matrix": full()}},
    {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False}]

MARKS = "Object.fromEntries([...document.querySelectorAll('#view .cmd .cmst[data-mk]')].map(e=>{const b=e.closest('.cmcap, .cmsup'); const n=b.querySelector('.nm'); return [(n&&(n.value||n.textContent)||'').trim(), e.textContent]}))"
FOOT = "(document.querySelector('#view .nav.dock .dst')||{}).textContent"
OVER = r"""(()=>{const bad=[]; document.querySelectorAll('#view .cmd .cmst[data-mk]').forEach(m=>{const R=m.getBoundingClientRect(), b=m.closest('.cmcap, .cmsup'), hit=r=>r.width>0&&r.height>0&&r.left<R.right-.5&&r.right>R.left+.5&&r.top<R.bottom-.5&&r.bottom>R.top+.5;
  const w=document.createTreeWalker(b, NodeFilter.SHOW_TEXT); let t; while((t=w.nextNode())){ if (m.contains(t) || !t.nodeValue.trim()) continue; const rg=document.createRange(); rg.selectNodeContents(t); [...rg.getClientRects()].forEach(r=>{ if (hit(r)) bad.push((b.querySelector('.nm')||{}).textContent+': text '+t.nodeValue.trim().slice(0,20)); }); }
  b.querySelectorAll('.nmx, .cmspine, input, textarea').forEach(x=>{ if (hit(x.getBoundingClientRect())) bad.push((b.querySelector('.nm')||{}).textContent+': '+x.className); });
  if (R.right > b.getBoundingClientRect().right - 2 || R.top < b.getBoundingClientRect().top + 4) bad.push('outside '+(b.querySelector('.nm')||{}).textContent); }); return bad})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 960, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP.replace("'R383'", "'R393'"), caps393()); await pg.wait_for_timeout(1200); E = pg.evaluate
      t = await E(FOOT); chk("%d - the foot" % w, t, t == "5 entries are still needed here. You can go on and come back.")
      t = await E(MARKS); chk("%d - To do on Anthropic, Capgemini, OpenAI, Sun Box and Control Plane; Done on Moon Box, Chat GPT and Trash Sorter" % w, t, t == {"Anthropic": "To do", "Capgemini": "To do", "OpenAI": "To do", "Sun Box": "To do", "Control Plane": "To do", "Moon Box": "Done", "Chat GPT": "Done", "Trash Sorter": "Done"})
      t = await E("[...document.querySelectorAll('#view .cmd .cmst')].map(e=>[e.className, getComputedStyle(e).backgroundColor]).filter((x,i,a)=>a.findIndex(y=>y[0]===x[0])===i)")
      chk("%d - the Parameters pills" % w, t, sorted(t) == sorted([["st cmst missing", "rgb(251, 240, 222)"], ["st cmst filled", "rgb(236, 238, 241)"]]))
      t = await E("(()=>{const m=document.querySelector('#view .cmd .cmsup .cmst'), b=m.closest('.cmsup'); return Math.round(m.getBoundingClientRect().top - b.getBoundingClientRect().top)})()")
      chk("%d - 8 px from the box's top" % w, t, 7 <= t <= 9)
      t = await E(OVER); chk("%d - no mark overlaps text or a Matrix, each inside its box" % w, t, t == [])
      t = await E("(()=>{const m=document.querySelector('#view .cmcap.dsup .cmst'); return m && !!m.closest('.cmhalf')})()"); chk("%d - the Deliverable's mark on its supplied half" % w, t, t)
      t = await E("/Still to answer/.test(document.body.innerText)"); chk("%d - no text reads Still to answer" % w, t, t is False)
      if SHOT and w != 960: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/393 - built, %d.png" % w, full_page=False)
      await E("capPick(1)"); await pg.wait_for_timeout(700)
      t = await E("(()=>{const m=document.querySelector('#view .cmopen .cmohead .cmst'), c=document.querySelector('#view .cmopen .cmohead .cmclose'); return m ? [m.textContent, m.getBoundingClientRect().right <= c.getBoundingClientRect().left] : null})()")
      chk("%d - the open card's head: its mark left of Close" % w, t, t == ["To do", True])
      await E("window._map=document.querySelector('#view .cmd'); 0")
      await pg.locator("#view .cmopen .cmohead .cmhf.pt").fill("Lights the yard"); await pg.wait_for_timeout(300)
      t = await E("[document.querySelector('#view .cmopen .cmohead .cmst').textContent, document.querySelector('#view .cmd')===window._map]"); t2 = await E(FOOT)
      chk("%d - Sun Box's role answered: its mark Done, the foot 4 entries, without redrawing the map" % w, [t, t2], t == ["Done", True] and t2 == "4 entries are still needed here. You can go on and come back.")
      await E("capClose()"); await pg.wait_for_timeout(600)
      await E("supPick('anthropic')"); await pg.wait_for_timeout(700)
      t = await E("(()=>{const m=document.querySelector('#view .cmsupopen .cmsohead .cmst'), c=document.querySelector('#view .cmsupopen .cmsohead .cmclose'); return m ? [m.textContent, m.getBoundingClientRect().right <= c.getBoundingClientRect().left] : null})()")
      chk("%d - the open Supplier's head: its mark left of Close" % w, t, t == ["To do", True])
      await pg.locator("#view .cmsupopen .cmsoq").get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(400)
      t = await E("[(document.querySelector('#view .cmsupopen .cmst')||document.querySelector('#view .cmsup[data-sup=\"anthropic\"] .cmst')).textContent]"); chk("%d - its answer given: Done" % w, t, t == ["Done"])
      await E("supClose()"); await pg.wait_for_timeout(600)
      await E("capsOf().forEach(c=>{ if (c.supplier) { c.supplier.related_party=false; if (c.supplier.has_own_licence===undefined) c.supplier.has_own_licence=false; } }); remember(); draw()"); await pg.wait_for_timeout(500)
      t = [await E(FOOT), await E("[...document.querySelectorAll('#view .cmd .cmst')].every(e=>e.textContent==='Done')")]
      chk("%d - all answered: This step looks complete, every box Done" % w, t, t == ["This step looks complete.", True])
      await E("const c=capsOf(); for (let n=0;n<3;n++) c.push({name:'Star '+(n+1), part:'', supplied:true, supplier:{name:'Anthropic', related_party:false, has_own_licence:false}}); remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E("(()=>{const b=document.querySelector('#view .lbox[data-lb=\"map\"]'); if (!b) return null; const l=[...b.querySelectorAll('.lbl')].find(x=>x.textContent.includes('Star 1')); return [b.querySelector('.lbtodo') ? b.querySelector('.lbtodo').textContent : null, l ? l.querySelector('.cmst').textContent : null]})()"); chk("%d - six or more: the list shows To do on the lines that are and in its head" % w, t, t is not None and t[1] == "To do" and (t[0] or "").endswith("to do"))
      t = await E(OVER); chk("%d - the fold's mark clear of its text" % w, t, t == [])
      await pg.close()
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP.replace("'R383'", "'R393r'"), caps393()); await pg.wait_for_timeout(900)
    t = await pg.evaluate(MARKS); chk("reduced motion - the marks show as here", t, t.get("Sun Box") == "To do" and t.get("Chat GPT") == "Done"); await pg.close()
    print("errors:", errs); ok &= not errs
    print("r393", "PASS" if ok else "FAIL")
asyncio.run(main())
