# The bar and the foot agree: in every state of the stress walk, a step's segment is "to do" or "done inq"
# exactly when its foot counts an entry (on Profiles, or shows the amber line for a dot that is an open item; a Commitment
# required by a Requirement received is a note, not an item, and its amber line is not compared). Steps with no counting foot, later or blocked steps are not compared.
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
STATES = r421.LC_STATES[:-1] + [
  ("a Requirement received upstream, no date", "(()=>{const s=S.deployment.ai_capabilities[2].supplier, k=partyKey(s); S.partyMx=S.partyMx||{}; S.partyMx[k]=S.partyMx[k]||{matrix:mxNorm([])}; S.partyMx[k].matrix.O.downstream=true; syncUpRR(); remember(); draw(); return JSON.stringify(S.deployment.requirements_received)})()"),
  ("no Deployment Revenue, Reciprocity and Value committed", "S.moneyRevenue=false; ensureP('R').core=true; ensureP('V').core=true; remember(); draw()"),
  r421.LC_STATES[-1]]
READ = """(()=>{const out=[]; const ids=steps().map(x=>x.id), at=S.at;
  for (const id of ids) { const b=document.querySelector('#steps button[data-step="'+id+'"]'); if (!b) continue; const li=b.closest('li'), c=li.className;
    if (/later|blocked/.test(c)) continue; S.at=id; draw(); const v=document.querySelector('#view'); const ps=[...v.querySelectorAll('p')].map(p=>p.textContent.trim());
    const amb=id==='choose' && ambSrc().some(x=>!String(x[1]).startsWith('rr:')) ? v.querySelector('.ambline') : null, warn=(amb && amb.textContent.trim()) || ps.find(t=>/ (entry is|entries are) still needed here\\./.test(t)), okl=ps.some(t=>t==='This step looks complete.');
    if (!warn && !okl) continue; window._bfN=(window._bfN||0)+1; const barOpen=!/\\bdone\\b/.test(c) || /\\binq\\b/.test(c);
    if (barOpen !== !!warn) out.push([id, c, warn || 'This step looks complete.', allMissing().filter(x=>x[0]===id).map(x=>x[1])]); }
  S.at=at; draw(); return out})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=os.environ.get("BF_PAGE") or r421.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    for nm, js in STATES:
      await E(js); await pg.wait_for_timeout(300)
      bad = await E(READ)
      for x in bad: print("MISMATCH", nm, "-", x[0], "- bar:", repr(x[1]), "- foot:", x[2], "- items:", x[3]); ok = False
    n = await E("window._bfN||0"); print("steps compared across the states:", n); ok &= n > 50
    print("errors:", errs); ok &= not errs
    print("bar and foot:", "agree" if ok else "FAIL")
    if not ok: sys.exit(1)
if __name__ == "__main__": asyncio.run(main())
