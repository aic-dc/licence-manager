# Propagation shows only the parties the patterns bind
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
DOTS = "(D => { LETTERS.forEach(l => { const p = ensureP(l), x = D[l] || {}; p.upstream = !!x.u; p.core = !!x.c; p.downstream = !!x.d; }); remember(); draw(); })"
NAMES = "[...document.querySelectorAll('#view .prbox')].map(b => [b.querySelector('.nm').textContent, (b.querySelector('.prnolic .prmk') || {}).textContent || null])"
async def body(pg, E, chk, w):
  await E("capsOf().forEach(c => { if (c.supplier) { delete c.supplier.hand_matrix; c.supplier.has_own_licence = true; } }); dnList().forEach(o => { if (o.name) { delete o.hand_matrix; o.has_own_licence = true; } }); remember()")
  await E(DOTS, {"R": {"c": 1}}); await pg.wait_for_timeout(400)
  t = await E("prepSteps().map(x => x.id)"); chk("nothing bound Upstream or Downstream, no party's Matrix binding: no Propagation", t, "prop" not in t)
  await E("dnList()[1].has_own_licence = false; remember()")
  await E(DOTS, {"R": {"c": 1}, "O": {"c": 1, "d": 1}}); await E("goId('prop')"); await pg.wait_for_timeout(800)
  t = await E(NAMES); nm = [x[0] for x in t]
  chk("Openness bound Downstream: every identified Operator and the unidentified box, no Supplier", t, "Tęczowe Krasnale" in nm and "Lunar Logistics" in nm and "General terms of sale" in nm and not any(x in nm for x in ("Sun Box", "Control Plane", "Lingo")))
  L = await r479.lanes(E)
  chk("an Operator with no licence: No licence on its spine, a Mismatch lane", [dict(t).get("Lunar Logistics"), L.get("Lunar Logistics")], dict(t).get("Lunar Logistics") == "No licence" and L.get("Lunar Logistics", [None])[0] == "Mismatch")
  await E("capsOf()[1].supplier.hand_matrix = " + r479.MX("{O:{c:1, d:1}}") + "; remember(); draw()"); await pg.wait_for_timeout(600)
  t = [x[0] for x in await E(NAMES)]
  chk("a licensed Supplier whose Matrix binds Openness Downstream appears; one with nothing either way does not", t, "Sun Box" in t and "Control Plane" not in t)
_prwalk.run("r490", body)
