# a Requirement received has no yes/no, only Match or Mismatch, and never makes To do
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
REC = "(() => [...document.querySelectorAll('#view .prwin .prrow[data-dir=\"received\"]')].map(r => [(r.querySelector('.seg') ? r.querySelector('.seg').getAttribute('aria-label') : (r.querySelector('.prmk').getAttribute('aria-label') || '').replace(/: (Match|Mismatch|Matrix not known)$/, '')), (r.querySelector('.prmk') || {}).textContent, !!r.querySelector('.seg, input')]))()"
async def body(pg, E, chk, w):
  await r479.opn(pg, E, "Tęczowe Krasnale")
  t = await E(REC)
  chk("Tęczowe Krasnale's Access, received: no yes/no, Match or Mismatch, <Profile>, required of you by <party>", t, t and all(not x[2] and x[1] in ("Match", "Mismatch") and x[0].endswith(", required of you by Tęczowe Krasnale") for x in t))
  await r479.yes_all(pg, E)
  t = await E("[prSt(prParties().find(p => p.who === 'Tęczowe Krasnale')), JSON.stringify(S.deployment.propagation || {})]")
  chk("with every own Requirement answered yes, the received one makes no To do; nothing stored for it", t, t[0] in ("ok", "mis") and ":received" not in t[1] and '"A:' not in t[1].split("o:tęczowe krasnale")[-1].split("}")[0])
  t = await E("document.querySelectorAll('#view .prwin .prrow input[type=date], #view .prwin .prrow .dayf').length > 0"); chk("no date asked", t, t is False)
_prwalk.run("r481", body)
