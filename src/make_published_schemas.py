# SPDX-License-Identifier: Apache-2.0. Copyright 2026 AI Commons DC Working Group. See LICENSE and NOTICE.
"""Builds the machine-readable format of the Published Forms (UT.2.2, UT.5.1(b)) from the form files, so that the published
schemas and the forms the Manager asks with can never drift apart. Writes, into the forms folder:
  aic-dc-index.schema.json           - the document at /.well-known/aic-dc
  aic-dc-licence-record.schema.json  - the machine-readable version of one licence page (licence-record.json)
  aic-dc-declaration.schema.json     - the entries of the Deployment Declaration as executed (declaration.json)
Usage: python3 make_published_schemas.py <forms folder>"""
import json, sys, os, copy

src = sys.argv[1] if len(sys.argv) > 1 else "forms"
J = lambda f: json.load(open(os.path.join(src, f), encoding="utf-8"))
REL = J("release.json"); UT = REL["universal_terms"]
BASE = "https://aic-dc.net/published-forms/" + UT + "/"
PROPOSED = " The address under which this schema is published, and the name of its release, are proposals awaiting the decision of the Standard's editor."
DRAFT = "https://json-schema.org/draft/2020-12/schema"
NAMES = {"R": "Reciprocity", "S": "Sustainability", "O": "Openness", "G": "Governance", "A": "Access", "V": "Value"}


def public(s):
    """A form schema as it is published: the Manager's own asking keys (x-ask, x-gate, x-placeholder and the like) go;
    x-clause stays, since it says which clause each entry answers. Defaults go: a published record states what is, not what is offered."""
    if isinstance(s, dict):
        return {k: public(v) for k, v in s.items() if (not k.startswith("x-") or k == "x-clause") and k not in ("default", "examples")}
    if isinstance(s, list):
        return [public(v) for v in s]
    return s


def loosen_required(s):
    """The forms say what must be entered before the Declaration is signed; a record published while a Year of Operation is open
    carries only what has fallen due. The published schema checks shape and names, and leaves completeness to the clauses."""
    if isinstance(s, dict):
        s.pop("required", None); s.pop("minItems", None)
        for v in s.values(): loosen_required(v)
    elif isinstance(s, list):
        for v in s: loosen_required(v)
    return s


def dated(s):
    """UT.9.1: every entry of a list carries the date it applied from, and a closed one the date it ceased (the record keeps both)."""
    if isinstance(s, dict):
        if s.get("type") == "array" and isinstance(s.get("items"), dict) and "properties" in s["items"]:
            s["items"]["properties"].setdefault("applied_from", {"type": "string", "format": "date", "x-clause": "UT.9.1"})
            s["items"]["properties"].setdefault("ceased", {"type": "string", "format": "date", "x-clause": "UT.9.1"})
        for v in s.values(): dated(v)
    elif isinstance(s, list):
        for v in s: dated(v)
    return s


decl = public(J("declaration.schema.json"))
decl["properties"]["universal_terms"]["const"] = UT
for _l, _p in decl["properties"]["entries"]["properties"]["profiles"]["properties"].items(): _p["properties"]["module_version"]["const"] = REL["modules"][_l]
entries = decl["properties"]["entries"]["properties"]
signed = copy.deepcopy(decl["properties"]["signed"])
WORDS = ["the core only", "upstream and the core", "the core and downstream", "the full chain", "upstream only", "downstream only",
         "upstream and downstream, the core a neutral coordinator", "no position"]
letter = {"type": "string", "enum": list(NAMES)}
date = {"type": "string", "format": "date"}
ref = {"type": "string", "format": "uri-reference"}

dep = dated(loosen_required(public(J("deployment.form.schema.json"))))
dep["properties"]["evoked_parties"] = {"title": "Evoked Parties", "description": "Composed from the records, never entered: the classes the Deployment evokes, a party named only where no agreement with the Deployer carries it notice of the Declaration.", "x-clause": "UT.5.2(c), UT.2.19", "type": "array", "items": {"type": "object"}}
dep["properties"]["law_limits"] = {"title": "What a command of law requires withheld", "x-clause": "UT.0.6", "type": "array", "items": {"type": "object"}}
dep["properties"]["declarations"] = {"title": "The Deployment Declarations", "x-clause": "UT.5.2(a), UT.9.1", "type": "array", "items": {"type": "object", "additionalProperties": False, "properties": {"signed": date, "published": date, "document": ref, "data": ref}}}

profiles = {}
for l, n in NAMES.items():
    p = dated(loosen_required(public(J(f"profile-{l}.{REL.get('form_files', 'v1')}.form.schema.json"))))
    p["title"] = f"The records of {n} (AIC-DC-{l})"
    p["properties"]["currency"] = {"type": "string", "pattern": "^[A-Z]{3}$", "x-clause": "UT.3.3"}
    if l == "R":
        p["properties"]["first_allocation_period_ends_with"] = {"title": "The first Allocation Period ends with", "type": "string", "pattern": "^[0-9]{4}-Q[1-4]$"}
    if l == "V":
        for k in ("share_for_the_area", "share_for_the_world"): p["properties"]["areas_selected"]["items"]["properties"][k]["type"] = "number"
    if l == "G":
        p["properties"]["kept_by"] = {**{k: v for k, v in p["properties"]["kept_by"].items() if k != "const"}, "type": "string", "enum": ["the Governance Body", "the Deployer, until the Body first convenes; from then the Governance Body"]}
    profiles[l] = p

row = {"type": "object", "additionalProperties": False, "required": ["profile", "upstream", "core", "downstream"],
       "properties": {"profile": letter, "upstream": {"type": "boolean"}, "core": {"type": "boolean"}, "downstream": {"type": "boolean"}}}
declared = copy.deepcopy(row); declared["required"] = declared["required"] + ["in_words"]
declared["properties"].update(in_words={"type": "string", "enum": WORDS, "description": "The prose form of the pattern (Appendix B.3), which governs where a mark does not render (B.5)."},
                              module_version={"type": "string"}, parameter_values={"type": "object", "additionalProperties": {"type": "string"}})

record = {
    "$schema": DRAFT, "$id": BASE + "aic-dc-licence-record.schema.json",
    "title": "AIC-DC - the machine-readable version of one licence page",
    "description": "UT.5.1(b), UT.5.2, UT.5.3: what the licence page of one Deployment carries, and nothing else. Published Form of the release " + UT + ". Where it and the Deployment Declaration as executed differ, the Declaration governs.",
    "type": "object", "additionalProperties": False,
    "required": ["format", "universal_terms", "generated", "signed", "deployer", "deliverable", "published_at", "code", "matrix", "declared", "deployment", "profiles"],
    "properties": {
        "format": {"const": "aic-dc-licence-record"},
        "schema": {"type": "string", "format": "uri", "description": "The schema this record follows (A.5.2)."},
        "universal_terms": {"type": "string", "pattern": "^v[0-9.]+$"},
        "generated": {"type": "string", "format": "date-time"},
        "signed": signed,
        "issue": entries["issue"], "deployer": entries["deployer"], "deliverable": entries["deliverable"], "published_at": entries["published_at"],
        "code": {"type": "string", "pattern": "^AIC-DC(-R?S?O?G?A?V?)?$", "description": "UT.2.20: the letters of the Profiles held at the Core, in the order R S O G A V; the bare prefix where none is held at the Core."},
        "matrix": {"type": "array", "items": row, "description": "UT.2.22: the Deployment Matrix, a row for each Profile the Declaration states; a Profile not listed stands as a row of open positions."},
        "declared": {"type": "array", "items": declared, "description": "UT.5.2(b): the Matrix with each pattern's prose form, and, for a Profile held at the Core, its Module version and Parameters."},
        "earlier_declarations": {"type": "array", "items": {"type": "object"}, "x-clause": "UT.5.2(a), UT.9.1"},
        "final_declaration": {"type": "object", "x-clause": "UT.12", "properties": {"kind": {"type": "string"}, "ends": date, "shown": date, "document": ref}},
        "deployment": dep,
        "profiles": {"type": "object", "additionalProperties": False, "properties": profiles, "x-clause": "UT.5.2(d)"},
        "assurance": {"type": "array", "x-clause": "UT.5.2(e), UT.9.4", "items": {"type": "object", "properties": {"year_ending": {"type": "string"}, "profile": letter, "by": {"type": "string"}, "independent": {"type": "boolean"}, "file": ref}}},
        "marks": {"type": "object", "x-clause": "UT.1.5, UT.5.2(f)", "description": "Where a permission to use the marks is suspended, or independent assurance is not current: the notice this licence requires posted."},
        "ceased_entries": {"type": "object", "x-clause": "UT.9.1", "description": "Entries no longer current, each with the date from which it ceased, kept on the record."},
        "corrections": {"type": "array", "items": {"type": "object"}, "x-clause": "UT.9.1"},
        "earlier_states": {"type": "array", "items": {"type": "object", "properties": {"date": date, "data": ref}}, "x-clause": "UT.9.1"},
        "ended": {"type": "object", "x-clause": "UT.12"},
    },
}

declaration = {
    "$schema": DRAFT, "$id": BASE + "aic-dc-declaration.schema.json",
    "title": "AIC-DC Deployment Declaration as executed - its entries, machine-readable",
    "description": "UT.5.2(a), UT.3.1: the entries of the Deployment Declaration as executed. Published Form of the release " + UT + ". The signed document governs.",
    "type": "object", "additionalProperties": False, "required": ["form", "universal_terms", "entries"],
    "properties": {"form": {"const": "aic-dc-declaration"}, "schema": {"type": "string", "format": "uri", "description": "The schema these entries follow (A.5.2)."}, "universal_terms": {"type": "string"}, "entries": loosen_required(copy.deepcopy(decl["properties"]["entries"])), "signed": signed},
}

index = {
    "$schema": DRAFT, "$id": BASE + "aic-dc-index.schema.json",
    "title": "AIC-DC index - the document at /.well-known/aic-dc",
    "description": "UT.5.1(b): the Deployer's index of its Deployments and, for each, the entries of the Deployment Declaration as executed and the records the licence page carries, for crawling and comparison by any registry or party without prearrangement. One document per domain; a Deployer with several Deployments lists each. Published Form of the release " + UT + ".",
    "type": "object", "additionalProperties": False, "required": ["format", "format_version", "deployer", "deployments"],
    "properties": {
        "format": {"const": "aic-dc-index"},
        "format_version": {"const": "1"},
        "schema": {"type": "string", "format": "uri"},
        "deployer": {"type": "string", "minLength": 1, "description": "The Deployer's legal name, as its Declarations state it."},
        "generated": {"type": "string", "format": "date-time"},
        "deployments": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False,
            "required": ["deliverable", "code", "universal_terms", "page", "notation", "signed_declaration", "declaration", "record"],
            "properties": {
                "deliverable": {"type": "string"}, "code": record["properties"]["code"], "universal_terms": {"type": "string"},
                "page": {"type": "string", "format": "uri", "description": "The licence page (UT.5.1(a))."},
                "notation": {"type": "string", "format": "uri", "description": "The notation page the licence page links to (UT.5.1(a))."},
                "signed_declaration": {"type": "string", "format": "uri", "description": "The Deployment Declaration as executed, the signed document."},
                "declaration_url": {"type": "string", "format": "uri"}, "record_url": {"type": "string", "format": "uri"},
                "declaration": {"$ref": BASE + "aic-dc-declaration.schema.json"},
                "record": {"$ref": BASE + "aic-dc-licence-record.schema.json"},
            }}},
    },
}

for name, s in (("aic-dc-index", index), ("aic-dc-licence-record", record), ("aic-dc-declaration", declaration)):
    s["description"] += PROPOSED
    json.dump(s, open(os.path.join(src, name + ".schema.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(name, len(json.dumps(s)) // 1024, "KB")
