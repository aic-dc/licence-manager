# Third-party components

Every component that is not this project's own code, where it sits, and the licence it comes under. The licence texts are in `licenses/`, and the Apache License is `LICENSE`.

| Component | Version | Where | Used for | Licence |
|---|---|---|---|---|
| PDF.js (Mozilla Foundation) | 3.11.174 | `src/pdf.min.js`, `src/pdf.worker.min.js`, carried inside the built page | reading the signed Deployment Declaration a team brings back, without a connection | Apache License 2.0 |
| Lora (The Lora Project Authors), renamed AICDC Serif | 3.008, Latin subset | `src/aicdc-serif-regular.woff2`, inside the built page | the serif type of the page | SIL Open Font License 1.1; *Lora* is a Reserved Font Name, so the subset carries another name |
| DM Mono (The DM Mono Project Authors) | 1.000, subsets | `src/dm-mono-regular.woff2`, `src/dm-mono-medium.woff2`, inside the built page | clause references and figures | SIL Open Font License 1.1 |
| DejaVu Sans (Bitstream, Tavmjong Bah, DejaVu) | 2.37, six glyphs | `src/marks.woff2`, inside the built page and the licence pages it builds | the circles of the Deployment Matrix and the tick boxes | Bitstream Vera and Arev font licences |
| Source Sans 3 (Adobe), renamed AICDC Sans | Latin and Latin Extended subsets | `src/aicdc-sans-*.woff2`, inside the built page | the sans type of the page: controls, labels, lists | SIL Open Font License 1.1; *Source* is a Reserved Font Name, so the subsets carry another name |
| Robert Delaunay, *Rythme n° 1, décoration pour le Salon des Tuileries*, 1938 (Musée d'Art moderne de Paris, AMVP 2574) | details | `src/rythme-n1-cover.jpg`, `src/rythme-n1-strip.jpg`, `src/rythme-n1-mini.jpg`, inside the built page | the cover and the strip over the screens | public domain; a faithful reproduction carries no copyright of its own (Directive (EU) 2019/790, Article 14) |
| Source Serif 4 and Source Sans 3 (Adobe) | 4.004 and 3.052, subsets | embedded in `src/declaration-template.docx` and in the Word file the page produces | the type of the Declaration for signing | SIL Open Font License 1.1; *Source* is a Reserved Font Name |

Not third-party, and not under the Apache License: the AI Commons wordmark (`src/ai-commons-wordmark.svg`) and the AIC-DC mark (`src/favicon.svg`), which are marks (see `NOTICE`), and the Published Forms (`published-forms/`, `src/declaration-template.docx`), which come under UT.17.11 of the AIC-DC Clauses.

The tests use Playwright and, for one fixture, nothing else: they are not part of the page.
