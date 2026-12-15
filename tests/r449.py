import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT449")
SUP = "(sup, nm, m) => ({name:nm, part:'Works', supplied:true, supplier:{name:sup, related_party:false, has_own_licence:true, hand_matrix: mxNorm(m)}})"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R449'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-15'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; const sup=%s, G=[{profile:'O', core:true},{profile:'G', core:true}], N=[{profile:'O', core:true}];
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, sup('Advisio','Control Plane',G), sup('Advisio','Astral Plane',N), sup('Anthropic','Sun Box',G)];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='choose'; draw();}""" % SUP
CARD = "(()=>{const c=document.querySelector('.clcard.mxcard'); return c?[c.querySelector('.clt').textContent, [...c.querySelectorAll('.clb p')].map(p=>p.textContent), [...c.querySelectorAll('.clb p button.lk')].map(b=>b.textContent)]:null})()"
CELL = '#view tr[data-l="G"] button.mxd[data-k="upstream"]'
TAIL = " not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4)."
ONE = "Closed by your answer under Component Map: Advisio's Astral Plane does" + TAIL
TWO = "Closed by your answer under Component Map: Advisio's Control Plane and Astral Plane do" + TAIL
THREE = "Closed by your answer under Component Map: Advisio's Control Plane and Astral Plane and Anthropic's Sun Box do" + TAIL
SETM = "(([i, m])=>{clClose(); capsOf()[i].supplier.hand_matrix=mxNorm(m); remember(); draw()})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    async def card(shot):
      await pg.locator(CELL).click(force=True); await pg.wait_for_timeout(300); t = await E(CARD)
      if SHOT: await pg.screenshot(path=SHOT + "/449 - built, %s, 1440.png" % shot)
      return t
    t = await card("Astral Plane alone")
    chk("Astral Plane lacks Governance, Control Plane holds it: Advisio's Astral Plane alone", t, t and t[1] == [ONE] and t[2] == ["Component Map", "Astral Plane"])
    await pg.locator(".clcard.mxcard .clb p button.lk", has_text="Astral Plane").click(); await pg.wait_for_timeout(800)
    t = await E("[S.at, (document.querySelector('#view .cmopen .cmhf.nm')||{}).value, !!(document.activeElement && document.activeElement.closest('#view .cmopen'))]")
    chk("its link opens Astral Plane's card on the Component Map, focus in it", t, t[0] == "map" and t[1] == "Astral Plane" and t[2])
    await E("capSel=null; S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    await E(SETM, [2, [{"profile": "O", "core": True}]]); await E(SETM, [1, [{"profile": "O", "core": True}]]); await pg.wait_for_timeout(300)
    t = await card("two of one Supplier"); chk("both of Advisio's lack it: the Supplier once, its two Capabilities", t, t and t[1] == [TWO] and t[2] == ["Component Map", "Control Plane", "Astral Plane"])
    await E(SETM, [3, [{"profile": "O", "core": True}]]); await pg.wait_for_timeout(300)
    t = await card("two Suppliers"); chk("Anthropic's Sun Box too: the three-name form, Suppliers in the map's order", t, t and t[1] == [THREE] and t[2] == ["Component Map", "Control Plane", "Astral Plane", "Sun Box"])
    print("errors:", errs); ok &= not errs
    print("r449", "PASS" if ok else "FAIL")
asyncio.run(main())
