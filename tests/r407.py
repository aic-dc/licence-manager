import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT407")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R407'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:false}}, {name:'Claude', part:'Writes the summaries', supplied:true, supplier:{name:'Anthropic', has_own_licence:false}}];
  _e.published_at={page:'https://flowers.example/aic-dc/'}; remember(); gateMoved(); S.at='map'; draw();}"""
MK = "#view .cmcap[data-cap=\"1\"] .cmst"
LIST = "(()=>{const c=document.querySelector('.clcard.todocard'); return c?[...c.querySelectorAll('li')].map(l=>l.textContent):null})()"
ROLE = "(()=>{const e=document.querySelector('#view .cmopen .cmhf.pt'); if(!e) return null; const c=getComputedStyle(e), p=getComputedStyle(e,'::placeholder'); return {v:e.value, bw:c.outlineStyle==='none'?'0px':c.outlineWidth, bc:c.outlineColor, off:c.outlineOffset, br:c.borderTopLeftRadius, pad:[c.paddingTop,c.paddingLeft], ph:p.color}})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      ctx = await b.new_context(viewport={"width": w, "height": 1400}, has_touch=(w == 420)); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
      t = await E("(()=>{const c=document.querySelector('#view .cmcap[data-cap=\"1\"]'); return [c.innerText.includes('Its role in the Deployment'), c.querySelector('.cmst').textContent, c.querySelector('.cmst').getAttribute('aria-label')]})()")
      chk("%d - the closed card: the empty role not shown; To do names what is missing" % w, t, t == [False, "To do", "To do: Its role in the Deployment"])
      if w == 1440:
        await pg.hover(MK); await pg.wait_for_timeout(300); t = await E(LIST)
        chk("1440 - resting on To do lists exactly the role", t, t == ["Its role in the Deployment"])
        if SHOT: await pg.screenshot(path=SHOT + "/407 - built, the list on the closed card, 1440.png")
        await pg.click(MK); await pg.wait_for_timeout(700)
      else:
        await pg.tap(MK); await pg.wait_for_timeout(400); t = [await E(LIST), await E("capSel")]
        chk("420 - a tap on the mark opens the list, nothing else", t, t[0] == ["Its role in the Deployment"] and t[1] in (None, -1))
        if SHOT: await pg.screenshot(path=SHOT + "/407 - built, the list on the closed card, 420.png")
        await pg.locator(".clcard.todocard li button").tap(); await pg.wait_for_timeout(700)
      t = await E("[capSel, (document.activeElement||{}).className]")
      chk("%d - leads to it: the card open, the focus in the role field" % w, t, t[0] == 1 and "cmhf pt" in t[1])
      r = await E(ROLE)
      chk("%d - the empty role field: a faint outline around it (the field keeps its size) and the lighter placeholder" % w, r, r["bw"] == "1px" and r["br"] == "4px" and r["off"] == "3px" and r["pad"] == ["0px", "0px"] and r["ph"] == "rgb(154, 164, 177)" and (r["bc"] in ("rgb(203, 211, 220)", "rgb(24, 95, 165)")))
      await E("document.activeElement && document.activeElement.blur()"); await pg.wait_for_timeout(200); r = await E(ROLE); chk("%d - unfocused, the outline #CBD3DC" % w, r["bc"], r["bc"] == "rgb(203, 211, 220)")
      t = await E("(document.querySelector('#view .cmopen .cmohead .cmst')||{}).getAttribute?.call(document.querySelector('#view .cmopen .cmohead .cmst'),'aria-label')")
      chk("%d - the open card's head carries the same list" % w, t, t == "To do: Its role in the Deployment")
      if SHOT: await pg.screenshot(path=SHOT + "/407 - built, the empty role, %d.png" % w)
      await pg.locator("#view .cmopen .cmhf.pt").fill("Answers the public"); await pg.wait_for_timeout(500)
      r = await E(ROLE); t = await E("document.querySelector('#view .cmopen .cmohead .cmst').textContent")
      chk("%d - a role typed: the outline goes, the mark turns Done" % w, [r["bw"], t], r["bw"] == "0px" and t == "Done")
      if SHOT: await pg.screenshot(path=SHOT + "/407 - built, the role given, %d.png" % w)
      await E("capClose()"); await pg.wait_for_timeout(600)
      SM = '#view .cmsup[data-sup="' + await E("supKey({name:'Anthropic'})") + '"] .cmst'
      t = await E("document.querySelector(%r).getAttribute('aria-label')" % SM); chk("%d - Anthropic's box: To do names the Related Party question" % w, t, t == "To do: Whether Anthropic is a Related Party")
      if w == 1440:
        await pg.hover(SM); await pg.wait_for_timeout(300); t = await E(LIST); chk("1440 - its list", t, t == ["Whether Anthropic is a Related Party"])
        await pg.locator(".clcard.todocard li button").click(); await pg.wait_for_timeout(700)
      else:
        await pg.tap(SM); await pg.wait_for_timeout(400); t = await E(LIST); chk("420 - its list on a tap", t, t == ["Whether Anthropic is a Related Party"])
        await pg.locator(".clcard.todocard li button").tap(); await pg.wait_for_timeout(700)
      t = await E("[!!document.querySelector('#view .cmsupopen'), !!(document.activeElement && document.activeElement.closest('.cmsoq'))]")
      chk("%d - and leads to it: the box open, the focus on the question" % w, t, t == [True, True])
      await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r407", "PASS" if ok else "FAIL")
asyncio.run(main())
