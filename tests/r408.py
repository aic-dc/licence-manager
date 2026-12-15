import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT408")
ALL = "['R','S','O','G','A','V']"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R408'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Trash Sorter'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Trash Sorter', part:'Sorts the waste', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm(%s.map(l=>({profile:l, core:true})))}}, {name:'Flower Waterer', part:'Waters the flowers', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm(%s.map(l=>({profile:l, core:true})))}}];
  %s.forEach(l=>{ensureP(l).upstream=true;}); _e.published_at={page:'https://flowers.example/aic-dc/'}; remember(); gateMoved(); S.at='map'; draw();}""" % (ALL, ALL, ALL)
OPEN = "async()=>{supPick(supKey({name:'OpenAI'})); await new Promise(r=>setTimeout(r,700));}"
BOX = """(()=>{const b=document.querySelector('#view .cmsupopen'); if(!b) return null; const r=b.getBoundingClientRect(); const over=[...b.querySelectorAll('*')].filter(e=>e.getClientRects().length).filter(e=>{const q=e.getBoundingClientRect(); return q.width && (q.right>r.right+.5 || q.left<r.left-.5)}).map(e=>e.className||e.tagName); const tiles=[...b.querySelectorAll('.cm74tile')]; const d=b.closest('.cmd'), cards=[...d.querySelectorAll('.cmcap[data-sup="'+b.dataset.sup+'"]')].map(c=>c.getBoundingClientRect()); return {cm2:d.classList.contains('cm2'), clear:cards.every(c=>c.left>=r.right-.5||c.right<=r.left+.5||c.top>=r.bottom-.5||c.bottom<=r.top+.5), w:Math.round(r.width), over, q:(b.querySelector('.cm74 .qt')||{}).firstChild?.textContent, tiles:tiles.map(t=>[t.dataset.l, t.getAttribute('aria-pressed'), t.querySelector('.ln').textContent]), tops:[...new Set(tiles.map(t=>Math.round(t.getBoundingClientRect().top)))].length, mark:(b.querySelector('.cmsohead .cmst')||{}).textContent, label:(b.querySelector('.cmsohead .cmst')||{}).getAttribute?.call(b.querySelector('.cmsohead .cmst'),'aria-label'), none:!!b.querySelector('.cm74none')}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 800 else str(got)[:800] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1500}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      await E("capPick(1)"); await pg.wait_for_timeout(700); cw = await E("Math.round(document.querySelector('#view .cmopencard').getBoundingClientRect().width)"); await E("capClose()"); await pg.wait_for_timeout(600)
      await E(OPEN); x = await E(BOX)
      chk("%d - all six required: the open box as wide as an open card (%d px) where a column is free, else its own column clear of its cards; nothing overflowing" % (w, cw), [x["cm2"], x["w"], x["clear"], x["over"]], (x["clear"] if x["cm2"] else abs(x["w"] - cw) <= 1) and not x["over"])
      t = await E("[document.querySelectorAll('#view .cmsupopen .cm74tile, #view .cmsupopen .cm74').length, /require them to hold/.test(document.querySelector('#view .cmsupopen').innerText)]")
      chk("%d - no tiles and no question about the agreement in the box (418)" % w, t, t == [0, False])
      await E("capsOf().slice(1).forEach(c=>{c.supplier.ut74={R:false, A:true}}); remember()"); await E("async()=>{await saveNow(); await openLicence(S.id);}"); await pg.wait_for_timeout(800)
      t = await E("[JSON.stringify(capsOf()[1].supplier.ut74), JSON.stringify((S.deployment.propagation || {})['s:' + supKey(capsOf()[1].supplier)])]"); chk("%d - answers stored before kept, moved into Propagation's answers (479)" % w, t, t[0] is None and t[1] == '{"R:up":false,"A:up":true}')
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r408", "PASS" if ok else "FAIL")
asyncio.run(main())
