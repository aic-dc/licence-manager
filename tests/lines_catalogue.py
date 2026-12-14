"""Writes the catalogue of every warning and foot line, by step, in the bar's order.

Run by tests/run_all.sh. It writes `.briefs/Lines - every warning and foot line, by step.md`
when the folder `.briefs` is beside `tests` (a working copy), and always prints the line count.
FOOT_FORMS gives each step's foot lines as patterns, {n} for a number, for the walk r421."""
import os, re, sys

COUNT = "{n} entries are still needed here. You can go on and come back."
COUNT1 = "1 entry is still needed here. You can go on and come back."
OK = "This step looks complete."
LATER = "Not yet included in this version of the Licence Manager."
AMBER = ["Something here no longer fits your answer in another step.",
         "Something here no longer fits your answers in another step.",
         "Something here no longer fits your answers in other steps."]
NOCAP = "Without an AI Capability this is not a Deployment under the Standard, and no licence can be issued for it (UT.2.8)."

def counted(where="the step's open entries"):
  return [("foot", [COUNT1, COUNT], "some of " + where + " are still empty or not yet valid"), ("foot", [OK], "nothing is open in the step")]

# (id, name, [(kind, [forms], condition)])
STEPS = [
  ("ident", "Deliverable", counted()),
  ("deployer", "Deployer", counted() + [
    ("foot", ["A Related Party cannot take the role named above. Name another, and the step goes on."], "the party named in a role is a Related Party")]),
  ("caps", "AI Capabilities", counted() + [
    ("foot", ["As answered under AI Capability, this step cannot lead to a licence."], "AI Capability is answered no (the words AI Capability are a link to the question)"),
    ("band card", [NOCAP + " See the answer under AI Capabilities."], "on the warning before the Deployment band's name, while AI Capability is answered no"),
    ("bar", ["the step's segment amber"], "AI Capability is answered no")]),
  ("recip", "Recipients", counted()),
  ("rev", "Revenue", counted() + [
    ("foot", ["All previous entries are needed before you can go on."], "an entry of the Deployment band is still open")]),
  ("choose", "Profiles", counted("the Profiles' entries (no Commitment or Requirement yet; a Profile not open to the Deployment)") + [
    ("foot", AMBER[:1], "any dot is amber, all from one answer in one other step"),
    ("foot", AMBER[1:2], "dots are amber from several answers, all in one other step"),
    ("foot", AMBER[2:], "dots are amber from answers in several other steps"),
    ("dot card", ["Closed by your answer under Supply of the Deliverable: the Deliverable is not being supplied yet. The Deployment can commit to this Profile once the Deliverable starts reaching its Recipients (A.2.1)."], "Access, Commitment, while Supply of the Deliverable is answered no"),
    ("dot card", ["Closed by your answer under Revenue: the Deployment does not realize Deployment Revenue. The Deployment can commit to this Profile once it realizes Deployment Revenue ({l}.2.1)."], "Reciprocity or Value, Commitment, while Revenue is answered no"),
    ("dot card", ["Closed by your answer under External Supplier: no AI Capability involved in this Deployment comes from an external party, so there are no Upstream Suppliers in the Standard's sense. The Deployment can require this Profile upstream once there is at least one Upstream Supplier (UT.2.16)."], "Upstream Suppliers, while External Supplier is answered no"),
    ("dot card", ["{Suppliers} does not hold this Profile. The Requirement of Upstream Suppliers cannot be set while you deal with it (UT.7.4).", "{Suppliers} do not hold this Profile. The Requirement of Upstream Suppliers cannot be set while you deal with them (UT.7.4)."], "Upstream Suppliers, while a Supplier on the Component Map does not hold the Profile by its Matrix"),
    ("dot card", ["Closed by your answer under The Deliverable as an AI Capability: the Deliverable is not an AI Capability, so there can be no Downstream Operators in the Standard's sense (UT.2.17)."], "Downstream Operators, while The Deliverable as an AI Capability is answered no"),
    ("dot card", ["Closed by your answer under Supply of the Deliverable: the Deliverable is not being supplied yet. The Deployment can require this Profile downstream once the Deliverable starts reaching its Recipients (UT.2.17)."], "Downstream Operators, while Supply of the Deliverable is answered no"),
    ("dot card", ["Closed by your answer under Building on the Deliverable: no external party builds the Deliverable into their product or service, so there are no Downstream Operators in the Standard's sense. The Deployment can require this Profile downstream once there is at least one Downstream Operator (UT.2.17)."], "Downstream Operators, while Building on the Deliverable is answered no"),
    ("dot card", ["{agreements and Operators}: … The Requirement of Downstream Operators cannot be set while you deal with it/them (UT.7.4)."], "Downstream Operators, while a ticked agreement is Pre-existing or a named Operator does not hold the Profile"),
    ("dot card", ["{Parties} require(s) this Profile of you (UT.7.5). It is held once it is a Commitment here."], "Commitment, empty, while a Requirement received names the Profile"),
    ("dot card, added", ["This position no longer fits your earlier answers; empty it."], "under a closed card's text, on a filled amber dot not from UT.7.4"),
    ("bar", ["the step's segment amber"], "the step is done and holds open items (in question)")]),
  ("params", "Parameters", counted()),
  ("pubpage", "Licence Page", [("foot", ["The URL is still needed. You can go on and come back."], "the URL is empty"), ("foot", [OK], "the URL is given")]),
  ("map", "Component Map", counted() + [
    ("foot", [NOCAP + " At least one AI Capability is needed before you can go on."], "no AI Capability on the map (UT.2.8 is a citation)"),
    ("bar", ["the step's segment amber"], "no AI Capability on the map")]),
  ("agree", "Agreements with Recipients", counted() + [
    ("bar", ["the step's segment amber"], "an Access answer stops the way to a licence"),
    ("band card", ["As answered in Agreements with Recipients, this cannot lead to a licence."], "on the warning before the Value Chain band's name, while an Access answer stops it")]),
  ("dnop", "Downstream Operators", counted() + [
    ("note", ["Pre-existing: a Requirement of Downstream Operators cannot be set until this agreement is renewed or varied with its term (UT.7.4)."], "a ticked agreement is Pre-existing"),
    ("note", ["No Operator named; the agreement stands for them."], "a ticked agreement names no Operator")]),
  ("scope", "Deployment Scope", [("closed", [LATER], "on the band's clock and each of its segments")]),
  ("records", "Records (Reciprocity, Sustainability, Governance records, Licence Notes, Limits of law)", [("closed", [LATER], "on the band's clock and each of its segments")]),
  ("declare", "Declaration", [("foot", [], "no foot line")]),
  ("scan", "Sign", [("foot", [], "no foot line")]),
  ("decl", "Check the scan", [("foot", [], "no foot line")]),
  ("publish", "Publish", [("toast", ["Not yet: complete what is still open first (listed above)."], "Publish is pressed while entries are open")]),
]

def foot_forms():
  return {i: [f for k, fs, c in L if k == "foot" for f in fs] for i, n, L in STEPS}

def matches(step, text):
  text = text.strip()
  for f in foot_forms().get(step, []):
    if re.fullmatch(re.escape(f).replace(r"\{n\}", r"\d+"), text): return True
  return False

def write(path=None):
  out = ["# Lines - every warning and foot line, by step", "",
         "Written by `tests/lines_catalogue.py`, run by `tests/run_all.sh`. In the bar's order; for each line its exact words, every form, and when it shows.", ""]
  n = 0
  for i, name, L in STEPS:
    out += ["## " + name, ""]
    for k, fs, c in L:
      if not fs: out.append("- *" + k + "*: " + c); continue
      for f in fs: out.append("- *" + k + "*: " + f + " - when " + c); n += 1
    out.append("")
  here = os.path.dirname(os.path.abspath(__file__)); b = os.path.join(here, "..", ".briefs")
  if path is None and os.path.isdir(b): path = os.path.join(b, "Lines - every warning and foot line, by step.md")
  if path: open(path, "w").write("\n".join(out) + "\n")
  print("lines catalogue:", n, "lines")
  return n

if __name__ == "__main__":
  write()
