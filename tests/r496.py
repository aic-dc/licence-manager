# a date can be typed to its end: keys pressed one by one, the field never rebuilt while it has the focus, the marks following in place
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425, r451
PAGE = os.environ.get("ALT_PAGE") or r425.PAGE
FOC = "(s => document.activeElement === document.querySelector(s))"
async def keys(pg, E, sel, text):
  bad = []
  for ch in text:
    await pg.keyboard.press(ch); await pg.wait_for_timeout(60)
    if not await E(FOC, sel): bad.append(ch)
  return bad
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    ctx = await b.new_context(locale="en-GB", viewport={"width": 1440, "height": 1100})
    async def page(setup, *arg):
      pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(setup, *arg); await pg.wait_for_timeout(600)
      return pg, E
    # Carrying the Licence: Date of the notice
    pg, E = await page(r425.SETUP, True)
    await E("cdAgs()[0].carriage='notified'; delete cdAgs()[0].notified_on; remember(); goId('agree')"); await pg.wait_for_timeout(500); await E("cdPick(0)"); await pg.wait_for_timeout(800)
    D = "#view .cdopen input.cd-date"; ST = "(()=>[(document.querySelector('#view .cdopen .obmk')||{}).textContent, allMissing().filter(x=>x[0]==='agree').length, !!(document.querySelector('%s')||{}).nextElementSibling?.matches?.('.rqdot'), (document.querySelector('%s')||{}).value])()" % (D, D)
    t0 = await E(ST); await pg.locator(D).click(position={"x": 14, "y": 20}); await pg.wait_for_timeout(100)
    bad = await keys(pg, E, D, "1712202"); mid = await E(ST)
    bad += await keys(pg, E, D, "6"); await pg.wait_for_timeout(500); t1 = await E(ST)
    chk("Date of the notice: day, month and 2026 typed key by key give 2026, the focus in the field after every key", [bad, t1[3]], bad == [] and t1[3] == "2026-12-17")
    chk("before the last digit the To do stands; at it, before the field is left, the dot goes, the mark turns Done and the count falls", [t0, mid, t1, await E(FOC, D)], mid[0] == "To do" and t1[0] == "Done" and not t1[2] and t1[1] < t0[1] and await E(FOC, D))
    await pg.locator(D).click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "1811"); t = await E(ST)
    chk("day and month retyped in a whole date keep the focus", [bad, t[3]], bad == [] and t[3] == "2026-11-18")
    await pg.get_by_role("button", name="Close").first.click(); await pg.wait_for_timeout(700)
    t = await E("[cdSel, cdAgs()[0].notified_on]"); chk("one click on Close after typing closes the box, the date stored", t, t == [None, "2026-11-18"])
    await E("cdAgs()[0].notified_on='0020-12-17'; remember(); draw()"); await pg.wait_for_timeout(300); await E("cdPick(0)"); await pg.wait_for_timeout(800)
    t = await E(ST); chk("a stored 0020-12-17 opens with its dot and To do (472.2)", t, t[0] == "To do" and t[2] and t[3] == "0020-12-17")
    await pg.locator(D).click(position={"x": 14, "y": 20}); await pg.keyboard.press("ArrowRight"); await pg.keyboard.press("ArrowRight")
    bad = await keys(pg, E, D, "2026"); await pg.wait_for_timeout(500); t = await E(ST)
    chk("typing 2026 over its year mends it, the focus kept", [bad, t], bad == [] and t[3] == "2026-12-17" and t[0] == "Done" and not t[2])
    await E("cdClose()"); await pg.wait_for_timeout(600)
    await E("cdAgs().push({carriage:'referenced'}); remember(); draw()"); await pg.wait_for_timeout(400); n = await E("cdAgs().length - 1"); await E("cdPick(%d)" % n); await pg.wait_for_timeout(800)
    MK = "(document.querySelector('#view .cdopen .obmk')||{}).textContent"
    await pg.locator("#view .cdopen .cd-form").click(); await pg.keyboard.type("Partner terms", delay=20); await pg.wait_for_timeout(300); t1 = await E(MK)
    await pg.locator("#view .cdopen .cd-dealing").click(); await pg.keyboard.type("Moon Box to partners", delay=20); await pg.wait_for_timeout(300); t2 = await E(MK)
    chk("the last missing name, then the last missing dealing, typed: the mark To do, then Done at once", [t1, t2], t1 == "To do" and t2 == "Done")
    await pg.close()
    # Downstream Operators: Date it took effect
    pg, E = await page(r451.SETUP, False)
    await E("S.deployment.downstream_operators=[{name:'Tęczowe Krasnale', has_own_licence:false, deals:[{agreement:agId(cdAgs()[1])}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(800)
    D = "#view .dnopen input.dnsig"; ST = "(()=>[(document.querySelector('#view .dnopen .obmk')||{}).textContent, allMissing().filter(x=>x[0]==='dnop').length, !!(document.querySelector('%s')||{}).nextElementSibling?.matches?.('.rqdot'), (document.querySelector('%s')||{}).value, (document.querySelector('#view .dnopen .obsub')||{}).textContent])()" % (D, D)
    t0 = await E(ST); await pg.locator(D).click(position={"x": 14, "y": 20}); await pg.wait_for_timeout(100)
    bad = await keys(pg, E, D, "1712202"); mid = await E(ST); bad += await keys(pg, E, D, "6"); await pg.wait_for_timeout(500); t1 = await E(ST)
    chk("Date it took effect: typed key by key to 2026, the focus kept after every key", [bad, t1[3]], bad == [] and t1[3] == "2026-12-17")
    chk("at the last digit, the field still focused: the dot gone, Done, the count fallen, the line under the name with its date", [t0, mid, t1], mid[0] == "To do" and t1[0] == "Done" and not t1[2] and t1[1] < t0[1] and "from 17 December 2026" in (t1[4] or "") and await E(FOC, D))
    await pg.locator(D).click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "0311"); t = await E(ST)
    chk("day and month retyped keep the focus", [bad, t[3]], bad == [] and t[3] == "2026-11-03")
    await pg.get_by_role("button", name="Close").first.click(); await pg.wait_for_timeout(700)
    t = await E("[dnSel, dnList()[0].deals[0].signed_on]"); chk("one click on Close after typing closes the box, the date stored", t, t == [None, "2026-11-03"])
    await E("dnList()[0].deals[0].signed_on='0020-12-17'; remember(); draw()"); await pg.wait_for_timeout(300); await E("dnPick(0)"); await pg.wait_for_timeout(800)
    t = await E(ST); chk("a stored 0020-12-17 opens with its dot", t, t[0] == "To do" and t[2])
    await pg.locator(D).click(position={"x": 14, "y": 20}); await pg.keyboard.press("ArrowRight"); await pg.keyboard.press("ArrowRight")
    bad = await keys(pg, E, D, "2026"); await pg.wait_for_timeout(500); t = await E(ST)
    chk("typing 2026 over its year mends it, the focus kept", [bad, t[:4]], bad == [] and t[3] == "2026-12-17" and t[0] == "Done" and not t[2])
    await pg.close()
    # the other date fields of 496.3, where their step opens: a whole date typed key by key keeps the focus
    NEW = "(async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R496'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-17'}; await newLicence();})()"
    pg, E = await page(NEW)
    await E("S.at='publish'; draw()"); await pg.wait_for_timeout(600); D = "#pub"
    await pg.locator(D).click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "17122026"); t = await E("document.querySelector('#pub').value")
    chk("the day the page goes on your website: typed key by key, the focus kept", [bad, t], bad == [] and t == "2026-12-17")
    await pg.mouse.click(5, 5); await pg.wait_for_timeout(500); t = await E("[S.published, /17 December 2026/.test(document.querySelector('#pub').parentElement.innerText)]")
    chk("left, the text under it follows", t, t == ["2026-12-17", True])
    await E("S.aiAtWork=true; S.supplied=true; S.moneyRevenue=true; ['R','O'].forEach(l=>{ensureP(l).core=true}); S.mode='issued'; S.decl.signed.date='2026-03-01'; S.published='2026-03-02'; S._newEv={kind:'breach', date:'2026-11-01'}; goId('events')"); await pg.wait_for_timeout(600)
    D = "#view input[type=date]"
    await pg.locator(D).first.click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "17122026"); t = await E("[S.at, document.querySelector('#view input[type=date]').value, S._newEv.date]")
    chk("a follow-up's date: typed key by key, the focus kept, stored", [bad, t], bad == [] and t == ["events", "2026-12-17", "2026-12-17"])
    await E("S._chg={l:'R', text:'Reciprocity no longer held'}; goId('change')"); await pg.wait_for_timeout(600)
    await pg.locator(D).first.click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "17122026"); t = await E("[S.at, document.querySelector('#view input[type=date]').value, S._chg.posted]")
    chk("the day a notice is posted: typed key by key, the focus kept, stored", [bad, t], bad == [] and t == ["change", "2026-12-17", "2026-12-17"])
    for kind, key, what in (("termination", "posted", "the day the notice of ending is posted"), ("dissolution", "dissolved", "the day the organization ceased")):
      await E("S._end={kind:%r}; goId('end')" % kind); await pg.wait_for_timeout(600)
      await pg.locator(D).first.click(position={"x": 14, "y": 20}); bad = await keys(pg, E, D, "17122026"); t = await E("[S.at, document.querySelector('#view input[type=date]').value, S._end[%r]]" % key)
      chk(what + ": typed key by key, the focus kept, stored", [bad, t], bad == [] and t == ["end", "2026-12-17", "2026-12-17"])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r496", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
