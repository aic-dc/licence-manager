# The Manager level with the Clauses as amended: produces or provides, the Open Envelope as Access's Parameter, a Capability's role, the versions; a licence kept under the Parameter's earlier name opens with nothing lost
import json, os, re, subprocess, sys, zipfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT529")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OLD, NEW = "the per-person Allowance", "the Open Envelope"
GONE = [("Does the Deployer produce this", r"Does the Deployer produce this"), ("the Deployment produces, alone", r"the Deployment produces(?! or provides)"), (OLD, re.escape(OLD)), ("produces the Deliverable", r"produces the Deliverable"), ("Its part in the Deployment", r"Its part in the Deployment")]
# the Standard's own sentences, carried as they stand
OWN = ["use and disposal of the Deliverable the Deployment produces, from its leaving", "is turned into what the Deployment produces: the rules"]
def texts():
  for top in ("src", "published-forms", "docs/index.html"):
    p = os.path.join(ROOT, top); fs = [p] if os.path.isfile(p) else [os.path.join(d, f) for d, _, n in os.walk(p) for f in n]
    for f in fs:
      if f.endswith(".docx"): yield f, re.sub(r"<[^>]+>", "", zipfile.ZipFile(f).read("word/document.xml").decode())
      elif f.endswith((".js", ".css", ".html", ".json", ".py", ".md", ".svg")): yield f, open(f, encoding="utf-8").read()
# a licence as an earlier version kept it: the name in the values, the stash, the issues and the marks of what was read
KEEP = """async ([id, v, old]) => { const o = JSON.parse(JSON.stringify({...S, id})), p = {module_version: 'v0.9.17', upstream: false, core: true, downstream: false, parameter_values: {[old]: v}}; for (const k of Object.keys(o)) if (k[0] === '_') delete o[k];
  o.decl.entries.profiles = {A: p}; o.decl.entries.deliverable = id; o.stash = {A: {[old]: v}}; o.changes = {['profiles.A.parameter_values.' + old]: 'x'}; o.diffs = [{k: 'profiles.A.parameter_values.' + old, was: v, now: v}]; o.history = {records: [{date: '2026-12-01', record: {declared: [{profile: 'A', parameter_values: {[old]: v}}]}}], issues: [{date: '2026-12-01', entries: {profiles: {A: p}}}], scans: {}};
  o.changed = '2026-12-10T10:00:00.000Z'; const d = await store.dir.getDirectoryHandle(id, {create: true}), path = WORK.split('/'); let at = d; for (const x of path.slice(0, -1)) at = await at.getDirectoryHandle(x, {create: true}); const w = await (await at.getFileHandle(path[path.length - 1], {create: true})).createWritable(); await w.write(JSON.stringify(o)); await w.close(); return JSON.stringify(o); }"""
RAW = "async id => (await (await store.read(id, WORK)).text())"
SEEN = "([o, n]) => { const j = JSON.stringify(S), a = S.decl.entries.profiles.A.parameter_values; return {v: a[n], old: j.includes(o), stash: S.stash.A[n], ch: Object.keys(S.changes || {}), diffs: (S.diffs || []).map(x => x.k), rec: S.history.records[0].record.declared[0].parameter_values[n], iss: S.history.issues[0].entries.profiles.A.parameter_values[n], flag: '_envelope' in S, on: allowanceOn()}; }"
def whole(t, v): P = "profiles.A.parameter_values." + NEW; return t["v"] == t["stash"] == t["rec"] == t["iss"] == v and not t["old"] and t["ch"] == [P] and t["diffs"] == [P] and not t["flag"] and t["on"] == (v != "unlimited")
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout
  if w == 1440:
    left = [(n, os.path.relpath(f, ROOT)) for f, t in texts() for n, r in GONE if re.search(r, t.replace(OWN[0], "").replace(OWN[1], ""))]; chk("no old wording left in src, published-forms or docs", left, not left)
    d = dict(texts()); tpl = [t for f, t in d.items() if f.endswith(".docx")][0]
    chk("the Declaration template, paragraph 1 and Schedules 1 and 2", len(tpl), "to produce or provide the product or service named in Schedule 1" in tpl and "The product or service that the Deployment produces or provides (the" in tpl and NEW + ":" in tpl)
    J = lambda f: json.load(open(os.path.join(ROOT, f), encoding="utf-8")); cap = J("src/forms/deployment.form.schema.json")["properties"]["ai_capabilities"]["items"]["properties"]; chk("the key part keeps its name under the new title", cap["part"]["title"], cap["part"]["title"] == "Its role in the Deployment")
    for n in ("declaration", "index", "licence-record"): a, b = J("src/forms/aic-dc-%s.schema.json" % n), J("published-forms/aic-dc-%s.schema.json" % n); chk("the published copy of %s is the generated one, at v0.9.18" % n, b["$id"], a == b and "/v0.9.18/" in b["$id"])
    import jsonschema; from referencing import Registry, Resource
    R = [J("published-forms/aic-dc-%s.schema.json" % n) for n in ("index", "declaration", "licence-record")]; er = [e.message[:120] for e in jsonschema.Draft202012Validator(R[0], registry=Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in R])).iter_errors(J("published-forms/example-well-known-aic-dc.json"))]; chk("the published example is valid under them", er, not er)
    note = open(os.path.join(ROOT, "published-forms/notation.html"), encoding="utf-8").read().strip(); chk("the notation page is the built page's own", len(note), note == (await E("notationHTML(REL.universal_terms)")).strip())
    C = J("src/clause-text.json"); t = {k: C[k][1] for k in ("UT.2.8", "UT.2.23", "A.5.1")}; chk("the Clauses' text as amended", {k: v[:80] for k, v in t.items()}, "produces or provides" in t["UT.2.8"] and "role in the Deployment" in t["UT.2.23"].replace("*", "").replace("deployment", "Deployment") and NEW in t["A.5.1"].replace("*", ""))
  t = await E("[document.querySelector('.appcorner .cver').textContent, document.querySelector('.appcorner .cver').title]"); chk("%d the foot: the versions" % w, t, t[0] == "v0.9.18" and "Universal Terms v0.9.18" in t[1] and "Access v0.9.16" in t[1])
  t = await E("aiQuestion().querySelector('.lab').textContent"); chk("%d the question" % w, t, t.startswith("Does the Deployer produce or provide this Deliverable by developing, putting to work, or supplying one or more AI Capabilities?"))
  t = await E("SCHEMAS.declaration.properties.entries.properties.deliverable.title"); chk("%d the Deliverable's title" % w, t, t.endswith(" that the Deployment produces or provides"))
  await E("S.at = 'deployer'; draw()"); await wait(300); t = await E("document.querySelector('#view').textContent"); chk("%d the help under Legal name (529)" % w, None, "The legal actor that produces or provides the Deliverable and will be bound by the Deployment Declaration." in t)
  if w == 1440 and SHOT: await pg.screenshot(path=os.path.join(SHOT, "529 - built, 1440.png"))
  await E("remember(); saveNow()"); await wait(300)
  for nm, v in (("Kept with an Allowance", "500 queries per month"), ("Kept unlimited", "unlimited")):
    lic = "%s %d" % (nm, w); raw = await E(KEEP, [lic, v, OLD]); chk("%d %s: kept under the earlier name" % (w, nm), raw.count(OLD), raw.count(OLD) >= 6)
    await E("id => openLicence(id)", lic); t = await E(SEEN, [OLD, NEW]); chk("%d ... opens with its value under the new name, everywhere it stood" % w, t, whole(t, v))
    await wait(1200); f = await E(RAW, lic); chk("%d ... and is kept so on the drive, the earlier name no longer written" % w, f.count(NEW), OLD not in f and "_envelope" not in f and json.loads(f)["decl"]["entries"]["profiles"]["A"]["parameter_values"] == {NEW: v})
    c1 = json.loads(f)["changed"]; await E("id => openLicence(id)", lic); await wait(900); c2 = json.loads(await E(RAW, lic))["changed"]; chk("%d ... once: opened again, nothing is written" % w, [c1, c2], c1 == c2)
    await E("goId('params')"); await wait(400); await E("document.querySelectorAll('#view details.sec').forEach(d => d.open = true)")
    t = await E("[document.querySelector('#view .allow .prow>span').textContent, [...document.querySelectorAll('#view .allow input[type=radio]')].map(x => x.checked), [...document.querySelectorAll('#view .allow textarea')].map(x => x.value)]"); chk("%d ... the Parameters step shows it" % w, t, t[0] == "The Open Envelope" and (t[1] == [True, False] if v == "unlimited" else t[1] == [False, True] and t[2] == ["500 queries", "month"]))
    # an exported copy brought in
    await E("([raw]) => bringIn(new File([raw], 'saved.json', {type: 'application/json'}))", [raw]); await wait(500); t = await E(SEEN, [OLD, NEW]); chk("%d ... a copy exported before reads the same way when brought in" % w, t, whole(t, v)); await wait(700); f = await E(RAW, await E("S.id")); chk("%d ... and is kept so" % w, f.count(NEW), OLD not in f)
  # set aside without being opened: the earlier name is not written back
  lic = "Set aside %d" % w; await E(KEEP, [lic, "unlimited", OLD]); await E("id => markAside({id}, true)", lic); f = await E(RAW, lic); chk("%d set aside unopened: kept under the new name" % w, f.count(NEW), OLD not in f and "_envelope" not in f and json.loads(f).get("hidden"))
  # a Declaration signed on the earlier document
  t = await E("""async old => { const was = pdfLib, L = [['A    Access', 'AIC-DC Access Module v0.9.17'], ['☐ Upstream', '☒ Core', '☐ Downstream'], [old + ': 500 queries per month'], ['SCHEDULE 3'], ...Array.from({length: 24}, (_, i) => ['filler ' + i])];
    pdfLib = async () => ({getDocument: () => ({promise: Promise.resolve({numPages: 1, getPage: async () => ({getTextContent: async () => ({items: L.flatMap((r, i) => r.map((s, k) => ({str: s, transform: [1, 0, 0, 1, 50 + k * 150, 780 - i * 14]})))})})})})}); try { const r = await readScan(new Uint8Array(4)); return r && r.entries.profiles.A; } finally { pdfLib = was; } }""", OLD)
  chk("%d a signed Declaration on the earlier document: its value read under the new name" % w, t, t and t["core"] and t["parameter_values"] == {NEW: "500 queries per month"})
_prwalk.run("r524", body, (1440, 420))
