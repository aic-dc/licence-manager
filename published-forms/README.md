# Published Forms of the AIC-DC Clauses

These files are **Published Forms** of the AIC-DC Clauses (UT.2.2): the formats and notation the Clauses fix for a Deployment's licence page and its machine-readable version. They belong to the release of the Clauses they serve, here the draft Standard v0.9, which is not yet released.

They are copied here beside the tool that produces them. **They are not Apache-licensed code.** Under UT.17.11 of the Clauses they may be copied, adapted and republished freely and without permission; that confers no right in the name Deployment Commitments, the AIC-DC mark, the names and letters of the Profiles, or the graphical form of the Deployment Matrix.

| File | What it is |
|---|---|
| `aic-dc-index.schema.json` | the document at `/.well-known/aic-dc` on the Deployer's domain (UT.5.1(b)) |
| `aic-dc-licence-record.schema.json` | the machine-readable version of one licence page |
| `aic-dc-declaration.schema.json` | the entries of the Deployment Declaration as executed |
| `notation.html` | how to read the AIC-DC notation, linked from every licence page (UT.5.1(a)) |
| `example-well-known-aic-dc.json` | an illustration of the document at `/.well-known/aic-dc`; not a real Deployer |

The Declaration template the page fills (`src/declaration-template.docx`) is a Published Form too.

The schemas are generated from the form files in `src/forms` by `src/make_published_schemas.py`, and the notation page by the built page itself, so that what the tool asks and what is published cannot drift apart.
