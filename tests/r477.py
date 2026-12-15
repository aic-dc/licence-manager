import asyncio, os, shutil, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r442
SHOT = os.environ.get("SHOT477")
# Downstream Operators sync through the same code as the Component Map, and the walk is the map's own sync walk run on that step
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    vids = await r442.run(b, "dnop", chk, errs, SHOT, "477")
    if SHOT:
      for k, nm in (("all", "477 - built, Operators sync all.webm"), ("one", "477 - built, Operator sync one.webm")):
        if vids.get(k): shutil.move(vids[k], os.path.join(SHOT, nm))
      for k in ("all", "one"): shutil.rmtree(os.path.join(SHOT, "_v" + k + "dnop"), ignore_errors=True)
    print("errors:", errs); ok &= not errs
    print("r477", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
