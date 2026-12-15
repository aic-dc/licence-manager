import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
def run(name, body, widths=(1440,)):
  async def main():
    async with async_playwright() as p:
      b = await p.chromium.launch(); ok = [True]; allerr = []
      def chk(n, got, cond):
        print(("" if cond else "XX ") + n + ":", got); ok[0] &= bool(cond)
      for w in widths:
        pg, E, errs = await r479.page(b, w)
        await body(pg, E, chk, w)
        allerr += errs; await pg.close()
      print("errors:", allerr); ok[0] &= not allerr
      print(name, "PASS" if ok[0] else "FAIL")
  asyncio.run(main())
