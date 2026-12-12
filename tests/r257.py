import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; draw();}""")
    await pg.wait_for_timeout(700); ok = True
    E = pg.evaluate
    g = await E("[...document.querySelectorAll('#steps li.grp')].map(g=>g.firstChild.textContent.trim())"); print("groups:", g); ok &= g == ["Deployment", "Licence", "Value Chain", "Deployment Scope", "Records", "Issue"]
    s = await E("steps().map(x=>x.id).join(' ')"); print("steps before any Profile:", s); ok &= s == "ident deployer caps recip rev choose map agree scope notes law declare scan decl publish"
    await E("goId('recip')"); await pg.wait_for_timeout(300); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    await pg.locator(".f.yn", has_text="supplied to anyone yet").get_by_role("button", name="no").click(); await pg.wait_for_timeout(250)
    await E("goId('rev')"); await pg.wait_for_timeout(300); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    await pg.locator(".f.yn", has_text="generate revenue").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(250)
    r = await E("[barred('R'), barred('V'), barred('A'), hasDown()]"); print("in development with revenue - R, V, A barred; downstream:", r); ok &= r[0] is None and r[1] is None and bool(r[2]) and r[3] is False
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    await pg.locator(".f.yn", has_text="generate revenue").get_by_role("button", name="no").click(); await pg.wait_for_timeout(250)
    r = await E("[!!barred('R'), !!barred('V')]"); print("no revenue - R, V barred:", r); ok &= r == [True, True]
    await E("S.moneyRevenue=true; S.supplied=true; S.supplyTo='external'; S.delivIsAI=false; S.hasUp=false; S.decl.entries.deployer.legal_name='City'; S.decl.entries.deployer.legal_form_and_registration='Municipality'; gateMoved(); draw()")
    await E("goId('choose')"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .mxd:not(.shut):not([data-k=core])').length, document.querySelector('#view .kicker').textContent]"); print("no party named - open party positions, title:", t); ok &= t == [0, "Profiles"]
    await E("S.hasUp=true; draw()"); await pg.wait_for_timeout(250)
    t = await E("[...document.querySelectorAll('#view .mxt tr[data-l]')].map(r=>r.querySelectorAll('.mxd:not(.shut):not([data-k=core])').length)"); print("Upstream Suppliers named - open party positions per row:", t); ok &= t == [1, 1, 1, 1, 1, 1]
    await E("S.delivIsAI=true; S.buildOn=true; draw()"); await pg.wait_for_timeout(250)
    t = await E("[...document.querySelectorAll('#view .mxt tr[data-l]')].map(r=>r.querySelectorAll('.mxd:not(.shut):not([data-k=core])').length)"); print("both named:", t); ok &= t == [2, 2, 2, 2, 2, 2]
    await E("['R','S','G'].forEach(l=>ensureP(l).core=true); ensureP('S').upstream=true; ensureP('G').downstream=true; draw()"); await pg.wait_for_timeout(200)
    s = await E("steps().map(x=>x.id).join(' ')"); print("steps with R, S and G held:", s)
    ok &= s == "ident deployer caps recip rev choose params map agree layer-material layer-contribution layer-information layer-economic layer-delivery prep-R prep-S prep-G notes law declare scan decl publish"
    await E("goId('params')"); await pg.wait_for_timeout(300)
    t = await E("[[...document.querySelectorAll('#view details.sec .ti')].map(x=>x.textContent), stepDone('params')]"); print("Parameters:", t); ok &= t == [["Reciprocity", "Sustainability", "Governance"], False]
    await E("const P=S.decl.entries.profiles; P.R.parameter_values={'the remittance rate':'5 per cent'}; PARAMS.modules.forEach(m=>{ if(['R','S'].includes(m.letter)) { P[m.letter].parameter_values={}; m.parameter_info.forEach(pi=>{ if(!pi.not_the_deployers_to_set) P[m.letter].parameter_values[pi.name]=pi.floor_text||'x'; }); } }); draw()")
    t = await E("[stepDone('params'), allMissing().filter(x=>x[0]==='params').length, allMissing().filter(x=>x[0]==='prep-R'&&/rate/.test(x[1])).length]"); print("Parameters set - done, left, rate asked in the record:", t); ok &= t == [True, 0, 0]
    names = await E("steps().filter(x=>x.id.startsWith('prep-')||x.id.startsWith('layer-')).map(shortT)"); print("names in the bar:", names); ok &= names == ["Material", "Contribution", "Information", "Economic", "Delivery", "Reciprocity record", "Sustainability record", "Governance record"]
    await E("S.deployment.ai_capabilities=[{name:'Bloom LM',version:'2',part:'answers',supplied:true,supplier:{name:'Bloom AI',has_own_licence:true,its_licence_page:'https://bloom.example/licence',watch_page:true}}]; goId('map')"); await pg.wait_for_timeout(300)
    await pg.route("https://bloom.example/**", lambda r: r.abort())
    await E("readParties([S.deployment.ai_capabilities[0].supplier])"); await pg.wait_for_timeout(800)
    await E("capPick(0)"); await pg.wait_for_timeout(300)
    c = await E("[document.querySelectorAll('#view .rrcard').length, document.querySelectorAll('#view .cmed .matrix.hand button.mk').length, /could not be read|Could not be read|Read from/.test(document.querySelector('#view .cmed').innerText)]"); print("map - old box, hand marks, the could-not-be-read line:", c)
    ok &= c == [0, 18, True]
    await pg.locator("#view .cmed button.mk[aria-label^='Openness: ']").nth(2).click(); await pg.wait_for_timeout(300)
    r = await E("[!!(S.decl.entries.profiles.O||{}).core, JSON.stringify(S.deployment.requirements_received), rrOpen('upstream supplier').length, stepDone('map')]"); print("Openness received - held, record, open, map done:", r)
    ok &= r[0] is False and r[1] == '[{"profile":"O","set_by":"Bloom AI","position":"upstream supplier","its_licence_page":"https://bloom.example/licence"}]' and r[2] == 1 and r[3] is True
    t = await E("[document.querySelectorAll('#view .cmed input[type=date]').length, /commits to|It runs from|Its licence requires/.test(document.querySelector('#view .cmed').innerText), allMissing().some(x=>x[0]==='map'&&/Openness received from Bloom AI/.test(x[1]))]"); print("no Requirement lines on the map, the date still asked before issuing:", t); ok &= t == [0, False, True]
    await E("S.deployment.requirements_received[0].runs_from='2027-01-01'; draw()"); await pg.wait_for_timeout(200)
    r = await E("[rrOpen('upstream supplier').length, stepDone('map'), JSON.stringify(formProblemsOf('deployment', mapKeys()))]"); print("with its date - open, map done, the map's own entries:", r); ok &= r == [0, True, "[]"]
    w = await E("document.querySelectorAll('#view .rrw').length"); print("warning lines under the record:", w); ok &= w == 0
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmed button.mk[aria-label^='Openness: ']").nth(2).click(); await pg.wait_for_timeout(300)
    r = await E("[S.deployment.requirements_received === undefined, !!(S.decl.entries.profiles.O||{}).core]"); print("taken out - record empty, Openness held:", r); ok &= r == [True, False]
    await E("S.deployment.supply_agreements=[{form:'Integration agreement',dealing:'the API',refers_to_licence:true}]; goId('agree')"); await pg.wait_for_timeout(300)
    c = await E("[...document.querySelectorAll('#view .rrcard .rrl')].map(l=>l.firstChild.textContent)"); print("agreement marks:", c); ok &= c == ["It carries your Requirement", "An operator under it requires of you"]
    await pg.locator("#view .rrcard .rrl", has_text="It carries").get_by_role("button", name="Governance").click(); await pg.wait_for_timeout(250)
    r = await E("JSON.stringify(S.reqMarks['dn:Integration agreement'])"); print("carried:", r); ok &= r == '{"G":true}'
    await pg.fill("#view .rrcard .rrop", "Gardenly"); await pg.press("#view .rrcard .rrop", "Tab"); await pg.wait_for_timeout(300)
    await pg.locator("#view .rrcard .rrl", has_text="An operator").get_by_role("button", name="Sustainability").click(); await pg.wait_for_timeout(300)
    r = await E("[JSON.stringify(S.deployment.requirements_received), allMissing().filter(x=>x[0]==='agree').map(x=>x[1])]"); print("received downstream:", r)
    ok &= r[0] == '[{"profile":"S","set_by":"Gardenly","position":"downstream operator"}]' and r[1] == ["Sustainability received from Gardenly: the date it runs from"]
    await E("goId('prep-G')"); await pg.wait_for_timeout(300)
    k = await E("document.querySelector('#view .kicker').textContent"); print("record title:", k); ok &= k == "The governance record"
    await E("ensureP('O').core=true; tidyP('O')"); a = await E("[atOf('identify'), atOf('choose-profiles'), atOf('require-of-others'), atOf('governance'), atOf('scope-layers'), stepSlug('caps'), stepSlug('prep-O')]"); print("addresses:", a)
    ok &= a == ["ident", "choose", "agree", "prep-G", "layer-material", "ai-capabilities", "operations-pack"]
    print("errors:", errs); print("r257", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
