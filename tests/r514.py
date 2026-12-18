# the suggested term for a Requirement: copyPanel in the first part of a party's card on Propagation
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT514")

UP = lambda ls: "(() => { LETTERS.forEach(l => { ensureP(l).upstream = %s.includes(l); }); remember(); })()" % repr(list(ls))
SETUP = """(() => { LETTERS.forEach(l => { const p = ensureP(l); p.upstream = ['S', 'O', 'G', 'A'].includes(l); p.core = l !== 'V'; });
  const cs = capsOf(), s = cs.find(c => c.name === 'Control Plane').supplier; s.hand_matrix = mxNorm(LETTERS.map(l => ({profile: l, upstream: false, core: ['S', 'O', 'A'].includes(l), downstream: ['A', 'V'].includes(l)})));
  cs.find(c => c.name === 'Astral Plane').supplier.name = 'Stellar';
  navigator.clipboard.writeText = t => { window.__copied = t; return Promise.resolve(); };
  delete S.deployment.propagation; remember(); goId('prop'); })()"""
PICK = "(nm => { prClose(); prPick(prParties().find(P => P.nm === nm || P.who === nm).id); })"
TERMS = """(() => [...document.querySelectorAll('#view .prdock .prcard .cdref')].map(p => ({part: p.closest('.prpart').classList.contains('mine') ? 'mine' : 'theirs', title: p.querySelector('.hd .t').textContent, cite: p.querySelector('.hd .cl').textContent,
  open: p.classList.contains('on'), exp: p.querySelector('.hd').getAttribute('aria-expanded'), help: p.querySelector('.help').textContent, txt: p.querySelector('.reftxt').textContent, after: p.previousElementSibling.className})))()"""
SKEL = """(sel => { const p = document.querySelector(sel), sk = e => e.tagName + '.' + [...e.classList].filter(c => !/^(cdrefp|cdnotp|prterm-)/.test(c) && c !== 'cdlit').sort().join('.') + '[' + ['role', 'tabindex', 'aria-expanded', 'aria-readonly', 'aria-multiline', 'aria-label', 'type'].map(a => a === 'aria-label' && !e.closest('.reftxt') && e !== p ? e.getAttribute(a) : a === 'aria-label' ? (e.hasAttribute(a) ? '*' : '') : e.getAttribute(a)).join(',') + '](' + (e.matches('.reftxt') ? '' : [...e.children].map(sk).join(' ')) + ')';
  const cs = e => { const c = getComputedStyle(e); return [c.borderTopWidth, c.borderTopColor, c.borderRadius, c.paddingTop, c.paddingLeft, c.fontFamily, c.fontSize, c.fontWeight, c.fontStyle, c.letterSpacing, c.textTransform, c.color, c.backgroundColor, c.lineHeight].join('|'); };
  return {sk: sk(p), st: [p, p.querySelector('.hd'), p.querySelector('.pm'), p.querySelector('.t'), p.querySelector('.cl'), p.querySelector('.help'), p.querySelector('.reftxt'), p.querySelector('.refcopy')].map(e => e ? cs(e) : null)}; })"""
T4 = "Throughout this agreement, Advisio shall hold the Profiles Sustainability, Openness, Governance, and Access as its own Commitments, under an AIC-DC licence issued for Control Plane. Its failure to hold any of them is a breach that entitles Orbit Works to end this agreement."
T2 = "Throughout this agreement, Advisio shall hold the Profiles Sustainability and Openness as its own Commitments, under an AIC-DC licence issued for Control Plane. Its failure to hold any of them is a breach that entitles Orbit Works to end this agreement."
T1 = "Throughout this agreement, Advisio shall hold the Profile Sustainability as its own Commitment, under an AIC-DC licence issued for Control Plane. Its failure to hold it is a breach that entitles Orbit Works to end this agreement."
TC = "Throughout this agreement, Advisio shall hold the Profiles Sustainability, Openness, Governance, and Access as its own Commitments, under AIC-DC licences issued for Control Plane and Astral Plane. Its failure to hold any of them is a breach that entitles Orbit Works to end this agreement."
TO = "Throughout this agreement, a Recipient that integrates Moon Box into its own product or service supplied onward shall hold the Profile Openness as its own Commitment, under an AIC-DC licence issued for that product or service. Its failure to hold it is a breach that entitles %s to end this agreement."
HELP = "Write your licence's Requirements into the agreement that governs the supply of Control Plane by Advisio to your Deployment."

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    async def terms(E, nm=None):
      if nm: await E(PICK + "('%s')" % nm)
      await asyncio.sleep(.5); return await E(TERMS)
    for w in (1440, 420):
      pg, E, er = await r479.page(b, w); await pg.emulate_media(reduced_motion="reduce"); await E(SETUP); await pg.wait_for_timeout(500)
      t = await terms(E, "Control Plane")
      chk("%d a Supplier, four Profiles required: one panel in the first part, under its lines, folded" % w, t, len(t) == 1 and t[0]["part"] == "mine" and "prrow" in t[0]["after"] and not t[0]["open"] and t[0]["exp"] == "false")
      chk("%d its title, UT.7.1, the line above the text" % w, t[0], t[0]["title"] == "Suggested term for your agreement with Advisio" and t[0]["cite"] == "UT.7.1" and t[0]["help"] == HELP)
      chk("%d the text, four Profiles, the Oxford comma" % w, t[0]["txt"], t[0]["txt"] == T4)
      n = await E("JSON.stringify(S.deployment.propagation || null)")
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/514 - built, a Supplier, folded, %d.png" % w)
      await pg.locator("#view .prdock .prcard .cdref .hd").click(); await pg.wait_for_timeout(500); t = await E(TERMS)
      chk("%d opened: the panel open, no answer changed" % w, [t[0]["open"], t[0]["exp"]], t[0]["open"] and t[0]["exp"] == "true" and await E("JSON.stringify(S.deployment.propagation || null)") == n)
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/514 - built, a Supplier, open, %d.png" % w)
      await pg.locator("#view .prdock .prcard .cdref .refcopy").click(); await pg.wait_for_timeout(300)
      t = await E("window.__copied"); chk("%d Copy gives the same characters as shown" % w, t, t == T4)
      mine = await E(SKEL + "('#view .prdock .prcard .cdref')")
      await E(UP("SO")); await pg.wait_for_timeout(500); t = await E(TERMS)
      chk("%d two Profiles: a and b, followed at once" % w, t and t[0]["txt"], t and t[0]["txt"] == T2)
      await E(UP("S")); await pg.wait_for_timeout(500); t = await E(TERMS)
      chk("%d one Profile: the Profile, its own Commitment, to hold it" % w, t and t[0]["txt"], t and t[0]["txt"] == T1)
      await E(UP("SOGA")); await E("(() => { capsOf().find(c => c.name === 'Astral Plane').supplier.name = 'Advisio'; remember(); })()"); t = await terms(E, "Control Plane")
      chk("%d a Supplier of two Capabilities: licences issued for both" % w, t and t[0]["txt"], t and t[0]["txt"] == TC)
      await E("(() => { capsOf().find(c => c.name === 'Astral Plane').supplier.name = 'Stellar'; remember(); })()")
      # no licence, Matrix not known, every line yes: the panel stands
      await E("(() => { delete capsOf().find(c => c.name === 'Control Plane').supplier.hand_matrix; remember(); })()"); t = await terms(E, "Control Plane")
      chk("%d a Matrix not known: the panel stands" % w, len(t), len(t) == 1 and t[0]["txt"] == T4)
      await E("(() => { capsOf().find(c => c.name === 'Control Plane').supplier.has_own_licence = false; remember(); })()"); t = await terms(E, "Control Plane")
      chk("%d no licence: the panel stands" % w, len(t), len(t) == 1 and t[0]["txt"] == T4)
      # nothing required of the party: no panel
      await E("(() => { const s = capsOf().find(c => c.name === 'Control Plane').supplier; s.has_own_licence = true; s.hand_matrix = mxNorm(LETTERS.map(l => ({profile: l, upstream: false, core: true, downstream: ['A'].includes(l)}))); remember(); })()")
      await E(UP("")); t = await terms(E, "Control Plane")
      chk("%d nothing required of the party: no panel" % w, t, t == [] and await E("document.querySelectorAll('#view .prdock .prcard>.prpart').length") == 1)
      await E(UP("SOGA"))
      # Operators
      await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); L.push({name: 'Orbit A', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}]}); remember(); })()")
      t = await terms(E, "Lunar Logistics")
      chk("%d an Operator under a shared agreement: Suggested term for API terms, the Operator's text" % w, t, len(t) == 1 and t[0]["title"] == "Suggested term for API terms" and t[0]["txt"] == TO % "Orbit Works")
      if SHOT: await pg.locator("#view .prdock .prcard .cdref .hd").click(); await pg.wait_for_timeout(400); await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/514 - built, an Operator, open, %d.png" % w)
      await pg.locator("#view .prdock .prcard .prpart.mine .prrow .seg button", has_text="yes").first.click(); await pg.wait_for_timeout(400)
      await pg.locator("#view .prdock .prshl", has_text="alone").first.click(); t = await terms(E)
      chk("%d answered alone: the contract with the Operator" % w, t, len(t) == 1 and t[0]["title"] == "Suggested term for the contract with Lunar Logistics" and t[0]["txt"] == TO % "Orbit Works")
      await pg.locator("#view .prdock .prshl", has_text="Use the answer").first.click(); await pg.wait_for_timeout(400)
      await E("(() => { const o = dnList().find(o => o && o.name === 'Lunar Logistics'); o.deals.push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-02'}); remember(); })()"); t = await terms(E, "Lunar Logistics")
      chk("%d under two agreements: one, after the last block, naming both (521)" % w, [x["title"] for x in t], [x["title"] for x in t] == ["Suggested term for API terms and Licence agreement"] and all(x["txt"] == TO % "Orbit Works" for x in t))
      t = await terms(E, "General terms of sale")
      chk("%d Unidentified Operators: as an Operator's agreement" % w, t, len(t) == 1 and t[0]["title"] == "Suggested term for General terms of sale" and t[0]["txt"] == TO % "Orbit Works")
      await E("(() => { window.__dp = S.decl.entries.deployer.legal_name; S.decl.entries.deployer.legal_name = ''; remember(); })()"); await pg.wait_for_timeout(500); t = await E(TERMS)
      chk("%d the Deployer's name missing: refFill's placeholder" % w, t and t[0]["txt"], t and t[0]["txt"] == TO % "[the Deployer]")
      await E("(() => { S.decl.entries.deployer.legal_name = window.__dp; remember(); })()")
      # the same panel as on Carrying the Licence, the words aside
      await E("prClose(); goId('agree')"); await pg.wait_for_timeout(500); await E("cdPanSet('cdrefp')"); await pg.wait_for_timeout(600)
      theirs = await E(SKEL + "('#view .cdref.cdrefp')")
      chk("%d the panel's DOM equals Carrying the Licence's, the words aside" % w, [mine["sk"], theirs["sk"]], mine["sk"] == theirs["sk"])
      chk("%d the panel's look equals Carrying the Licence's" % w, [x for x in zip(mine["st"], theirs["st"]) if x[0] != x[1]], mine["st"] == theirs["st"])
      errs += er; await pg.close()
    chk("no errors", errs, not errs)
    await b.close(); print("r514", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
