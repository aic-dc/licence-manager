import zipfile, subprocess, os, shutil, asyncio, sys
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
ok = True
for z in ["/tmp/pkg.zip", "/tmp/pkg2.zip"]:
    d = z[:-4] + "-x"; shutil.rmtree(d, ignore_errors=True); zipfile.ZipFile(z).extractall(d)
    r = subprocess.run([sys.executable, "validate_published.py", d], cwd=_os.path.join(_T, "..", "src"), capture_output=True, text=True); print(z, r.stdout.strip().replace("\n", " | ")); ok = ok and r.returncode == 0
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file:///tmp/pkg-x/website/licence-page/index.html"); await pg.click("text=How to read the notation"); await pg.wait_for_timeout(300)
        t = await pg.inner_text("body"); print("notation:", pg.url.endswith("notation.html"), "seven patterns:", all(w in t for w in ["the core only", "the full chain", "a neutral coordinator"]), "code example:", "AIC-DC-RS" in t, "no em dash:", "—" not in t)
        await pg.screenshot(path="/tmp/notation.png", full_page=True); print("errors:", errs)
import re, glob, json
for d in ["/tmp/pkg-x", "/tmp/pkg2-x"]:
    for f, want in [("/website/licence-page/declaration.json", "aic-dc-declaration"), ("/website/licence-page/licence-record.json", "aic-dc-licence-record"), ("/website/well-known/aic-dc", "aic-dc-index")]:
        sc = json.load(open(d + f)).get("schema", "")
        if not sc.endswith("/" + want + ".schema.json"): print("NO SCHEMA", d + f, sc); ok = False
    for f in glob.glob(d + "/website/licence-page/history/*.json"):
        if "schema" not in json.load(open(f)) and "declaration-" in f: print("NO SCHEMA", f); ok = False
for d in ["/tmp/pkg-x", "/tmp/pkg2-x"]:
    for f in glob.glob(d + "/website/**/*", recursive=True):
        if f.endswith((".json", ".html")) or f.endswith("aic-dc"):
            t = open(f, encoding="utf-8").read()
            if f.endswith(".html"): t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", t)
            hit = re.findall(r".{0,30}\byour?\b.{0,30}", t, re.I)
            if hit: print("YOU in", f, hit[:3]); ok = False
asyncio.run(m()); print("R121", "PASS" if ok else "FAIL")
