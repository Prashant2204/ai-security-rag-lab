# Sources, attribution and processing permissions

This is the human-readable source and permission ledger. [data/sources.json](../data/sources.json)
retains machine-readable source identities, paths, license evidence and historical approval
fields. This document consolidates the completed Phase 3.5 rights review and later
source/screenshot decisions; it does not grant new permissions or re-verify legal terms.
The current private runtime policy is enforced independently by exact identities in
`generation.prompts.LOCAL_INTERACTIVE_SOURCES` and by post-retrieval checks.

Application code and independent repository-authored documentation are [MIT](../LICENSE).
Third-party source material retains its own terms. A license grant, local-ingestion
approval, provider-transmission approval and public-release decision are separate.
Source publication of the application does not publish or license the local corpus.
Current residual risks and future release prerequisites are linked from [SECURITY](SECURITY.md)
and [BACKLOG B9](../BACKLOG.md#b9--public-service-and-source-release-prerequisites).

## Selected editions and exact identities

The current local corpus contains five PDFs and 912 chunks: 388 original OWASP,
114 NCSC and 410 NIST. The input files are separately supplied; none is distributed
with the repository. Preserve the manifest's paths, including `awasp-llm-top10`.
Raw Markdown snapshots and duplicate PDFs are not selected ingestion inputs.

| Source ID | Edition / title | Original PDF SHA-256 | Current normal interactive scope |
| --- | --- | --- | --- |
| `owasp-llm-top10` | OWASP Top 10 for LLM Applications, 2025 | `eee39216f0e6750fe08f11d17beb1b7e132557db3ed87dcd389cd3d035c4a4c1` | Authorized selected prose under existing private opt-in |
| `owasp-aisvs` | Artificial Intelligence Security Verification Standard, 1.01 | `4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43` | Authorized selected prose under existing private opt-in |
| `owasp-agentic-top10` | OWASP Top 10 for Agentic Applications, 2026 | `a2db94cd00b08e0b3a5e5b619afe024bdbcd74503111085705e4f3dd886fcb5c` | Authorized selected prose; attribution ambiguity retained |
| `ncsc-secure-ai` | Guidelines for secure AI system development, 1.0 | `f61a22f012a999fdb1d9d555f484648ddc53a40cbd4313985a4e1da09dde87f9` | Approved private Groq excerpts; NCSC branding chunks excluded |
| `nist-genai-profile` | NIST AI 600-1, Generative AI Profile, July 2024 | `6e73620ab6b64e90ef2c04bf0e0d6246185a2f4b1b13cab0df494496cff89b6a` | Approved private Groq excerpts; NIST contact-block chunk excluded |

Dated official-download checks on 2026-11-28/29 matched the three selected OWASP PDFs
byte-for-byte; the 2026-12-01 pilot verified NCSC/NIST bytes. Original acquisition dates
remain unknown. Some older manifest flags deliberately preserve earlier review states;
read their recorded dates together with this ledger rather than silently updating them.
Artifact sizes are 8,768,341 / 1,137,485 / 1,274,186 / 2,334,019 / 1,174,643 bytes
in the table's order. Identity checks establish which bytes were reviewed, not general
extraction fidelity, authenticity against a hostile local administrator or new rights.

## Permission history and current limits

- 2026-11-26: local development processing approved for the exact OWASP PDFs.
- 2026-11-28: the maintainer confirmed the intended Groq organization and Global ZDR
  and authorized exact-case private Phase 3.5 evaluations over selected public prose.
  The initial source-license recommendation was subsequently accepted for that scope;
  its old pending-approval list is not current operating policy.
- 2026-11-29: separately approved default-off private interactive processing extended
  the exact three OWASP source tuples to nonsensitive local questions/context/excerpts.
- 2026-11-30: two response screenshots and one application-only screenshot approved
  under the asset-specific terms below. No broader corpus/transcript publication grant.
- 2026-12-01: NCSC/NIST pilot approved for local extraction, chunking, embeddings and
  PostgreSQL only. Phase 7.3 and its repeat received separate process-local grants to
  transmit selected NCSC/NIST excerpts; those runs closed and did not alter normal
  interactive authorization or manifest permissions.
- Phase 7.5 initially kept these permissions. Authorized-source filtering limits interactive
  search before dense/BM25/exact-ID candidates; independent transmission checks still
  reject an unexpected unauthorized result. Offline evaluation retains all five sources.
- 2026-12-02: the maintainer reconfirmed Global ZDR and approved ongoing private Groq
  processing of eligible excerpts from the exact pinned NCSC and NIST PDFs above.
  Scope remains nonsensitive interactive requests and selected reusable prose. No corpus
  publication, full-PDF upload, training or other external processing was approved.
- 2026-12-08–09: the [bounded Phase 10.4 run](EVALUATION.md#phase-104--live-results-and-phase-10-decision)
  used the existing source scope and the maintainer's confirmation of Global ZDR
  and the Groq Free plan. That run granted no additional processing or publication rights.
- 2026-12-09: the maintainer approved the locked six-pair Phase 11.3 comparison
  within the existing private Groq Free scope. The [live run](EVALUATION.md#live-outcome-and-decision)
  stopped after two dispatches and its evaluation authorization is closed.
- 2026-12-09: the maintainer approved the locked Phase 11.4 comparison between
  GPT-OSS-120B and GPT-OSS-20B on the existing Groq Free scope. The
  [live run](EVALUATION.md#approved-live-model-comparison--2026-12-09) stopped
  after three dispatches and its evaluation authorization is closed. Sustained
  serving authorization remains unchanged.

The default provider source policy is empty outside explicit trusted startup/evaluation
policy. Questions, document text, metadata flags, credentials, imports and restarts cannot
self-authorize sources. New editions or changed PDF hashes do not inherit approval.
Private scope excludes full-PDF upload, training/fine-tuning, separately licensed assets,
public demos and broad transcript sharing. The local corpus, vectors, private evaluations
and notice-page renders stay outside Git. Keep original copyright/license/disclaimer
records with private evidence; authorization records must not retain credentials.

## Provider processing review

The following are **dated 2026-11-28 documentation findings and operator confirmations**,
not a fresh provider/legal/account audit. Current operating steps are in
[TECHNICAL_REFERENCE](TECHNICAL_REFERENCE.md#private-interactive-inference).
Do not treat historical published quotas or model capacity as an authorization or SLA.

| Topic | Recorded evidence and boundary |
| --- | --- |
| Model/structured output | [Groq models](https://console.groq.com/docs/models) recorded GPT-OSS-120B with 131,072 context / 65,536 maximum completion and strict JSON-schema support via [structured outputs](https://console.groq.com/docs/structured-outputs). Application caps remain lower; schema validity does not establish semantic support. |
| Organization quota | Published/maintainer-confirmed allowance was 30 RPM, 1,000 RPD, 8,000 TPM and 200,000 TPD. [Rate limits](https://console.groq.com/docs/rate-limits) are shared organization restrictions, not a model context window. No authenticated account check was performed. |
| Retention/ZDR | [Your data](https://console.groq.com/docs/your-data) described normally unretained inference content but reliability/abuse logs up to 30 days or longer if legally required. Global ZDR was operator-confirmed enabled on 2026-11-28 and reconfirmed for later runs, not independently queried. [Data controls](https://console.groq.com/settings/data-controls) disable retention-dependent features; metadata is still collected. |
| Cache/location | The recorded [Trust FAQ](https://trust.groq.com/faq) says ZDR does not disable supported automatic prompt caching; prefixes may remain in volatile memory for hours. The [DPA §8](https://console.groq.com/docs/legal/customer-data-processing-addendum) permits processing in the US and other operating countries; retained data was described as US GCP storage. No EU-only residency or no-processing guarantee is made. |
| Input rights/training | [Services agreement §4](https://console.groq.com/docs/legal/services-agreement) requires rights/licenses/permissions for submitted inputs; service processing is not ownership. The recorded FAQ states no training for Groq's own purposes; training needs separate permission. Review applicable negotiated terms separately. |
| AUP/model license | The harmless fixed-marker test targeted this application's instruction following, not external systems or provider abuse controls; no broad [AUP](https://console.groq.com/docs/legal/ai-policy) research exception was assumed. The [GPT-OSS model license](https://huggingface.co/openai/gpt-oss-120b) is Apache-2.0 and does not replace source licenses. |

The maintainer accepted external processing, location and caching caveats within the
private scope. Configure a backend-only key in that organization; readiness cannot
establish ZDR, retention, quota or provider authentication. Changed terms, sources or
release scope require review before broader use; this record is not legal certification.

## Source reuse and attribution

The scoped private-processing interpretation applies [CC BY-SA 4.0 §§1–3](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en)
and [CC's private-reuse guidance](https://creativecommons.org/faq/#if-cc-sa-licensed-content-is-included-in-a-database-does-the-entire-database-have-to-be-licensed-under-an-sa-license).
Private reuse does not force public release. Applying that distinction to nonpublic
service-only Groq processing was the reviewed project interpretation, not a CC ruling
about this provider. Groq's service permission is read subject to recipients' direct
CC license, not an unrestricted sublicense or project ownership of OWASP works.

Retain source title/edition, creator/project credit, public URL, exact PDF identity,
license URI, supplied copyright/warranty notices and modification history in the
source/evaluation ledger. Changes include selection, extraction, normalization and
chunking; generated answers are not source-authored or source-endorsed guidance.
No requirement to insert the entire ledger into each private model prompt was
established. [CC attribution guidance](https://wiki.creativecommons.org/Recommended_practices_for_attribution)
supports appropriate linked notices; private approval is not public publication approval.

### NCSC and NIST

NCSC's [Guidelines for secure AI system development](https://www.ncsc.gov.uk/collection/guidelines-secure-ai-system-development)
uses [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/),
reviewed on PDF page 20 and in official policy on 2026-12-01. Preserve **© Crown copyright
2023**, NCSC, CISA and the authoring international agencies, the public source/license
links and disclaimers; imply no endorsement. Photographs/infographics marked as third
party, logos and trademarks are not granted blanket reuse permission.

NIST's [Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) was reviewed against
PDF page 3 and the official [NIST reuse policy](https://www.nist.gov/open/license).
Retain title, **NIST AI 600-1**, July 2024, DOI, supplied disclaimers and authors:
Chloe Autio, Jesse Dunietz, Patrick Hall, Shomik Jain, Kamie Roberts, Reva Schwartz,
Martin Stanley and Elham Tabassi. Retain the recommended citation and **“Republished
courtesy of the National Institute of Standards and Technology.”** Identify modifications
and review separately copyrighted material. The recorded policy permits worldwide
reprinting/derivatives to the extent NIST holds rights; this is not a blanket worldwide
public-domain claim. Review of the stored text and provenance identified NCSC cover,
partner-logo and back-page branding. Interactive retrieval excludes chunks drawing body
or heading text from NCSC PDF pages 1, 2 or 20; offline keeps the originals. No separate
third-party reproduction credit was identified in NIST’s extracted text. References to
other works are bibliographic citations. The original source notices, credits and license
links remain in this ledger and manifest; source citations retain original titles, URLs
and page locators.

The NIST page 3 contact-block chunk
(`71edeb251f9be87c43c58359b4f3b11509831057be5a22a10a25adc646c92e0f`)
also stays local. Its public publisher email triggered the outbound email check.
The same chunk exclusion applies before interactive ranking and before transmission.
The original passage and source notice remain in the offline corpus.

### Screenshot publication record

The maintainer supplied three genuine captures on 2026-11-29 and approved publication
on 2026-11-30. Visual review found no visible credentials, personal/account information,
local paths or desktop chrome. Preparation removed metadata and used lossless PNG
compression without resampling or changing application pixels. The first two were
already partial response views; captions must describe excerpts, not complete safe answers.
[Prompt injection guidance](screenshots/prompt-injection-guidance.png) and
[least privilege and human approval](screenshots/least-privilege-human-approval.png)
retain native 1029 × 914 pixels. The [insufficient-evidence capture](screenshots/insufficient-evidence.png)
retains its 1009 × 554 content with ten
background pixels added on each side. Prepared sizes were 117,310 / 129,078 / 40,605
bytes. Originals were unchanged. The application-only insufficient-evidence image is
repository-authored MIT material, separately from the two response PNGs' CC terms.

The exact credits, notices, ambiguity disclosure and approved asset scope follow.
Their transfer preserves the existing publication conditions; it is not a new license
review or expanded release authorization.

### Exact OWASP publications and original notices

Fresh official downloads matched **all three SHA-256 hashes already recorded in
the manifest and Phase 3 review**. No corpus/source file was replaced. Files were
read and notice pages rendered only in a private temporary review directory.

| Source / edition | Credit and copyright to retain | Official publication and supplied notices |
| --- | --- | --- |
| OWASP Top 10 for LLM Applications **2025** | OWASP Foundation; OWASP GenAI Security Project and its project leads/contributors. No separate copyright-year line appears on the reviewed PDF license page; do not invent one from the website footer. | Start from the [official publication](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/). The [historical PDF download link](https://genai.owasp.org/download/43299/?tmstv=1731900559) redirects to an access gate. Verify downloaded bytes against the recorded hash above. PDF p.2 supplies CC BY-SA 4.0 and its informational/no-legal-advice/third-party-link disclaimer; the project-leads letter starts on PDF p.5. The PDF identifies Version 2025 and November 18, 2024; the webpage date is November 17. The v4.2.0a PDF build label is not a different content edition. |
| Artificial Intelligence Security Verification Standard **1.01** | The AISVS Project, its project leads, working-group members and community contributors. **Copyright © 2025-2026 The AISVS Project.** | [Edition directory](https://github.com/OWASP/AISVS/tree/main/1.01), [exact PDF and copyright page](https://raw.githubusercontent.com/OWASP/AISVS/main/1.01/dist/AISVS-1.01.pdf#page=6), [named credits/frontispiece](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x01-Frontispiece.md), [license including warranty disclaimer](https://github.com/OWASP/AISVS/blob/main/LICENSE.md). PDF p.6 identifies Version 1.01, 2026, the quoted copyright line and CC BY-SA 4.0; copyright/creator details continue in the linked frontispiece. |
| OWASP Top 10 for Agentic Applications **2026** | OWASP Foundation; OWASP Gen AI Security Project — Agentic Security Initiative and its leaders, entry leads, contributors and reviewers. No separate copyright-year line appears on the reviewed PDF license page. | [Publication](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/), [exact PDF](https://genai.owasp.org/wp-content/uploads/2026/11/OWASP-Top-10-for-Agentic-Applications-2026-12.6-1-1.pdf). Cover: Version 2026, December 2025; webpage: December 9, 2025. PDF p.2 supplies the license/disclaimer and conflicting attribution line; named acknowledgements start on PDF p.53. The upload path/filename does not change the cover edition. |

All three exact PDFs grant **CC BY-SA 4.0** for the reviewed material. Official
LLM/Agentic resource webpages also carry an OWASP Foundation site copyright footer;
that website footer is not evidence for assigning its year to a PDF. Direct official PDF links above were byte-checked in addition to reviewing the
publication/notice pages. Download-reader diagnostics are retained only in the
review record, rather than treated as licensing conditions.

### Applicable CC requirements and approved asset scope

[CC BY-SA 4.0 §§2–3](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en#s3)
permits sharing/reworking covered material, including commercially, subject to
attribution and other applicable conditions. Retain supplied creator/designated-party,
copyright, license and warranty-disclaimer notices; link the source and license,
identify modifications/prior modifications, and avoid implied endorsement or extra
restrictions. ShareAlike applies when protected expression is adapted. Under
§2(a)(4), a necessary technical format change alone is not an adaptation. This
review does not claim that all model answers, ideas or general security facts are
copyright adaptations or that source licenses clear unrelated third-party rights.

The 2026-11-30 publication used a conservative **CC BY-SA 4.0 asset license for the two historical response PNGs**,
covering only rights the project holds in those image adaptations/contributions and
retaining the source material's existing CC terms. This avoids relying on a final
copyright determination about the generated wording. The maintainer approved this asset choice; it is not a finding that CC necessarily
requires licensing every UI screenshot. Do not add DRM, a noncommercial condition or other additional
restrictions to those covered images.

This does **not** relicense application code, independent documentation or the
source repository as a whole. They retain MIT; third-party notices retain their
original terms. [CC's collection guidance](https://creativecommons.org/faq/#if-i-create-a-collection-that-includes-a-work-offered-under-a-cc-license-which-licenses-may-i-choose-for-the-collection)
permits separate component licenses. `insufficient-evidence.png` contains only the
user question and fixed application UI/notice, so no OWASP-derived answer license
is being added to that asset; repository-authored material remains MIT.

Approved scope by image:

- **Screenshot 1:** included with the common notice and LLM/AISVS
  credit rows above. The visible citations are LLM 2025 PDF pp.7–9 and AISVS 1.01
  PDF p.16. Describe it as a response excerpt, not a complete/evaluated-safe answer.
- **Screenshot 2:** included with the maintainer-approved documented ambiguity
  treatment below, the common notice and Agentic/AISVS credits above. Visible
  citations include Agentic 2026 PDF p.11 and AISVS 1.01 PDF pp.29/66. Publisher
  clarification would provide greater certainty; none has been obtained.
  Preserve the source-provided credit information through the linked original
  notices and named acknowledgements, rather than inventing a corrected notice.

### Screenshot publication notices

These notices apply to the two named historical response images. The README links
to the [screenshot publication record](#screenshot-publication-record) for their
CC BY-SA terms and source credits. Section 3(a)(2) permits reasonable linked
attribution. Keep original PDF, creator, and disclaimer links in the credit table above.

**Common notice for `prompt-injection-guidance.png` and
`least-privilege-human-approval.png`:**

> These two response screenshots are distributed under the Creative Commons
> Attribution-ShareAlike 4.0 International license:
> https://creativecommons.org/licenses/by-sa/4.0/ . This covers the project's
> copyright interests in the screenshot adaptations; third-party source material
> retains its original CC BY-SA 4.0 terms. Source titles, editions, project/creator
> credits, original notices and publication links are listed in the credit table
> above. Copyright © 2025-2026 The AISVS Project.
>
> Changes: source selection, PDF extraction/normalization and chunking, followed by
> model-generated paraphrasing displayed in the application. The supplied screenshots
> were cropped views when received; preparation removed metadata and applied
> lossless PNG compression without changing their application pixels. They show
> response excerpts, not complete transcripts. Generated answers are not authored
> or endorsed by OWASP. No OWASP, project-team or contributor endorsement is implied.
>
> Retained disclaimer notices: source guidance is general information, not legal
> advice; OWASP does not endorse linked third-party sites. The linked original
> source notices and CC BY-SA 4.0 Section 5 retain their warranty disclaimers and
> liability limitations. This source-derived material is supplied without warranties,
> subject to those original terms. No additional restrictions are imposed.
>
> Application source code and independent repository-authored documentation remain
> under MIT. This screenshot-specific notice does not change the application's license.

The LLM/AISVS rows apply to screenshot 1; Agentic/AISVS rows apply to screenshot 2.
The common AISVS copyright line is supplied verbatim. No unverified PDF copyright
year is created for LLM/Agentic material, and no complete contributor roster is
silently substituted for the linked published credits.

**Additional notice for screenshot 2 — approved ambiguity disclosure:**

> The Agentic PDF's attribution instructions name “OWASP Top 10 for LLMs - GenAI
> Red Teaming Guide.” The document actually used is OWASP Top 10 for Agentic
> Applications, Version 2026 (December 2025), from the OWASP Gen AI Security Project —
> Agentic Security Initiative. Both the original instruction and the actual document
> identity are retained here. The mismatch remains unclarified by the publisher;
> this notice records the inconsistency and does not claim a correction or waiver.

The PDF's clear document-level license grant supports a publication route under
its terms. Crediting the actual cover/project, retaining the conflicting instruction
and linking the original is the approved attribution approach, **not a
publisher-confirmed resolution**. The residual question is the publisher's intended
asset credit. Seek clarification from the project if that residual ambiguity is
unacceptable; this review sends no external message and grants no new source rights.

The maintainer's approval governs this repository's release decision; it is not an
additional permission requirement for downstream CC licensees. The three historical
PNGs remain in `docs/screenshots/`. No full PDF, corpus, model artifact or license-page
rendering is added to the repository.

### Live Security Advisor preview

The [maintainer-supplied capture](screenshots/security-advisor-live.png) shows an
excerpt of a Groq-generated answer about prompt-injection defenses. All three
visible citations refer to PDF page 8 of *OWASP Top 10 for Large Language Model
Applications*, 2025 edition. Credit the OWASP Foundation and the OWASP GenAI
Security Project, including the project leads and contributors.
[Original publication](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/) ·
[Edition and original notices](#exact-owasp-publications-and-original-notices)

The screenshot is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
for the project's contributions to the adaptation. The source retains its
original terms and disclaimer. The displayed answer paraphrases retrieved
guidance. The project makes no claim of OWASP authorship or endorsement.
Preparation removed EXIF and text metadata from the supplied 1031 × 885 image
without changing its pixels or color encoding.

### Synthetic README previews

These previews were captured from the v0.1.0 application in Chrome using
the [loopback browser fixture](../backend/tests/browser_smoke_server.py). They
use [repository-authored passages](../backend/app/generation/__main__.py) and
[synthetic snapshots](../backend/tests/analyst_fixtures.py). The former Advisor preview used
mock generation. For the Analyst capture, the browser fixture ran with its
Analyst mock adapter disabled. This exercised the default deterministic path
with the synthetic Mock replay cohort. The displayed timings are fixture values.

| Image | Visible content |
| --- | --- |
| [Former Security Advisor preview](screenshots/security-advisor-synthetic.png) | Advisor response excerpt with one expanded citation to an authored synthetic passage |
| [Analytics Dashboard](screenshots/analytics-dashboard-mock.png) | Mock replay summary and chart panels, including unavailable reported token counts |
| [Performance Analyst](screenshots/performance-analyst-mock.png) | Deterministic analysis of the mock snapshot and its recorded facts |

These are browser screenshots of repository-authored UI and fixture content
under [MIT](../LICENSE). The captures were cropped at UI boundaries and checked
for visible private content and embedded metadata. No real corpus excerpts,
provider responses, credentials or private operational data are included.

## Historical record

Full dated review text is preserved at [commit 7afab22](https://github.com/Prashant2204/ai-security-rag-lab/blob/7afab22/docs/PHASE_3_5_EVALUATION_PLAN.md) and the [original screenshot review](https://github.com/Prashant2204/ai-security-rag-lab/blob/7afab22/docs/TECHNICAL_REFERENCE.md#screenshot-publication-review). Private attribution ledgers remain under ignored `data/evaluation/phase3-5/`; nothing is published from those reports.
