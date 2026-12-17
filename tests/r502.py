# Propagation's lead, as ruled
import os, sys
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
LEAD = "Commitments meeting Requirements along the value chain."
async def body(pg, E, chk, w):
  await E("goId('prop')"); await pg.wait_for_timeout(600)
  t = await E("(() => { const l = document.querySelector('#view .kicker + .lead'); return [document.querySelector('#view .kicker').textContent, l.textContent, l.querySelectorAll('a, .term, [tabindex], [role=button], abbr, dfn').length]; })()")
  chk("%d - the lead reads as ruled, character for character, no word a link or a term" % w, t, t == ["Propagation", LEAD, 0])
  t = await E("/where the dots meet|whether the agreements carry them/.test(document.body.innerText + document.documentElement.innerHTML)")
  chk("%d - the old text nowhere in the page" % w, t, t is False)
_prwalk.run("r502", body, (1440, 420))
