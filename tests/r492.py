# Downstream Operators by Deployment, found from the Operator's Licence Page
import asyncio, json, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT492")
ME = "https://moon.example/aic-dc/"
def rec(dv, code, caps, mx): return {"deliverable": dv, "code": code, "matrix": mx, "deployment": {"ai_capabilities": caps}}
BUILT = [{"name": "Moon Box", "part": "Plans", "supplied": True, "supplier": {"name": "Orbit Works", "has_own_licence": True, "its_licence_page": ME}}]
OTHER = [{"name": "Sun Box", "part": "Lights", "supplied": True, "supplier": {"name": "Helios", "has_own_licence": True, "its_licence_page": "https://helios.example/licence"}}]
M1 = [{"profile": "O", "upstream": False, "core": True, "downstream": False}]; M2 = [{"profile": "O", "upstream": False, "core": True, "downstream": False}, {"profile": "R", "upstream": False, "core": True, "downstream": False}]
IDX = {"rainbow.example": {"format": "aic-dc-index", "deployments": [{"page": "https://rainbow.example/planner", "record": rec("Rainbow Planner", "AIC-DC-O", BUILT, M1)}, {"page": "https://rainbow.example/tutor", "record": rec("Rainbow Tutor", "AIC-DC-RO", BUILT, M2)}, {"page": "https://rainbow.example/painter", "record": rec("Rainbow Painter", "AIC-DC-O", OTHER, M1)}]},
       "lunar.example": {"format": "aic-dc-index", "deployments": [{"page": "https://lunar.example/licence", "record": rec("Lunar Router", "AIC-DC-O", OTHER, M1)}]},
       "helios.example": {"format": "aic-dc-index", "deployments": [{"page": "https://helios.example/licence", "record": rec("Sun Box", "AIC-DC-O", [], M1)}]}}
SET = """(me => { S.decl.entries.published_at = {page: me}; LETTERS.forEach(l => { const p = ensureP(l); p.upstream = false; p.downstream = l === 'O'; p.core = l === 'O'; });
  S.deployment.ai_capabilities = [{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Sun Box', part:'Lights the yard', supplied:true, supplier:{name:'Helios', has_own_licence:true, its_licence_page:'https://helios.example/licence'}}];
  cdAgs().splice(0); cdAgs().push({kind:'Licence agreement', form:'Licence agreement', dealing:'Moon Box to integrators', carriage:'referenced'});
  S.deployment.downstream_operators = [{name:'Rainbow Labs', has_own_licence:true, its_licence_page:'https://rainbow.example/licence', deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-01'}]}, {name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/licence', deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-02'}]}, {name:'Krasnale', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-03'}]}];
  remember(); goId('dnop'); })"""
CARDS = "[...document.querySelectorAll('#view .dncol>.dnbox')].map(b => [b.querySelector('.dnmain>.k').textContent, b.querySelector('.dnmain>.nm').textContent, (b.querySelector('.dnsub, .dnline') || {}).textContent || null, !!b.querySelector('.cmspine .nmx'), (b.querySelector('.cmscap') || {}).textContent || null, (b.querySelector('.cdst') || {}).textContent || null, b.dataset.k])"
SIG = "(sel => { const sig = e => e.tagName + '.' + [...e.classList].sort().join('.') + '(' + [...e.children].map(sig).join(',') + ')'; const e = document.querySelector(sel); return e ? sig(e) : null; })"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg, E, e2 = await r479.page(b, w, setup=False)
      async def served(r):
        host = r.request.url.split("/")[2]; await asyncio.sleep(.2)
        await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX[host]))
      for host in IDX: await pg.route("https://%s/**" % host, served)
      await E(SET, ME); await pg.wait_for_timeout(800)
      await E("dnPick(0)"); await pg.wait_for_timeout(600)
      await pg.locator("#view .dnopen .cmsyncp.one").get_by_text("Sync now").click(); await pg.wait_for_timeout(2500)
      t = await E("(document.querySelector('#view .dnopen .dnfound') || {}).textContent || null")
      chk("%d the line after the read" % w, t, t and t.startswith("Read today at ") and t.endswith("Two of its Deployments name Moon Box's Licence Page among their Upstream Suppliers: Rainbow Planner and Rainbow Tutor."))
      await E("dnClose()"); await pg.wait_for_timeout(500)
      t = await E(CARDS); rb = [c for c in t if c[6] == "0"]
      chk("%d two cards, DOWNSTREAM OPERATOR'S Rainbow Planner and Rainbow Tutor, the Operator under, their Matrices" % w, rb, [c[:4] for c in rb] == [["Downstream Operator's", "Rainbow Planner", "Rainbow Labs", True], ["Downstream Operator's", "Rainbow Tutor", "Rainbow Labs", True]])
      await E("dnPick(1)"); await pg.wait_for_timeout(500); await pg.locator("#view .dnopen .cmsyncp.one").get_by_text("Sync now").click(); await pg.wait_for_timeout(2000); await E("dnClose()"); await pg.wait_for_timeout(500)
      t = [c for c in await E(CARDS) if c[6] == "1"]
      chk("%d a page naming none: one amber card, not counted, To do" % w, t, t == [["Downstream Operator", "Lunar Logistics", "Its Licence Page names no Deployment built on Moon Box.", True, "not counted", "To do", "1"]])
      t = [c for c in await E(CARDS) if c[6] == "2"]
      chk("%d answered no: No AIC-DC licence, no spine" % w, t, t and t[0][1] == "Krasnale" and t[0][2] == "No AIC-DC licence" and not t[0][3])
      if SHOT: await pg.screenshot(path=SHOT + "/492 - built, cards, %d.png" % w, full_page=True)
      await E("[...document.querySelectorAll('#view .dncol>.dnbox')].find(b => b.querySelector('.dnmain>.nm').textContent === 'Rainbow Tutor').click()"); await pg.wait_for_timeout(700)
      t = await E("[!!document.querySelector('#view .dnoprow .dnopen'), document.querySelectorAll('#view .dnoprow .dnpages>.agpage').length, document.querySelectorAll('#view .cdd.dnd svg.cdlinks path.dnl').length, document.querySelectorAll('#view .dncol>.dnbox.dncard[data-k=\"0\"]').length, document.querySelectorAll('#view .cdd.dnd svg.dntop path.hd.dnj').length]")
      chk("%d Rainbow Tutor opens the Operator's box, the agreement page beside, joined by one line to the box and both cards (narrow: up into the box) (498)" % w, t, t == [True, 1, 0, 2, 3 if w > 700 else 1])
      if SHOT: await pg.screenshot(path=SHOT + "/492 - built, Rainbow Labs open, %d.png" % w, full_page=True)
      a = await E(SIG, "#view .dnopen .cmsyncp.one"); await E("dnClose(); goId('map')"); await pg.wait_for_timeout(600); await E("capPick(1)"); await pg.wait_for_timeout(700)
      m = await E(SIG, "#view .cmopen .cmsyncp.one"); chk("%d the sync panel's DOM equals the Component Map card's" % w, [a, m], a and a == m)
      await E("goId('prop')"); await pg.wait_for_timeout(800)
      L = await r479.lanes(E); chk("%d Propagation: Lunar Logistics ?, the two Deployments as parties" % w, L, L.get("Lunar Logistics", [None])[0] == "?" and "Rainbow Planner" in L and "Rainbow Tutor" in L)
      errs += e2; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r492", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
