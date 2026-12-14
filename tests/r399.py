import asyncio, json, os, re
import jsonschema
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
PF = os.path.join(_T, "..", "published-forms")
SHOT = os.environ.get("SHOT399")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R399'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O', core:true}])}}];
  _e.published_at={domain:'flowers.example', page:'https://flowers.example/aic-dc/'}; remember(); gateMoved(); goId('choose');}"""
AGS = [{"form": "General terms of sale", "dealing": "Moon Box to consumers", "carriage": "referenced"},
       {"form": "Reseller agreement 2024", "dealing": "Moon Box to resellers", "carriage": "to_notify"},
       {"form": "Enterprise agreement with the City", "dealing": "Moon Box to the City of Utrecht", "carriage": "notified", "notified_on": "2026-12-16"}]
CELL = "(()=>{const b=document.querySelector('#view tr[data-l=\"R\"] button.mxd[data-k=\"upstream\"]'); return {shut: b.classList.contains('shut'), amber: b.classList.contains('amber'), on: b.getAttribute('aria-checked')}})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1500}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await E(SETUP); await pg.wait_for_timeout(700)
      # UT.7.4
      t = await E(CELL); chk("%d - OpenAI without R: the Upstream cell for Reciprocity barred" % w, t, t["shut"] and t["on"] == "false")
      await pg.locator('#view tr[data-l="R"] button.mxd[data-k="upstream"]').click(force=True); await pg.wait_for_timeout(300)
      t = await E("[!!(S.decl.entries.profiles.R||{}).upstream, (document.querySelector('.clcard.mxcard')||{}).textContent||'']")
      chk("%d - turning it on is refused, the card names OpenAI" % w, t, t[0] is False and "OpenAI does not hold this Profile. The Requirement of Upstream Suppliers cannot be set while you deal with it (UT.7.4)." in t[1])
      if SHOT: await pg.screenshot(path=SHOT + "/399 - built, Reciprocity barred upstream, %d.png" % w)
      await E("clClose(); capsOf()[1].supplier.hand_matrix = mxNorm([{profile:'O', core:true}, {profile:'R', core:true}]); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E(CELL); chk("%d - OpenAI holding R, not yet answered: the cell can be set" % w, t, not t["shut"])
      await pg.locator('#view tr[data-l="R"] button.mxd[data-k="upstream"]').click(); await pg.wait_for_timeout(400)
      t = await E("[!!(S.decl.entries.profiles.R||{}).upstream, mapOpen().map(x=>x.t)]"); chk("%d - set; the map asks OpenAI's agreement" % w, t, t[0] is True and "OpenAI: whether your agreement makes holding Reciprocity a term (UT.7.4)" in t[1])
      await E("goId('map')"); await pg.wait_for_timeout(500); await E("supPick(supKey({name:'OpenAI'}))"); await pg.wait_for_timeout(700)
      q = pg.locator('#view .cmsupopen .cm74[data-l="R"]')
      t = [await q.locator(".qt").evaluate("e=>e.childNodes[0].textContent"), await E("(document.querySelector('#view .cmsupopen .cmst')||{}).textContent")]
      chk("%d - the box asks, To do until answered" % w, t, t == ["Does your agreement with OpenAI make holding Reciprocity a term, ending the agreement if it is not held?", "To do"])
      await q.get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(400)
      t = await E("[(capsOf()[1].supplier.ut74||{}).R, (document.querySelector('#view .cmsupopen .cmst')||{}).textContent, mapOpen().length]"); chk("%d - answered yes: Done" % w, t, t == [True, "Done", 0])
      if SHOT: await pg.locator("#view .cmsupopen").screenshot(path=SHOT + "/399 - built, the Supplier's question, %d.png" % w)
      t = await E("record().deployment.ai_capabilities[1].supplier"); chk("%d - the answer stays in the tool" % w, t, "ut74" not in t)
      await pg.locator('#view .cmsupopen .cm74[data-l="R"]').get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
      await E("goId('choose')"); await pg.wait_for_timeout(400)
      t = await E(CELL); u = await E("[allMissing().filter(x=>x[0]==='choose'&&/UT\\.7\\.4/.test(x[1])).length, signCount().n > 0, canGo('map'), canGo('agree')]")
      chk("%d - set first, then answered no: in conflict, listed before issue, issue blocked; the map still open" % w, [t, u], t["amber"] and t["on"] == "true" and u == [1, True, True, True])
      if SHOT: await pg.screenshot(path=SHOT + "/399 - built, Reciprocity in conflict, %d.png" % w)
      await E("ensureP('R').upstream=false; tidyP('R'); capsOf()[1].supplier.ut74={R:true}; remember(); draw()"); await pg.wait_for_timeout(300)
      # the agreements, the notice
      await E("ags => { S.deployment.supply_agreements = ags.map(a=>({...a})); remember(); goId('agree'); }", AGS); await pg.wait_for_timeout(900)
      t = await E("[...document.querySelectorAll('#view .cdcol>[data-i] > .k')].map(k=>k.innerText)"); chk("%d - the kind lines" % w, t, t == ["CARRYING AGREEMENT", "PRE-EXISTING AGREEMENT", "PRE-EXISTING AGREEMENT"])
      t = await E("[document.querySelector('#view .kicker').textContent, document.querySelector('#view .lead').textContent, document.querySelector('#view .cdadd').textContent]")
      chk("%d - the step's names" % w, t, t == ["Agreements with Recipients", "Agreements under which the Deliverable is supplied to the Recipients.", "+ Add an agreement"])
      t = await E("(()=>{const p=document.querySelector('#view .cdnotp'); return p ? [p.querySelector('.t').textContent, p.querySelector('.hd .cl').textContent, p.querySelector('.help').textContent, p.querySelector('.reftxt').textContent] : null})()")
      want = "To [Party]: Flowers B.V. has issued an AIC-DC licence for Moon Box, Licence Code %s, published at https://flowers.example/aic-dc/. You take up Moon Box under [the agreement] as a Recipient under that licence. Nothing in your agreement changes by this notice; the reference to the licence will be written into it when it is next renewed or varied." % (await E("stateOf(S).code"))
      chk("%d - the notice panel, filled" % w, t, t == ["The notice to each party to a Pre-existing Agreement", "UT.0.5", "Put the party's name and the agreement in place of [Party] and [the agreement].", want])
      t = await E("(()=>{const r=document.querySelector('#view .cdrefp').getBoundingClientRect(), n=document.querySelector('#view .cdnotp').getBoundingClientRect(); return n.top >= r.bottom - 1 && Math.abs(n.left - r.left) <= 1})()"); chk("%d - under the reference panel" % w, t, t)
      if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/399 - built, Agreements with Recipients, %d.png" % w, full_page=True)
      seen = []
      for st in ("ident", "deployer", "caps", "recip", "rev", "choose", "params", "pubpage", "map", "agree", "declare", "publish"):
        await E("goId('%s')" % st); await pg.wait_for_timeout(250); seen.append([st, await E("/Carrying Document|Deployment Code|Deployment Matrix|running at issue/i.test(document.body.innerText)")])
      chk("%d - no old name visible on any step" % w, [x for x in seen if x[1]], not any(x[1] for x in seen))
      await E("goId('agree')"); await pg.wait_for_timeout(400)
      await E("S.deployment.supply_agreements.forEach(a => a.carriage = 'referenced'); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("!!document.querySelector('#view .cdnotp')"); chk("%d - no pre-existing agreement: no notice panel" % w, t, t is False)
      await E("ags => { S.deployment.supply_agreements = ags.map(a=>({...a})); remember(); draw(); }", AGS); await pg.wait_for_timeout(300)
      if w == 1440:
        # the clauses
        t = await E("['UT.0.5','UT.2.27','UT.0.6','UT.0.7'].map(c=>{ const a=document.createElement('a'); a.textContent=c; document.body.append(a); clOpen(a, true); const k=document.querySelector('.clcard'); const out=k?k.textContent:''; clClose(); a.remove(); return out; })")
        cl = json.load(open(os.path.join(_T, "..", "src", "clause-text.json")))
        plain = lambda c: re.sub(r"[*]", "", cl[c][1]).split("\n")[0][:60]
        chk("the cards open with the masters' text; UT.0.6 reads Relation to law", [x[:90] for x in t], all(plain(c)[:40] in x for c, x in zip(["UT.0.5", "UT.2.27", "UT.0.6", "UT.0.7"], t)) and "Relation to law" in t[2] and "Pre-existing Agreements" in t[0])
        t = await E("[SCHEMAS.deployment.properties.law_limits['x-clause'], SCHEMAS.deployment.properties.withheld['x-clause']]"); chk("the limits of law cite UT.0.6, withholding UT.0.7", t, t[0] == "UT.0.6" and t[1].startswith("UT.0.7"))
        # the record
        rec = await E("record()")
        sa = rec["deployment"]["supply_agreements"]
        chk("the record's agreement lines", sa, [{k: v for k, v in a.items() if k != "applied_from"} for a in sa] == [{"form": "General terms of sale", "dealing": "Moon Box to consumers"}, {"form": "Reseller agreement 2024", "dealing": "Moon Box to resellers", "pre_existing": True}, {"form": "Enterprise agreement with the City", "dealing": "Moon Box to the City of Utrecht", "pre_existing": True, "notice_given_on": "2026-12-16"}] and "refers_to_licence" not in json.dumps(rec))
        SUB = lambda sc: sc["properties"]["deployment"]["properties"]["supply_agreements"]
        NEW = json.load(open(os.path.join(PF, "aic-dc-licence-record.schema.json"))); OLD = json.load(open(os.path.join(_T, "record-v0.9.16.schema.json")))
        V = lambda sc, x: [e.message[:120] for e in jsonschema.Draft202012Validator(SUB(sc), format_checker=jsonschema.FormatChecker()).iter_errors(x)]
        er = V(NEW, sa); chk("the agreement lines validate under v0.9.17", [er, rec["schema"]], not er and rec["schema"].endswith("/v0.9.17/aic-dc-licence-record.schema.json") and NEW["$id"].endswith("/v0.9.17/aic-dc-licence-record.schema.json"))
        oldsa = [{"form": "General terms of sale", "dealing": "Moon Box to consumers", "refers_to_licence": True}, {"form": "Reseller agreement 2024", "dealing": "Moon Box to resellers", "refers_to_licence": False, "reason_if_not": "Signed in 2024"}]
        er = V(OLD, oldsa); chk("a record of v0.9.16 still validates under its own schema, at its own address", [er, OLD["$id"]], not er and OLD["$id"].endswith("/v0.9.16/aic-dc-licence-record.schema.json"))
        er = V(NEW, oldsa); chk("the new schema does not take the old line", len(er), len(er) > 0)
        er = V(NEW, [{"form": "x", "dealing": "y", "notice_given_on": "2026-12-16"}]); chk("a date of notice needs a Pre-existing Agreement", len(er), len(er) == 1)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r399", "PASS" if ok else "FAIL")
asyncio.run(main())
