# a licence answered yes shows its Matrix on the cover, empty until filled; one helper for both steps
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT493")
SET = """(() => { S.deployment.ai_capabilities = [{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Sun Box', part:'Lights the yard', supplied:true, supplier:{name:'Helios', has_own_licence:true}}];
  cdAgs().splice(0); cdAgs().push({kind:'Licence agreement', form:'Licence agreement', dealing:'Moon Box to integrators', carriage:'referenced'});
  S.deployment.downstream_operators = [{name:'Lunar Logistics', has_own_licence:true, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-01'}]}]; remember(); goId('dnop'); })()"""
COVER = {"dnop": "#view .dncol>.dnbox[data-k=\"0\"]", "map": "#view .cmd .cmcap[data-cap=\"1\"]"}
SIG = "(sel => { const e = document.querySelector(sel + ' .cmspine .nmx'); if (!e) return null; const sig = e => e.tagName + '.' + [...e.classList].sort().join('.') + (e.children.length ? '(' + [...e.children].map(sig).join(',') + ')' : '[' + e.textContent + ']'); return [sig(e), e.querySelectorAll('.m:not(.o)').length]; })"
PARTY = {"dnop": "dnList()[0]", "map": "capsOf()[1].supplier"}
OPEN = {"dnop": ("dnPick(0)", "dnClose()", "#view .dnopen"), "map": ("capPick(1)", "capSel=null; draw()", "#view .cmopen")}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 400 else str(got)[:400] + "…"); ok &= bool(cond)
    pg, E, e2 = await r479.page(b, 1440, setup=False)
    await E(SET); await pg.wait_for_timeout(800)
    sigs = {}
    for st in ("dnop", "map"):
      await E("goId('%s')" % st); await pg.wait_for_timeout(700); P = PARTY[st]
      t = await E(SIG, COVER[st]); chk(st + ": answered yes, no URL, no Matrix: the empty Matrix on the cover", t, t and t[1] == 0); sigs[st] = t
      if SHOT: await pg.screenshot(path=SHOT + "/493 - built, %s.png" % ("Downstream Operators" if st == "dnop" else "Component Map"), full_page=True)
      await E(P + ".its_licence_page = 'https://x.example/licence'; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(SIG, COVER[st]); chk(st + ": a URL given, not synced: still empty", t, t and t[1] == 0)
      await E("delete " + P + ".its_licence_page; remember(); draw()"); await pg.wait_for_timeout(300)
      op, cl, box = OPEN[st]; await E(op); await pg.wait_for_timeout(600)
      await pg.locator(box + " .nmx.big button.mk").first.click(); await pg.wait_for_timeout(400); await E(cl); await pg.wait_for_timeout(500)
      t = await E(SIG, COVER[st]); chk(st + ": one dot entered by hand shows that dot", t, t and t[1] == 1)
      await E(P + ".has_own_licence = false; delete " + P + ".hand_matrix; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(SIG, COVER[st]); chk(st + ": answered no: no spine Matrix", t, t is None)
    chk("the two covers' Matrix DOM equal for equal data", [sigs["dnop"][0][:80], sigs["map"][0][:80]], sigs["dnop"][0] == sigs["map"][0])
    t = await E("[coverMx.toString().length > 0, capMx({supplied:true, supplier:{has_own_licence:true}}) !== null, JSON.stringify(dnMx({has_own_licence:true})) === JSON.stringify(capMx({supplied:true, supplier:{has_own_licence:true}}))]")
    chk("one helper gives both covers", t, all(t))
    errs += e2; print("errors:", errs); ok &= not errs
    print("r493", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
