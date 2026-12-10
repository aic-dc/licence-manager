# SPDX-License-Identifier: Apache-2.0. Copyright 2026 AI Commons DC Working Group. See LICENSE and NOTICE.
"""Checks a website package against the machine-readable format of the Published Forms. Usage: python3 validate_published.py <unzipped package> [forms folder]"""
import json, sys, jsonschema
from referencing import Registry, Resource
root, forms = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "forms")
R = {n: json.load(open(f"{forms}/aic-dc-{n}.schema.json")) for n in ["index", "licence-record", "declaration"]}
reg = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in R.values()])
bad = 0
for name, f in [("licence-record", "website/licence-page/licence-record.json"), ("declaration", "website/licence-page/declaration.json"), ("index", "website/well-known/aic-dc")]:
    errs = list(jsonschema.Draft202012Validator(R[name], registry=reg, format_checker=jsonschema.FormatChecker()).iter_errors(json.load(open(f"{root}/{f}"))))
    bad += len(errs); print(name, "valid" if not errs else f"{len(errs)} errors")
    for e in errs[:8]: print("  ", list(e.absolute_path), e.message[:200])
n = open(f"{root}/website/licence-page/index.html").read().count('href="notation.html"'); print("page links the notation:", n)
import os; print("notation page:", os.path.exists(f"{root}/website/licence-page/notation.html"))
sys.exit(1 if bad or not n else 0)
