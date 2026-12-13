import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R361'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "A", "supplied": True, "supplier": dict(O)}, {"name": "B", "supplied": True, "supplier": dict(O)}, {"name": "D", "supplied": True, "supplier": {"has_own_licence": False}}]
SHOTCAPS = [{"name": "A", "supplied": True, "supplier": dict(O)}, {"name": "B", "supplied": True, "supplier": dict(O)}, {"name": "D", "supplied": True, "supplier": {"name": "Open AI", "has_own_licence": False}}]
LINES = """(()=>[...document.querySelectorAll('#view .cmd>.cmsup[data-sup]')].map(b=>{const l=b.querySelector('.cmnearm'), s=l?getComputedStyle(l):null; return [b.dataset.sup, l?l.textContent:null, s?[s.color, s.fontSize]:null];}))()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, caps):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(700); return pg
    pg = await page(1440, CAPS); E = pg.evaluate
    await E("capPick(2)"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(300)
    t = await E("!!document.querySelector('#view .cmnewbox .cmnear:not([hidden])')"); chk("a new Supplier's box, nothing typed - no line", t, t is False)
    await pg.locator("#view .cmnewbox .cmnewname").press_sequentially("Open AI"); await pg.wait_for_timeout(200)
    t = await E("(()=>{const n=document.querySelector('#view .cmnewbox .cmnear:not([hidden])'); if(!n) return null; const f=document.querySelector('#view .cmnewbox .cmnewname'); return [n.textContent, n.querySelector('b').textContent, n.querySelector('button.lk').textContent, n.getBoundingClientRect().top>=f.getBoundingClientRect().bottom, getComputedStyle(n).color, document.activeElement===f]})()")
    chk("typing Open AI - under the field, in the help style: Named almost like OpenAI, already on the map. Use OpenAI; the field keeps the focus", t, t and t[0] == "Named almost like OpenAI, already on the map. Use OpenAI" and t[1] == "OpenAI" and t[2] == "Use OpenAI" and t[3] and t[4] == "rgb(107, 114, 128)" and t[5])
    await pg.locator("#view .cmnewbox .cmnewname").fill("OpenAI"); await pg.wait_for_timeout(200)
    t = await E("!!document.querySelector('#view .cmnewbox .cmnear:not([hidden])')"); chk("typing OpenAI itself - no line (it is that Supplier)", t, t is False)
    await pg.locator("#view .cmnewbox .cmnewname").fill("open ai"); await pg.wait_for_timeout(200)
    await pg.get_by_role("button", name="Use OpenAI").click(); await pg.wait_for_timeout(400)
    t = await E("[!!document.querySelector('#view .cmnewbox'), S.deployment.ai_capabilities[2].supplier.name, document.querySelector('#view .cmopen select.cmwho')?.value, document.querySelector('#view .cmopencard')?.dataset.open, [...supGroups().keys()]]")
    chk("Use OpenAI - the new box closes and the card joins OpenAI, as the drop-down would", t, t == [False, "OpenAI", "openai", "2", ["openai"]])
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view svg.cmlinks path.ln')].filter(l=>l.dataset.sup==='openai').map(l=>l.dataset.to)"); chk("on the map D is on OpenAI's line", t, t == ["0 1 2"])
    await pg.close()
    for w in (1440, 420):
      pg = await page(w, SHOTCAPS); E = pg.evaluate
      t = await E(LINES)
      chk(str(w) + " - OpenAI and Open AI on the map: each box carries a red line naming the other, with Not the same", t, t == [["openai", "Named almost like Open AI Not the same", ["rgb(180, 35, 24)", "11.5px"]], ["open ai", "Named almost like OpenAI Not the same", ["rgb(180, 35, 24)", "11.5px"]]])
      bad = await E(CHECK); chk(str(w) + " - the connectors pass", bad, bad == [])
      await pg.close()
    pg = await page(1440, SHOTCAPS); E = pg.evaluate
    await pg.locator('#view .cmd>.cmsup[data-sup="openai"]').click(position={"x": 20, "y": 20}); await pg.wait_for_timeout(300)
    t = await E("supSel"); chk("a click on the box still opens the Supplier", t, t == "openai")
    await E("supClose()"); await pg.wait_for_timeout(300)
    await E("document.querySelector('#view .cmd>.cmsup[data-sup=\"open ai\"]').focus()"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
    t = await E("supSel"); chk("Enter on the box opens it too", t, t == "open ai")
    await E("supClose()"); await pg.wait_for_timeout(300)
    await pg.locator('#view .cmd>.cmsup[data-sup="open ai"] .cmnotsame').click(); await pg.wait_for_timeout(300)
    t = await E("[" + LINES + ", supSel, S.suppliersNotSame]")
    chk("Not the same - both lines go, the box does not open, the pair is stored", t, t[0] == [["openai", None, None], ["open ai", None, None]] and t[1] is None and t[2] == ["openai"])
    t = await E("(async()=>{await saveNow(); const id=S.id, f=JSON.parse(await (await store.read(id, WORK)).text()); await openLicence(id); goId('map'); await new Promise(r=>setTimeout(r,500)); return [f.suppliersNotSame, S.suppliersNotSame];})()")
    t2 = await E(LINES)
    chk("it survives a reload", [t, t2], t == [["openai"], ["openai"]] and all(x[1] is None for x in t2))
    await E("supPick('open ai')"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmsupopen .cmhf.nm").fill("Open-AI"); await E("supClose()"); await pg.wait_for_timeout(300)
    t = await E("[" + LINES + ", S.suppliersNotSame]")
    chk("Open AI renamed Open-AI - the lines stay off", t, t[0] == [["openai", None, None], ["open-ai", None, None]] and t[1] == ["openai"])
    await E("supPick('open-ai')"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmsupopen .cmhf.nm").fill("Sky Works"); await E("supClose()"); await pg.wait_for_timeout(300)
    t = await E("[" + LINES + ", S.suppliersNotSame === undefined, 'suppliersNotSame' in S]")
    chk("renamed Sky Works, not near - the stored pair is removed", t, t[0] == [["openai", None, None], ["sky works", None, None]] and t[1] is True and t[2] is False)
    await E("supPick('sky works')"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmsupopen .cmhf.nm").fill("OPEN.AI"); await E("supClose()"); await pg.wait_for_timeout(300)
    t = await E(LINES); chk("renamed OPEN.AI - near again, the lines come back", t, [x[1] for x in t] == ["Named almost like OPEN.AI Not the same", "Named almost like OpenAI Not the same"])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r361", "PASS" if ok else "FAIL")
asyncio.run(main())
