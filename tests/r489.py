# Propagation with one side only
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
BAR = "prepSteps().map(x => x.id)"
SIDES = "[!!document.querySelector('#view .prd>.prcol.up'), !!document.querySelector('#view .prd .prjk'), !!document.querySelector('#view .prd>.prcol.dn'), document.querySelectorAll('#view .prd .prbox.down').length, document.querySelectorAll('#view .prd .prbox.up').length]"
async def body(pg, E, chk, w):
  await E("S.delivIsAI = false; S.deployment.downstream_operators = []; remember(); gateMoved && gateMoved(); goId('prop')"); await pg.wait_for_timeout(800)
  t = await E(BAR); chk("the Deliverable not an AI Capability: no Downstream Operators, Propagation there", t, "dnop" not in t and "prop" in t)
  t = await E(SIDES); chk("the Suppliers and the jacket only", t, t[0] and t[1] and not t[2] and t[4] >= 2)
  await E("S.delivIsAI = true; capsOf().forEach(c => { c.supplied = false; delete c.supplier; }); remember(); draw()"); await pg.wait_for_timeout(300)
  await E("""(() => { cdAgs().length || cdAgs().push({kind:'Licence agreement', form:'Licence agreement', dealing:'Moon Box to integrators', carriage:'referenced'}); S.deployment.downstream_operators = [{name:'Tęczowe Krasnale', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-01'}]}]; remember(); goId('prop'); })()"""); await pg.wait_for_timeout(800)
  t = await E(SIDES); chk("with Operators and no Supplier: the jacket and the Operators only", t, not t[0] and t[1] and t[2] and t[3] >= 1)
_prwalk.run("r489", body)
