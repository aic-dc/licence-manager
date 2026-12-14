import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file://" + PAGE); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""()=>{
          const already = ["The Upstream Supplier's name", "Each Upstream Supplier", "an AI Capability", "AI Capabilities supplied", "Agreements with Recipients", "the Burdened Environment", "the Deliverable", "one Person", "a Volume Rule", "each Incident", "the Selected Area", "Each Area of the Selected Area", "a Downstream Operator", "the Profile Modules named", "an Envelope suspended or terminated"];
          const changed = already.filter(t => vocab(t) !== t).map(t => t + " -> " + vocab(t));
          const titles = []; const walk = o => { if (o && typeof o === "object") for (const k in o) { if (["title","description","x-ask","x-more"].includes(k) && typeof o[k] === "string") titles.push(o[k]); walk(o[k]); } };
          walk(DATA.SCHEMAS); const twice = titles.filter(t => vocab(vocab(t)) !== vocab(t)).slice(0, 5);
          const dbl = titles.map(vocab).filter(t => /Upstream Upstream|AI AI|Burdened Burdened|Carrying Carrying|Profile Profile|Scope Scope/.test(t)).slice(0, 5);
          return {changed, twice, dbl, n: titles.length};
        }""")
        print(r); ok = not r["changed"] and not r["twice"] and not r["dbl"]
        src = open(PAGE, encoding="utf-8").read()
        for s in ["The governance record", "an Upstream Supplier changed an AI Capability", "Bring the signed Deployment Declaration", "The signed Deployment Declaration (PDF)", ">The Commitments<", "the Profile Modules named", "on Downstream Operators", "\" Incident\" +", "Each Area of the Selected Area", "the means of finding Incidents", "Does this agreement regulate the uptake of the Deliverable consistent with the commitments of the Access Profile?", "consistent with the commitments of the Access Profile", "stands for one Person", "selects among Persons", "is not a Volume Rule", "the Person concerned", "an Envelope suspended or terminated", "each suspension or termination", "\"Terminated\""]:
            if s not in src: print("MISSING", s); ok = False
        for bad in ["a an ", "A an "]:
            if re.search(r"[\"' >]" + bad, src): print("ARTICLE", bad); ok = False
        print("errors:", errs); print("R160", "PASS" if ok and not errs else "FAIL")
asyncio.run(m())
