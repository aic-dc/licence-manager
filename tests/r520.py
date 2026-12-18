# the suggested terms say shall hold, and an Operators' agreement governs the supply to the Downstream Operators
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r514
sup = lambda who, ls, caps: "Throughout this agreement, %s shall hold the Profile%s as its own Commitment%s, under %s. Its failure to hold %s is a breach that entitles Orbit Works to end this agreement." % (who, ("s " if len(ls) > 1 else " ") + ox(ls), "s" if len(ls) > 1 else "", ("AIC-DC licences issued for " if len(caps) > 1 else "an AIC-DC licence issued for ") + ox(caps), "any of them" if len(ls) > 1 else "it")
opr = lambda ls: "Throughout this agreement, a Recipient that integrates Moon Box into its own product or service supplied onward shall hold the Profile%s as its own Commitment%s, under an AIC-DC licence issued for that product or service. Its failure to hold %s is a breach that entitles Orbit Works to end this agreement." % (("s " if len(ls) > 1 else " ") + ox(ls), "s" if len(ls) > 1 else "", "any of them" if len(ls) > 1 else "it")
ox = lambda a: " and ".join(a) if len(a) < 3 else ", ".join(a[:-1]) + ", and " + a[-1]
ALL = ["Sustainability", "Openness", "Governance", "Access"]
DN = lambda ls: "(() => { LETTERS.forEach(l => { ensureP(l).downstream = %s.includes(l); }); remember(); draw(); })()" % repr(list(ls))
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await pg.emulate_media(reduced_motion="reduce"); await E(r514.SETUP); await wait(400)
  async def at(nm): await E(r514.PICK + "('%s')" % nm); await wait(400)
  async def seen(say, txt, helps=None):
    t = (await E(r514.TERMS))[0]; chk("%d %s: the text" % (w, say), t["txt"], t["txt"] == txt and "shall hold" in txt and "holds" not in t["txt"])
    if helps: chk("%d %s: the line" % (w, say), t["help"], t["help"] == helps)
    await E("window.__copied = null"); await pg.locator("#view .prcard .cdref .hd").first.click(); await wait(200); await pg.locator("#view .prcard .cdref .refcopy").first.click(); await wait(150); c = await E("window.__copied"); chk("%d %s: Copy gives the same characters" % (w, say), c == txt, c == txt); await E("prTermFold()"); await wait(100)
  SL = "Write your licence's Requirement%s into the agreement that governs the supply of %s by Advisio to your Deployment."
  await at("Control Plane"); await seen("a Supplier, four Profiles", sup("Advisio", ALL, ["Control Plane"]), SL % ("s", "Control Plane"))
  await E(r514.UP("S")); await wait(400); await seen("a Supplier, one Profile", sup("Advisio", ALL[:1], ["Control Plane"]), SL % ("", "Control Plane"))
  await E("capsOf().find(c => c.name === 'Astral Plane').supplier.name = 'Advisio'; remember()"); await at("Control Plane"); await seen("two Capabilities, one Profile", sup("Advisio", ALL[:1], ["Control Plane", "Astral Plane"]))
  await E(r514.UP("SOGA")); await wait(400); await seen("two Capabilities, four Profiles", sup("Advisio", ALL, ["Control Plane", "Astral Plane"]), SL % ("s", "Control Plane and Astral Plane"))
  TO = "Write your licence's Requirement%s into %s, the agreement that governs the supply of Moon Box to the Downstream Operators."
  for nm, ag in (("Lunar Logistics", "API terms"), ("General terms of sale", "General terms of sale")):
    await E(DN("O")); await at(nm); await seen(nm + ", one Profile", opr(["Openness"]), TO % ("", ag))
    await E(DN("SO")); await at(nm); await seen(nm + ", two Profiles", opr(["Sustainability", "Openness"]), TO % ("s", ag))
  await E("prClose(); goId('agree')"); await wait(500)
  for ls, nms in (("O", ["Openness"]), ("SO", ["Sustainability", "Openness"])):
    await E(DN(ls)); await wait(300); t = await E("document.querySelector('#cdtrmp .reftxt').textContent"); chk("%d Carrying the Licence, %d: the same text" % (w, len(ls)), t, t == opr(nms))
    await E("window.__copied = null; cdPanSet('cdtrmp')"); await wait(500); await pg.locator("#cdtrmp .refcopy").click(); await wait(150); c = await E("window.__copied"); chk("%d ... and Copy gives it" % w, c == t, c == t); await E("cdPanSet(null)"); await wait(200)
if __name__ == "__main__": _prwalk.run("r520", body, (1440, 420))
