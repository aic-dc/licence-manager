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
      chk("%d - one question, six tiles in the Matrix's order, None of them" % w, [x["q"], x["tiles"], x["none"]], x["q"] == "Does your agreement with OpenAI require them to hold these Profiles?" and [t[0] for t in x["tiles"]] == list("RSOGAV") and [t[2] for t in x["tiles"]] == ["Reciprocity", "Sustainability", "Openness", "Governance", "Access", "Value"] and x["none"])
      chk("%d - To do until answered, its list naming the question" % w, [x["mark"], x["label"]], x["mark"] == "To do" and "What your agreement with OpenAI requires them to hold" in x["label"])
      if w == 420: chk("420 - the tiles wrap", x["tops"], x["tops"] > 1)
      t = await E("[...document.querySelectorAll('#view .cmsupopen .cm74tile')].map(t=>t.getAttribute('aria-label'))"); chk("%d - each tile named" % w, t[0], t[0] == "Reciprocity, required by your agreement with OpenAI")
      t = await E("(()=>{const l=document.querySelector('#view .cm74tile .lt'), c=getComputedStyle(l); return [c.width, c.height, c.borderRadius, c.fontSize, getComputedStyle(document.querySelector('#view .cm74tile .ln')).fontSize]})()"); chk("%d - a tile: 44 px square, radius 8, the letter 20 px, the name 11 px" % w, t, t == ["44px", "44px", "8px", "20px", "11px"])
      if SHOT: await pg.locator("#view .cmsupopen").screenshot(path=SHOT + "/408 - built, unanswered, %d.png" % w)
      await pg.locator('#view .cmsupopen .cm74tile[data-l="R"]').click(); await pg.wait_for_timeout(500)
      await pg.locator('#view .cmsupopen .cm74tile[data-l="S"]').click(); await pg.wait_for_timeout(500)
      x = await E(BOX); u = await E("capsOf()[1].supplier.ut74"); u2 = await E("capsOf()[2].supplier.ut74")
      chk("%d - R and S chosen: the box Done; O, G, A, V recorded no, for each of OpenAI's capabilities" % w, [x["mark"], [t[1] for t in x["tiles"]], u], x["mark"] == "Done" and [t[1] for t in x["tiles"]] == ["true", "true", "false", "false", "false", "false"] and u == {"R": True, "S": True, "O": False, "G": False, "A": False, "V": False} and u2 == u)
      if SHOT: await pg.locator("#view .cmsupopen").screenshot(path=SHOT + "/408 - built, R and S chosen, %d.png" % w)
      t = await E("['R','S','O','G','A','V'].map(l=>[l, (ut74Why(l)||[]).map(x=>typeof x==='string'?x:x.textContent).join('')])")
      chk("%d - their Upstream cells in conflict, naming OpenAI's agreement" % w, t, all(not s for l, s in t if l in "RS") and all(s == "OpenAI: your agreement does not make this Profile a term. The Requirement of Upstream Suppliers cannot be set while you deal with it (UT.7.4)." for l, s in t if l in "OGAV"))
      await pg.locator('#view .cmsupopen .cm74none').click(); await pg.wait_for_timeout(500)
      t = await E("[capsOf()[1].supplier.ut74, (document.querySelector('#view .cmsupopen .cmst')||{}).textContent]"); chk("%d - None of them: every tile cleared, answered" % w, t, t == [{"R": False, "S": False, "O": False, "G": False, "A": False, "V": False}, "Done"])
      await E("supClose()"); await pg.wait_for_timeout(500)
      await E("['S','O','G','V'].forEach(l=>{delete S.decl.entries.profiles[l].upstream; tidyP(l);}); capsOf().slice(1).forEach(c=>{delete c.supplier.ut74}); remember(); draw()"); await pg.wait_for_timeout(400)
      await E(OPEN); x = await E(BOX); chk("%d - only R and A required: two tiles" % w, [t[0] for t in x["tiles"]], [t[0] for t in x["tiles"]] == ["R", "A"])
      await E("supClose(); capsOf().slice(1).forEach(c=>{c.supplier.ut74={R:true, A:false}}); remember()"); await E("async()=>{await saveNow(); await openLicence(S.id);}"); await pg.wait_for_timeout(800)
      await E("S.at='map'; draw()"); await pg.wait_for_timeout(400); await E(OPEN); x = await E(BOX)
      chk("%d - a licence saved with 399's answers opens with the same tiles" % w, [x["tiles"], x["mark"]], [t[:2] for t in x["tiles"]] == [["R", "true"], ["A", "false"]] and x["mark"] == "Done")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r408", "PASS" if ok else "FAIL")
asyncio.run(main())
