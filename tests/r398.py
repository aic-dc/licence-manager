import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT398")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R395'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
CAPS = [{"name": "Moon Box", "part": "The Deliverable", "supplied": False}]
AGS = [{"form": "General terms of sale", "dealing": "Moon Box to consumers", "carriage": "referenced", "refers_to_licence": True},
       {"form": "Reseller agreement 2024", "dealing": "Moon Box to resellers, for resale", "carriage": "to_notify", "refers_to_licence": False},
       {"form": "Enterprise agreement with the City", "dealing": "Moon Box to the City of Utrecht", "carriage": "notified", "notified_on": "2026-12-16", "refers_to_licence": False},
       {"form": "Pilot agreement", "dealing": "Moon Box to a school"}]
RR = [{"profile": "R", "position": "downstream operator", "set_by": "Pilot School", "runs_from": "2026-12-01"}]
PANEL = """(()=>{const p=document.querySelector('#view .cdd .cdrefp'); if(!p) return null; const r=p.getBoundingClientRect(), col=document.querySelector('#view .cdd .cdpanels').getBoundingClientRect(), f=document.querySelector('#view .cdframe').getBoundingClientRect(), a=document.querySelector('#view .stladdrow .cdadd').getBoundingClientRect(), last=[...document.querySelectorAll('#view .cdcol>[data-i]')].pop().getBoundingClientRect(), cs=getComputedStyle(p), fld=p.querySelector('.reftxt'), fs=getComputedStyle(fld);
  return {kids: [...p.children].map(x=>x.className), title: p.querySelector('.t').textContent, cite: (p.querySelector('.hd .cl')||{}).textContent, line: p.querySelector('.help').textContent, copy: (p.querySelector('.refcopy')||{}).textContent,
    border: cs.borderTopWidth+' '+cs.borderTopColor, radius: cs.borderTopLeftRadius, fill: cs.backgroundColor, field: [fs.backgroundColor, fs.borderTopWidth+' '+fs.borderTopColor, fs.borderTopLeftRadius, fs.fontStyle],
    underFrame: r.top >= f.bottom - 1 && Math.abs(r.left - f.left) <= 1, leftHalf: r.right < f.left + f.width / 2 + 1, aboveAdd: r.bottom <= a.top + 1, footGap: Math.abs(col.bottom - a.bottom), underDocs: r.top > last.bottom && r.bottom <= a.top + 1, text: fld.textContent, marks: [...fld.querySelectorAll('.refph')].map(x=>[x.tagName, x.textContent])}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    async def page(width):
      pg = await b.new_page(viewport={"width": width, "height": 1500}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(500)
      await pg.evaluate("([ags, rr]) => { S.decl.entries.deployer.legal_name = 'Flowers B.V.'; ensureP('R').downstream = true; S.supplied = true; S.deployment.supply_agreements = ags; S.deployment.requirements_received = rr; S.rrDn = {'dn:Pilot agreement': 'Pilot School'}; remember(); goId('agree'); }", [AGS, RR]); await pg.wait_for_timeout(900)
      await pg.context.grant_permissions(["clipboard-read", "clipboard-write"], origin="http://localhost:9")
      return pg
    for w in (1440, 420):
      pg = await page(w); E = pg.evaluate
      t = await E(PANEL)
      chk("%d - the panel: title, line, field, Copy" % w, {k: t[k] for k in ("kids", "title", "cite", "line", "copy")}, t["kids"] == ["hd", "help", "reftxt", "lk red refcopy"] and t["title"] == "Suggested reference to copy into each agreement" and t["cite"] == "UT.0.4" and t["line"] == "Put the Recipient's name in place of [Recipient]. Give the address in Licence Page." and t["copy"] == "Copy")
      chk("%d - in the sync panel's style; the field white, outlined, italic" % w, [t["border"], t["radius"], t["fill"], t["field"]], t["border"] in ("1.2px rgb(211, 25, 10)", "1.25px rgb(211, 25, 10)", "1px rgb(211, 25, 10)") and t["radius"] == "10px" and t["fill"] == "rgba(0, 0, 0, 0)" and t["field"] == ["rgb(255, 255, 255)", "1px rgb(203, 211, 220)", "6px", "italic"])
      if w == 1440: chk("1440 - under the frame at its left edge, above the add box (507)", [t["underFrame"], t["aboveAdd"]], t["underFrame"] and t["aboveAdd"])
      else: chk("420 - under the documents, above the add box (507)", t["underDocs"], t["underDocs"])
      chk("%d - no holds sentence, no B.V..; the address and [Recipient] marked, the address a link" % w, [t["text"], t["marks"]], "holds" not in t["text"] and "B.V.." not in t["text"] and t["text"].endswith("it confers on Recipients.") and t["marks"] == [["A", "[the address of the Licence Page]"], ["SPAN", "[Recipient]"]])
      await E("cdPanSet('cdrefp')"); await pg.wait_for_timeout(300)
      await pg.locator("#view .cdrefp .refcopy").click(); await pg.wait_for_timeout(200)
      c = await E("navigator.clipboard.readText()"); chk("%d - Copy copies the field's text" % w, c == t["text"], c == t["text"])
      t = await E("[...document.querySelectorAll('#view *')].some(e=>e.children.length===0 && /Requirements with your Downstream Operators/.test(e.textContent)) || /Requirements with your Downstream Operators/.test(document.querySelector('#view').innerText)")
      chk("%d - no Requirements with your Downstream Operators in Carrying the Licence" % w, t, t is False)
      if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/398 - built, no address yet, %d.png" % w, full_page=False)
      await pg.locator("#view .cdrefp a.refad").click(); await pg.wait_for_timeout(500)
      t = await E("[S.at, document.querySelector('#view .kicker').textContent, document.querySelector('#view .lead').textContent]"); chk("%d - the marked place leads to Licence Page" % w, t, t == ["pubpage", "Licence Page", "Where the licence will be published."])
      t = await E("steps().filter(x=>groupOf(x.id)==='Licence').map(x=>x.t)"); chk("%d - the Licence band: Licence Page third" % w, t, t == ["Profiles", "Parameters", "Licence Page", "Carrying the Licence"])
      await pg.fill("#pub-page", "https://flowers.example/aic-dc/"); await pg.wait_for_timeout(200)
      t = await E("[document.getElementById('pub-page').value, S.decl.entries.published_at]"); chk("%d - the address given, its domain taken from it" % w, t, t == ["https://flowers.example/aic-dc/", {"domain": "flowers.example", "page": "https://flowers.example/aic-dc/"}])
      if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/398 - built, Licence Page, %d.png" % w, full_page=False)
      await E("goId('agree')"); await pg.wait_for_timeout(600); t = await E(PANEL)
      chk("%d - the panel fills the address; the line asks no more" % w, [t["text"], t["line"], t["marks"]], "published at https://flowers.example/aic-dc/. The [Recipient]" in t["text"] and t["line"] == "Put the Recipient's name in place of [Recipient]." and t["marks"] == [["SPAN", "[Recipient]"]])
      if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/398 - built, the address given, %d.png" % w, full_page=False)
      await E("goId('declare')"); await pg.wait_for_timeout(500)
      t = await E("[[...document.querySelectorAll('#view .pubgiven .pubv')].map(x=>x.textContent), !!document.querySelector('#view #pub-domain'), (document.querySelector('#view .pubgiven .pubchg')||{}).textContent]")
      chk("%d - the Declaration step shows the same address, with a link to change it" % w, t, t == [["https://flowers.example/aic-dc/"], False, "Change in Licence Page"])
      await E("saveNow()"); await pg.wait_for_timeout(400); await E("openLicence(S.id)"); await pg.wait_for_timeout(800)
      t = await E("[S.deployment.requirements_received, S.rrDn]"); chk("%d - after a save and reload the downstream entries are kept" % w, t, t == [RR, {"dn:Pilot agreement": "Pilot School"}])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r398", "PASS" if ok else "FAIL")
asyncio.run(main())
