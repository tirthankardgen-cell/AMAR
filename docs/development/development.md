# Immortals development log

This is the project's append-only development and decision history. All agents
must read it before work and update it in the same commit as every change.
Repository changes before this log existed remain in Git and dated validation
reports. They have not been reconstructed as invented timestamped entries.

## Entry format

```text
Date: YYYY-MM-DD
Time: HH:MM:SS +05:30 (Asia/Calcutta)
Author:
Changed paths:
What changed:
Why the change was needed:
Why this decision was made:
Validation: command, target, result, dated evidence
Known gaps / risks:
Rollback / recovery:
```

Use actual times and specific decisions. Include document edits, BOM updates,
renames, deletions, configuration, tests and deployments. Preserve earlier
entries and append corrections. Never include secrets or patient information.

## 2026-11-17 — Documentation organization and mandatory logging

- **Date:** 2026-11-17.
- **Time:** 21:11:51 +05:30 (Asia/Calcutta), initial consolidation.
- **Author:** Codex, at the project owner's request.
- **Changed paths:** root README/AGENTS; `docs/README.md`; planning master and
  status links; hardware index/BOM folders; development structure, log and
  organization record; `tools/project/check_workspace.py`; standalone website
  README/AGENTS and development log. Exact moves are recorded in
  [the move manifest](organization/2026-11-17-moves.json).
- **What changed:** moved the latest master into `docs/planning`, grouped three
  distinct BOM workbooks and the supplied print checklist under
  `docs/hardware/bom`, removed two root navigation-only duplicates, repaired
  active references, and added one documentation hub. Added this log and
  mandatory append-only logging rules for all agents, including the independent
  website repository. Retained earlier workbooks as explicitly dated history.
- **Why the change was needed:** important project documents and purchasing
  workbooks were scattered across the root and generated-output directories.
  The owner needs an auditable record to investigate future bugs and decisions.
- **Why this decision was made:** one documentation hub and stable filenames
  make current files discoverable. Comparing contents, rather than relying on
  similar names, avoids deleting unique supplier research, formulas or safety
  notes. Runtime manuals and release snapshots remain component-local because
  they are shipped with the corresponding deployment. They are indexed centrally.
- **Source differences:** the supplied 17 November print checklist adds automatic
  BP inflation parts and a priced-item total of INR 11,408.40, with unpriced items
  excluded. The latest editable spreadsheet was saved earlier on 17 November,
  retains the earlier manual-pneumatic BP alternatives, and reports INR 10,535.48.
  These are different deliverables, not byte-identical copies. Both originals
  are preserved and their roles are explained in the BOM index. No workbook or
  PDF content was altered during organization. Earlier 16 November validation
  remains attached to its original costing; it does not verify the later files.
- **Pre-existing work preserved:** retained the owner's uncommitted 16 November
  design/milestone changes in the master, status index and hardware notes, and
  existing website documentation edits. No runtime implementation or patient
  data was changed. Source manifests remain dated deployment snapshots.
- **Validation:** pending final structure/preservation checks and publication;
  actual results and push receipts will be appended below before completion.
- **Known gaps / risks:** the print checklist and editable workbook have different
  BP procurement scopes. Reconcile selections before purchase. Hardware/Pi/cloud,
  clinical acceptance and source synchronization are outside this document work.
- **Rollback / recovery:** Git history, the committed move manifest, preserved
  dated workbooks, and private originals in
  `.work/backups/document-organization/2026-11-17/`. Original SHA-256 hashes were
  verified immediately after all five moves. Undo changes through Git and the
  manifest; keep the log history.

## 2026-11-17 — Completion audit and publication preparation

- **Date/time:** 2026-11-17, 21:38:41 +05:30 (Asia/Calcutta).
- **Author:** Codex, continuing the owner's interrupted organization task.
- **Changed paths:** `.gitignore`; `archive/README.md`; `artifacts/README.md`;
  `artifacts/validation/BOM_RESEARCH_2026-11-16.md`;
  `artifacts/validation/PURCHASE_BOM_2026-11-16.md`;
  `docs/development/PROJECT_STRUCTURE.md`, `ORGANIZATION_REPORT_2026-11-17.md`,
  `organization/2026-11-17-moves.json`, and this log;
  `tools/project/check_workspace.py`; `Website/docs/development.md`.
  Earlier pending paths are listed in the preceding consolidation entry.
  Generated reports/logs are in `artifacts/validation` and `artifacts/logs`;
  original validation-document backups are private in `.work`.
- **What changed:** finished the pending consolidation, repaired remaining
  archive/historical evidence links, moved the last generated inspection into
  `artifacts/validation/bom/2026-11-16/`, and recorded its hash in the six-move
  manifest. Corrected retained duplicate groups and recorded navigation backups.
  Tracked only archive/evidence indexes and two dated BOM validation summaries;
  other captures remain ignored. Added generated `outputs/` to `.gitignore`.
- **Why needed:** the earlier chat left uncommitted organization work, pending
  validation/logging and no publication. Old links and ignored indexes prevented
  the complete documentation from being usable through GitHub.
- **Decision:** finish the existing structure, keep component/release roots and
  distinct historical BOM content, preserve original source bytes, and repair
  navigation without rewriting dated results. Allowlist public summaries rather
  than raw capture folders. Runtime sources, manifests and environments remain intact.
- **Validation:** `python -B tools/project/check_workspace.py --report
  artifacts/validation/document-organization-2026-11-17-workspace.json` passed:
  six components, 24 documents, 170 local links, zero errors, Windows laptop,
  17 November 2026. SHA-256 audit passed for all four BOM deliverables, the
  moved inspection and original wiring DOCX; all three XLSX ZIP integrity checks
  passed. Removed v2 manuals exactly match the retained README hashes. The
  preserved master differs only by repaired links and the organization/log note.
  Evidence: `artifacts/validation/document-organization-2026-11-17-preservation.json`.
- **Regression validation:** `./tools/project/run_checks.ps1 -ReportPath
  artifacts/validation/document-organization-2026-11-17-checks.json` exited 0.
  Receiver: 22 tests; patient v2: 15; model-free speech: 21; website: 13;
  all 71 runnable tests passed. Website ESLint, TypeScript and production build
  passed. Output: `artifacts/logs/document-organization-2026-11-17-checks.log`.
  Sender baseline was explicitly skipped on Windows because it requires Linux/Pi
  `fcntl`. Root and website `git diff --check` passed. Both remotes were fetched;
  both main branches initially had zero divergence from `origin/main`.
- **Failed checks/resolution:** initial workspace check failed on the archive's
  old master link; corrected and the final check passed. Execution policy rejected
  a combined evidence-move/empty-directory-cleanup command before execution;
  the move-only retry succeeded with identical SHA-256. Empty generated folders
  remain harmless. An initial read used the wrong nested website-log path;
  corrected to `Website/docs/development.md`. A Python log-append command failed
  with a quoting SyntaxError before writing; appended the entries using a patch.
- **Known gaps:** latest print/editable purchase files differ in BP scope and
  total; neither was silently altered. Local checks do not establish Pi/cloud,
  clinical or field acceptance. Raw captures and backups remain laptop-local.
- **Rollback/recovery:** committed move/removal manifest, preserved workbooks,
  `.work/backups/document-organization/2026-11-17/originals/`, root pre-change
  `a72a932`, website pre-change `2b87ccb`; revert organization commits through Git
  and use the manifest for local evidence moves, keeping append-only log history.
- **Publication:** owner explicitly requested full GitHub main sync. Publish the
  standalone website documentation first, update its root Git reference, then
  publish the complete project. Actual commit/push receipts follow below.

## 2026-11-17 — Resumed audit and complete-clone preparation

- **Date/time:** 2026-11-17, 22:34:50 +05:30 (Asia/Calcutta).
- **Author:** Codex, continuing the owner's request to finish the interrupted
  organization and publish both main branches.
- **Changed paths:** `.gitmodules`; `README.md`; `docs/README.md`;
  `docs/planning/IMPLEMENTATION_STATUS.md`;
  `docs/development/PROJECT_STRUCTURE.md`, `ORGANIZATION_REPORT.md`,
  `ORGANIZATION_REPORT_2026-11-17.md`, and this log;
  `tools/project/check_workspace.py`; the pending `Website` Git reference.
  The preceding entries cover the existing consolidation, BOM moves and website
  documentation commit. New audit receipts remain in `artifacts/validation`.
- **What changed:** retained the completed consolidation rather than repeating
  moves or rewriting source documents. Added the missing website submodule URL
  mapping and complete-clone instructions. Central website links now target its
  standalone GitHub repository. Labelled eight excluded historical evidence
  links as local paths and corrected the consolidation report's move count to
  six. The workspace check now requires `.gitmodules`.
- **Why needed:** live inspection found root main still at `a72a932` with the
  organization uncommitted, and website main one commit ahead at `f58db5c`.
  `git submodule status` failed because the tracked `Website` Git reference had
  no `.gitmodules` mapping. Locally present ignored evidence also hid broken
  published links. These gaps prevented a complete, usable GitHub checkout.
- **Decision:** keep the six component roots and independent website deployment
  intact, register the existing website reference, and verify its pinned commit
  through a fresh recursive clone after publication. Preserve source bytes,
  dated costing differences, backups and historical validation rather than
  deleting useful research or publishing raw captures.
- **Validation:** `./tools/project/run_checks.ps1 -Only workspace -ReportPath
  artifacts/validation/document-organization-2026-11-17-resumed-checks.json`
  passed on this Windows laptop at 22:33:25: six components, 24 documents,
  156 local links, zero errors. The fresh hash/removal/ZIP/publication audit
  passed at 22:34:49: 11 preservation/recovery checks, three intact XLSX files,
  six intentional duplicate groups, no unpublished local link targets and no
  runtime-source changes. The preserved master has exactly the previously
  verified navigation edits. Evidence:
  `artifacts/validation/document-organization-2026-11-17-resumed-preservation-final.json`.
  Root and website `git diff --check` passed. Both origins were fetched and
  root main had zero divergence; website main was ahead one, behind zero.
  `git submodule init -- Website` successfully registered the existing mapping.
- **Regression evidence reviewed:** the earlier 17 November full runner report
  and log show all 71 runnable tests passed, plus website lint, TypeScript and
  production build. Sender baseline was explicitly skipped on Windows because
  of Linux/Pi `fcntl`. Runtime sources are unchanged, so this continuation used
  the affected workspace check instead of repeating the completed suites.
- **Failed checks/resolution:** the missing-submodule-mapping failure was fixed
  with `.gitmodules` and initialization. One multi-file patch failed on an
  incorrect context before writing; checked that no files changed and reapplied
  the corrected patch. The initial fresh preservation audit compared three-line
  diff context with the earlier receipt's two-line context; matching `n=2`
  verified identical edits. The failed receipt is retained as
  `artifacts/validation/document-organization-2026-11-17-resumed-preservation.json`.
- **Known gaps:** the later print checklist and editable workbook retain different
  BP scopes/totals, clearly labelled in the BOM index. Local document checks do
  not establish Pi, cloud, clinical or field acceptance. Fresh-clone and actual
  main publication receipts will be appended after their execution.
- **Rollback/recovery:** root pre-change `a72a932`, website pre-change `2b87ccb`,
  the committed move/removal manifest and private originals in
  `.work/backups/document-organization/2026-11-17/`. Revert the organization
  commits and restore individual originals using the manifest; preserve this
  append-only history. The website remains its own repository.

## 2026-11-17 — Binary document handling and website publication

- **Date/time:** 2026-11-17, 22:38:23 +05:30 (Asia/Calcutta).
- **Author:** Codex, completing the owner's authorized main publication.
- **Changed paths:** `.gitattributes`; `docs/development/PROJECT_STRUCTURE.md`;
  this log; staged BOM documents and the `Website` Git reference. Source document
  bytes remain unchanged.
- **What changed:** marked PDF and Office document formats as binary, overriding
  the laptop's global PDF text-diff behavior. Re-staged the supplied documents
  under this repository policy and documented the root attributes file.
  Published the existing website documentation commit `f58db5c` to GitHub main.
- **Why needed:** the staged whitespace check interpreted the ASCII PDF as text
  and reported its valid trailing spaces. PDF offsets and original source bytes
  must survive staging and Windows checkouts. The earlier website commit had
  remained unpublished despite the owner's request.
- **Decision:** use Git's binary attributes to disable text normalization and
  text diff/merge for these formats, preserving the original deliverables and
  applying meaningful whitespace checks to editable source documents.
- **Validation:** the initial `git diff --cached --check` failed on PDF whitespace.
  Before and after the attribute change, all four staged BOM blobs matched their
  manifest SHA-256 hashes. After `git add --renormalize --` on the document paths,
  `git check-attr text diff merge --` reported all three attributes unset for
  PDF/XLSX, and `git diff --cached --check` passed. Dated byte audit:
  `artifacts/validation/document-organization-2026-11-17-staged-documents.json`.
  Website `git push origin main` succeeded: `2b87ccb..f58db5c`, `main -> main`.
  `git ls-remote --heads origin main` independently returned
  `f58db5cf7124211bbfd3413740aff2b71e6a7807`; its working tree is clean and
  local main matches `origin/main`.
- **Known gaps:** complete-project main publication and fresh-clone verification
  follow this entry. Existing BOM scope differences and hardware acceptance
  boundaries remain as documented above.
- **Rollback/recovery:** revert the organization/attributes commit in the parent
  and website documentation commit in its independent repository, preserving
  subsequent work and log history. Original document hashes and private backups
  remain the recovery references listed in the move manifest.

## 2026-11-18 — Publication receipts and completion verification

- **Date/time:** 2026-11-18, 01:42:41 +05:30 (Asia/Calcutta).
- **Author:** Codex, finishing the owner's interrupted organization goal.
- **Changed paths:** this development log only. The organization changes and
  website documentation were already published; this entry closes their pending
  publication and fresh-clone records without repeating the completed work.
- **What changed:** recorded the actual main push receipts and successful
  complete-clone validation. The canonical document hub, current BOM files,
  dated unique history, recoverable duplicate removals and mandatory agent logging
  rules are present in the published repositories.
- **Why needed:** the earlier entries deliberately left final publication and
  clone acceptance pending. The owner needs confirmed results in the durable
  decision history, not an assumed or unrecorded completion.
- **Decision:** publish this final receipt as a separate log-only commit, keeping
  the original dated entries and source-document bytes intact. Retain private
  backups and raw verification captures in their established local locations.
- **Publication:** on 17 November, project `git push origin main` succeeded with
  `a72a932..e36be07`, `main -> main`. Published project commit:
  `e36be07cd876282ac7a87e149793b00a062ffe21`. Website push succeeded with
  `2b87ccb..f58db5c`, `main -> main`; published website commit:
  `f58db5cf7124211bbfd3413740aff2b71e6a7807`. Independent `git ls-remote --heads
  origin main` queries returned those exact commits. The parent pins that same
  website commit through its registered submodule.
- **Validation:** on 17 November at 22:41:35, a fresh recursive/shallow GitHub
  clone retrieved both repositories and passed `python -B
  tools/project/check_workspace.py`: six component entry points, 24 documents,
  156 local links, zero errors. All four BOM files and the original wiring DOCX
  matched their preserved source bytes, and both clone working trees were clean.
  Evidence:
  `artifacts/validation/document-organization-2026-11-17-publication-verification.json`.
  The private verification clone is
  `.work/cache/document-organization-publication-2026-11-17-e36be07/`.
  On 18 November, both origins were fetched again; each local main was ahead
  zero, behind zero, with a clean working tree before this log follow-up.
  The affected workspace check and staged whitespace check will be run after
  this append; their actual results follow before publication.
- **Known gaps / scope:** the print checklist and editable workbook have distinct
  BP configurations and totals, clearly labelled in the BOM index. Both originals
  and the unique historical workbooks are preserved. This documentation task
  establishes no new Pi, cloud, clinical or field acceptance. No application or
  deployment-source-manifest edits were made by this completion follow-up.
- **Rollback/recovery:** the published organization is `e36be07`, with root
  pre-change `a72a932` and website pre-change `2b87ccb`. Use Git history, the
  committed six-move/four-removal manifest and
  `.work/backups/document-organization/2026-11-17/` to recover originals. Append
  future corrections instead of rewriting this history.

- **Final follow-up result:** 2026-11-18, 01:43:45 +05:30 (Asia/Calcutta).
  `python -B tools/project/check_workspace.py --report
  artifacts/validation/document-organization-2026-11-18-final-workspace.json`
  passed with six components, 24 documents, 156 local links and zero errors.
  `git diff --check` passed. This follow-up changes only this log; the published
  organization and website source remain unchanged.


## 2026-11-19 — Patent search brief in one Word document

- **Date/time:** 2026-11-19, 10:21:50 +05:30 (Asia/Calcutta).
- **Author:** Codex, completing the owner's document-review and Chrome-search goal.
- **Changed paths:**
  `docs/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-19.docx`;
  `docs/README.md`; this development log. Local research evidence is in
  `artifacts/browser/patent-search-2026-11-19/`; structural/render/preservation
  evidence is in `artifacts/validation/patent-brief-2026-11-19/`. Private builders,
  renderer, capture/validation helpers and the private pdf2image dependency are
  in `.work/cache/patent-brief-2026-11-19/`.
- **What changed:** created one six-page Word brief with three main sections:
  proposed patent abstract, India patent-search keywords and search method,
  and technology basis/possible innovation. Included ten keyword groups,
  eight Boolean search examples, IPC starting points, five screened patent
  publications and four official resources. Added the brief to the document hub.
- **Why needed:** the owner requested all three topics in one `.docx`, grounded
  in the complete project-document review and actual browser research.
- **Decision and scope:** followed the master main sections, implementation
  status, component evidence and later dated hardware updates. Reviewed 54
  source documents, including six intentional duplicate groups, the original
  wiring guide, all three BOM workbooks, purchase PDF, preserved-release and
  website documents, and both architecture images. Excluded dependency licenses
  and private/runtime patient data. Chrome research captures preserve 33 tabs.
  Retained the offline sender/separate durable gateway architecture, Pi 5
  patient/session authority, measurement/source-quality distinctions, and
  current versus planned integration boundaries. The strongest proposed novelty
  hypothesis concerns coordinated offline multimodal processing, preservation
  of source evidence and patient/session context, and outage-safe delivery.
  Existing processors, sensors, ASR/LLM models and communication standards are
  described as established technologies, without claiming proven novelty.
- **Local validation:** the bundled Python builder passed saved DOCX ZIP
  integrity, three-section/three-table checks, title/heading formatting checks
  and all table-border checks at 10:19:23 +05:30. Abstract body: 124 words;
  proposed title: 13 words; combined: 137 words. Final file is 46,434 bytes;
  SHA-256 `5fd3b0fca57a2c9e89ad17143f2bb1ba3c6b64a06218cf39b8b122986d7706d6`.
  Dedicated hidden Microsoft Word 16.0 read-only PDF export and the supplied
  `render_docx.py` with bundled Poppler produced six final page PNGs. All six
  were visually reviewed at full image size, with no clipping, overlap, missing
  glyphs, broken tables or page-boundary defects. All three wiring and all three
  purchase PDF pages were also inspected. Visual QA and the source preservation
  audit passed at 10:21:04 +05:30: all 52 inventoried source files outside the
  intentionally changed hub/log have unchanged SHA-256 hashes. Evidence:
  `document-validation.json`, `render-validation.json`, `source-preservation.json`
  and `ipc-verification.json` in the validation directory above. The earlier
  workspace check passed with six components, 24 documents, 157 local links and
  zero errors; the earlier `git diff --check` passed. Final post-log check results
  will be appended after their execution.
- **Failed attempts and resolution:** initial source extraction encountered a
  Unicode stdout error; UTF-8 stdout resolved it. A browser capture command
  initially used unsupported multiline CLI syntax; single-line code resolved
  the capture. The runtime lacked pdf2image, so version 1.17.0 was installed in
  the private task directory. General Google search returned 429 and an older
  official portal returned 404; direct Google Patents and current official
  resources supplied the research. Visual review found an inherited title rule
  and inconsistent heading colors/table borders; the builder removed the rule,
  made headings black and added explicit gray borders, followed by a fresh
  six-page render and full visual review.
- **Known gaps and evidence limits:** CAPTCHA prevented submission in the
  current Indian public-search portal. No completed InPASS result set, Indian
  register clearance, claim-by-claim novelty finding or freedom-to-operate result
  is claimed. Integrated multilingual patient-linked speech, document/VLM/Qwen
  summaries, detachable terminal/anthropometry integration and full field
  acceptance remain unverified as documented. This work establishes no new Pi,
  cloud, clinical or field acceptance. No runtime source, deployment manifests,
  standalone Website checkout, original hardware sources or master requirements
  were changed.
- **Rollback/recovery:** remove the newly generated brief or recreate it using
  the private `build_brief.py` and renderer; revert only the new document-hub
  row. Preserve original source documents, browser/validation evidence and this
  append-only development history. Append corrections rather than rewriting
  this entry. No commit, publication or deployment was performed.

- **Final follow-up result:** 2026-11-19, 10:24:24 +05:30
  (Asia/Calcutta). After the development-log append,
  `python -B tools/project/check_workspace.py --report
  artifacts/validation/patent-brief-2026-11-19/workspace-check-final.json`
  passed with six components, 24 documents, 157 local links and zero errors.
  `git diff --check` passed; the standalone Website working tree is clean.
  Final receipt: `artifacts/validation/patent-brief-2026-11-19/final-receipt.json`.
  Closed only the research-owned `immortals-patent` Chrome session successfully.
  No Pi/cloud/clinical checks or publication were performed.


## 2026-11-19 — Offline multilingual AI scope in master and patent brief

- **Date/time:** 2026-11-19, 10:53:40 +05:30 (Asia/Calcutta).
- **Author:** Codex, implementing the owner's document scope clarification.
- **Changed paths:**
  `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`;
  `docs/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-19.docx`;
  this development log. Private authoring/render/validation helpers are in
  `.work/cache/patent-brief-2026-11-19/`. New local evidence is in
  `artifacts/validation/offline-multilingual-ai-update-2026-11-19/`.
- **What changed:** made offline multilingual AI central to the master title,
  vision and design goals; added a dated 19 November owner clarification and
  integrated workflow. Expanded Section 14 processing, proposed record fields
  and acceptance criteria for local medical-conversation transcripts,
  medical-report/OCR/VLM evidence, quality-checked vitals, an on-device LLM,
  encounter summaries and AI suggestions for clinician review. Bengali, Hindi
  and English are the target languages, including selected summary/suggestion
  presentation with originals retained. Revised the same Word brief's patent
  title, abstract, keywords, technology description and innovation discussion;
  added a ninth Boolean search for offline LLM decision-support concepts.
- **Why needed:** the owner explicitly requested this offline multilingual
  transcript/report/vitals/LLM/AI-suggestions description in both the project
  main document and the existing patent-search Word document.
- **Why this decision:** the prior master already included an expanded local
  AI workflow, but its main description and the patent abstract did not make
  the requested combination sufficiently explicit. Clarified the actual target
  rather than claiming completed integration. Pi 5 retains patient/session
  authority and local inference; the gateway retains cloud responsibilities.
  AI work remains independent of acquisition, saving and vitals transport.
  Vital checks preserve units, original times, quality states, nulls and
  separate optical/ECG rates. Any range/escalation rules require defined,
  clinically reviewed thresholds and reference validation. Original transcript
  and report evidence remains distinct from generated/translated presentation.
- **Validation commands/targets/results:** bundled Python ran
  `.work/cache/patent-brief-2026-11-19/build_brief.py` successfully at
  2026-11-19T10:47:57+05:30: saved DOCX ZIP integrity, three requested main
  sections, three tables, heading/border checks, nine Boolean examples and
  word limits passed. Abstract: 127 words; title:
  13 words; combined: 140
  words. DOCX size: 46707 bytes; SHA-256
  `bae6aab96e063ac8647b4cc5e8faf654309ce1d89179ccc564a7703e278b41d2`. The dedicated hidden Word 16.0 read-only exporter,
  supplied `render_docx.py` and bundled Poppler produced six pages. Inspected
  all six new PNGs at full image size: no clipping, overlap, broken tables,
  missing glyphs or page-boundary defects. Bundled Python ran
  `validate_multilingual_update.py` successfully at 2026-11-19T10:50:59+05:30:
  all seven requested scope elements verified in both the master's dated
  clarification and the saved patent abstract; target-language wording checked;
  master appendix content exactly preserved; all 51
  source files outside the deliberately changed master/hub/log matched the
  original inventory hashes. Evidence: `document-validation.json`,
  `render-validation.json`, `scope-validation.json` and `render/page-1.png`
  through `render/page-6.png` in the new evidence directory above. Master
  SHA-256: `9994977a2cd77b97be9a126ebcc734d530c5c1e63ce37737993b07bea3af2ba5`. Final affected workspace and whitespace
  checks will be recorded after this log append.
- **Failed checks/resolution:** none in this scope update. All authoring,
  rendering and scope-preservation checks passed on their first execution.
- **Known gaps:** standalone Hindi/Bengali IndicConformer/Sherpa-ONNX testing
  does not complete English or integrated patient-linked speech, medical-report
  understanding, offline LLM summaries or multilingual AI suggestions. These
  remain Not started / planned pending implementation/acceptance evidence.
  No Pi, cloud, clinical or field revalidation was performed. Novelty remains
  unconfirmed and the earlier CAPTCHA-limited Indian portal search is not
  relabelled as complete. The added query is a recommended search example;
  this update does not claim fresh browser results. Runtime sources, website
  checkout and deployment/organization snapshot manifests remain untouched.
- **Rollback/recovery:** restore only this update's master, Word brief and
  private builder/renderer from
  `.work/backups/offline-multilingual-ai-update-2026-11-19/104517/`.
  The prior master SHA-256 is
  `e66302a3f4bba6ffa711b0287f797c520530f64be7e9aa82302cc401a1c88252`;
  prior DOCX SHA-256 is
  `5fd3b0fca57a2c9e89ad17143f2bb1ba3c6b64a06218cf39b8b122986d7706d6`.
  Preserve earlier patent evidence and this append-only log; append any
  correction instead of rewriting dated history. No commit, publication or
  deployment was performed.

- **Final follow-up result:** 2026-11-19, 10:55:18 +05:30
  (Asia/Calcutta). After the log append, `python -B
  tools/project/check_workspace.py --report
  artifacts/validation/offline-multilingual-ai-update-2026-11-19/workspace-check-final.json`
  passed with six components, 24 documents, 157 local links and zero errors.
  `git diff --check` passed. The standalone Website working tree is clean.
  All seven owner-requested scope elements are verified in both documents,
  all six updated Word pages passed visual review, and the master's original
  appendix content remains unchanged. Command receipts and completion evidence:
  `artifacts/validation/offline-multilingual-ai-update-2026-11-19/final-receipt.json`.
  The revised Word brief replaces the prior file at the same documentation-hub
  link; the earlier version and evidence remain recoverable in the recorded
  backup/evidence directories. No implementation or deployment was performed.


## 2026-11-20 — Approved legacy-report adoption and new patent-search brief

- **Date/time/timezone:** 2026-11-20, 15:24:11 +0530 (Asia/Calcutta,
  UTC+05:30). **Author:** Codex, following the owner's explicit approval and
  version/language clarifications in this chat. Review preceded edits; report
  text was treated as historical source material rather than work authorization.
- **Changed paths:**
  - `docs/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-20.docx` (new).
  - `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`;
    `docs/planning/IMPLEMENTATION_STATUS.md`; `docs/README.md`.
  - `Healthcare Progress Report 1.pdf` moved to
    `archive/references/legacy-project-report-2025/Healthcare Progress Report 1.pdf`;
    new source `README.md` beside it; `archive/README.md`.
  - `docs/development/organization/2026-11-20-legacy-report-move.json` (new);
    `.gitignore`; `docs/development/PROJECT_STRUCTURE.md`; this log.
  - Local-only evidence under `artifacts/validation/legacy-merge-2026-11-20/`;
    authoring/render/check helpers under `.work/cache/legacy-merge-2026-11-20/`;
    recovery baseline under `.work/backups/legacy-merge-2026-11-20/`.
- **What changed and why:** compared the 12-page 13 February 2025 original
  report with the current brief, master and supporting architecture, status,
  component/validation, wiring and purchase sources. Recorded original
  provenance and inherited-versus-upgraded scope rather than importing old
  completion assertions. Created a new dated Word brief; preserved the actual
  19 November DOCX/PDF, including changes that differed from the earlier builder.
  Updated the master with a dated superseding note, QR/access Section 7.5,
  nationwide-language Section 14.8 and selective-adoption Section 16; added
  corresponding planned-status rows and navigation.
- **Owner decisions and rationale:** QR patient/record retrieval remains planned,
  with patient confirmation and consent/authorization; no mandatory health-worker
  account was added. Training remains a pre-dispatch field requirement and was
  omitted from the patent brief. Thermistor/temperature sensing near the
  nose/mouth is conditional respiratory-rate research for the current product;
  the old belt method is not adopted, and inclusion requires feasibility and
  reference/quality validation. Blood glucose is exclusively a next-product
  **B Immortals 2.0** roadmap item, outside the current core abstract/prototype.
  The app and offline transcription roadmap covers Indian languages, local
  languages/dialects and accents; current Hindi/Bengali standalone evidence
  remains distinct from English/integrated/nationwide acceptance. These decisions
  preserve the 16 November Pi 5/Pi Zero/ESP32 architecture and 15 December
  proof-of-concept milestone.
- **Patent/source handling:** carried forward five screened 19 November patent
  leads; added QR/thermal-respiration search terms, complete P1–P8 project sources,
  R1–R5/S1–S4 references and all seven original-report literature entries.
  Highlighted Portable Health Clinic DOI 10.3233/SHTI190296 as a full-text research
  lead. No fresh comprehensive search, novelty/FTO clearance, ownership or legal
  inventorship determination is claimed. Owner does not know public-disclosure
  history; earlier filing history remains unknown. Historical Orange 14.8 V
  5200 mAh/iMAX B6 AC equipment notes are identification leads, not confirmation
  of current stock, pack identity or charging configuration; current BOMs remain
  unchanged. Old ECG screenshots, voltage tables and unsupported SAR assertions
  were not converted into acceptance evidence.
- **Organization/recovery decision:** made one bounded native PowerShell
  `Move-Item` operation after resolving and checking both workspace paths,
  checking target vacancy and source SHA-256, then verified destination SHA-256.
  The move record uses actual timestamp **2026-11-20T15:17:04+05:30**.
  Archive ignore exceptions cover only the original source PDF/index; unrelated
  historical downloads remain ignored. No component roots/releases, standalone
  Website checkout or deployment manifests were moved or relabelled.
- **Validation and recorded results:**
  - Bundled-runtime Python `-B .work/cache/legacy-merge-2026-11-20/build_brief.py`
    passed: saved DOCX package, abstract 127 words, title 13 words, four tables,
    complete reference labels, optional thermal research and version scope.
    The first structural check failed because wording about a worker account
    remained in the patent text; removed that unnecessary sentence and reran
    successfully. No failed version was handed back.
  - Bundled-runtime Python `-B .work/cache/legacy-merge-2026-11-20/render_word.py`
    passed using a dedicated hidden Microsoft Word 16.0 instance opened
    read-only for PDF conversion, followed by the unmodified skill
    `render_docx.py` rasterizer/Poppler at 150 dpi. Bundled LibreOffice was absent
    on this Windows runtime. All **10** page PNGs were individually inspected:
    no clipping/overlap, broken tables, unreadable glyphs or overflow pages.
    Receipts: `render-validation.json`, `build-validation.json`, `rendered-text.txt`
    and `render/` in the evidence directory.
  - Bundled-runtime Python `-B .work/cache/legacy-merge-2026-11-20/verify.py`
    passed at **15:23:05 +05:30**: 224 pre-existing tracked files compared, no
    unexpected tracked changes, runtime/releases/BOMs preserved, clean Website,
    preserved preceding patent hashes, original 12-page PDF SHA-256, master
    appendices and existing log prefix; saved/rendered scope and source labels
    checked. Receipt: `content-preservation-validation.json`.
  - `python -B tools/project/check_workspace.py --report
    artifacts/validation/legacy-merge-2026-11-20/workspace-check.json` passed:
    six components, 24 documents, **170** local links, zero errors.
    `git diff --check` passed. Git's LF/CRLF normalization warnings do not indicate
    whitespace-check failure. `git -C Website status --short` was empty.
    `git check-ignore` confirmed only an unrelated archive download remained
    ignored among the tested paths; the original PDF and index are allowlisted.
- **Known gaps / evidence limits:** QR/access design, thermal-respiration research,
  detachable modules, integrated speech/report/LLM workflow and wider multilingual
  UI/transcription remain planned or incompletely verified. Glucose is future
  B Immortals 2.0 work. Public disclosure/earlier filings, exact current battery
  and equipment stock remain unknown. Local document checks do not establish
  current Pi/cloud, clinical, RF, power-runtime or field acceptance. Runtime
  regression/deployment tests were not rerun for these document-only changes.
- **Rollback:** pre-change copies of every edited document/ignore file and all
  three original PDF/DOCX sources are in
  `.work/backups/legacy-merge-2026-11-20/`; `before.json` records hashes and
  pre-existing root/Website status. Restore only this task's changes from those
  copies, preserving pre-existing modifications and later work. Move the archived
  report back to the original root path only after checking vacancy, or recover
  from the private report copy. Remove the new brief/source index/move record
  only as part of a documented rollback; append a log correction instead of
  rewriting history. Original report SHA-256:
  `7bf890d537f8a1fec70b736d9fbf4b849cc08a75aafd6c135814823a2bceb8dc`.
  New DOCX SHA-256:
  `8a2f6b63f77df7f920bbad53713fb7678fbbf41d7dd65f063cc085cb41060857`.
  No commit, push, publication, Pi synchronization or cloud-policy change occurred.


## 2026-11-20 — Owner correction: remove QR-based retrieval

- **Date/time/timezone:** 2026-11-20, 16:10:06 +0530
  (Asia/Calcutta, UTC+05:30). **Author:** Codex.
- **Changed paths:** `docs/planning/IMMORTALS_PATENT_SEARCH_BRIEF_INDIA_2026-11-20.docx`,
  `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`,
  `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/README.md`, and this log.
  Private helpers/backups are under `.work/cache/remove-qr-2026-11-20/` and
  `.work/backups/remove-qr-2026-11-20/`; local validation/render evidence is under
  `artifacts/validation/remove-qr-2026-11-20/`.
- **What/why/decision:** the owner explicitly removed the QR-based proposal.
  This supersedes the QR adoption recorded in the preceding entry. Removed its
  current feature description, keyword/barcode terms, Boolean query, comparison
  row, source-page label and current navigation/status references. Restored
  name/ID patient selection; Section 7.5 now covers ordinary consented
  patient/doctor access. Retained the other approved language, optional thermal
  respiration and B Immortals 2.0 glucose decisions. Edited the actual current
  Word file in place, preserving its styles and other content; retained the
  original 2025 report, preceding brief and append-only historical log.
- **Validation/results:** bundled-runtime Python
  `-B .work/cache/remove-qr-2026-11-20/edit.py` passed exact text/scope checks;
  `-B .work/cache/remove-qr-2026-11-20/render_word.py` passed hidden read-only
  Microsoft Word 16.0 conversion and canonical `render_docx.py`/Poppler
  rasterization at 150 dpi. All ten rendered pages were individually inspected
  and passed layout review. Eleven remaining Boolean queries are consecutive.
  `-B .work/cache/remove-qr-2026-11-20/complete.py` passed saved DOCX/PDF absence
  checks for QR/barcode content, ZIP integrity, original report/previous brief
  hashes, master-appendix preservation, unchanged unrelated tracked files and
  clean Website checkout. `git diff --check` passed.
  `python -B tools/project/check_workspace.py --report
  artifacts/validation/remove-qr-2026-11-20/workspace-check.json` passed with
  six components, 24 documents, 170 links and zero errors. The separate `rg`
  absence search returned 1 because it found no QR/barcode matches; this is the
  expected result, not a workspace-check failure. No failed checks remain.
- **Known gaps:** this is a documentation correction; no runtime/deployment,
  sensor, clinical or wider-language acceptance is established. Remaining
  planned/research statuses are unchanged.
- **Recovery:** pre-correction copies of all changed documents and the complete
  earlier log are in `.work/backups/remove-qr-2026-11-20/`; `before.json` records
  preserved-source/tracked hashes. Restore only this correction from those copies
  if requested, preserving later work, and append any log correction rather than
  rewriting history. Revised DOCX SHA-256: `c206f1c1f078616dd4509a657a9031b17d51c210293a20df2410bd91c81b6ecc`.
  No commit, publication, Pi synchronization or cloud-policy change occurred.


## 2026-11-20 — Three-section patent-search handoff for the principal

- **Date/time/timezone:** 2026-11-20, 19:38:42 +0530
  (Asia/Calcutta, UTC+05:30). **Author:** Codex.
- **Changed paths:** new
  `docs/planning/IMMORTALS_PATENT_SEARCH_NOTE_FOR_PRINCIPAL_2026-11-20.docx`;
  navigation row in `docs/README.md`; this mandatory log. Private authoring/render
  helpers and pre-change/source backups are under
  `.work/cache/principal-patent-note-2026-11-20/` and
  `.work/backups/principal-patent-note-2026-11-20/`. Local evidence is under
  `artifacts/validation/principal-patent-note-2026-11-20/`.
- **What/why/decision:** created a separate six-page Word handoff with exactly
  three main sections: expanded abstract and specific search keywords, technology
  basis, and proposed innovation. It supports the principal's Indian patent
  research without replacing the preserved detailed briefs. Final abstract is
  360 words as allowed by the owner; a 12-theme keyword/synonym table includes
  model/hardware names and classification starting points. Technology covers
  sensing, Pi 5/Pi Zero/ESP32 roles, offline ASR/OCR/VLM/Qwen, durable records,
  bounded workers and gateway-only Firebase uploads. Four proposed invention
  mechanisms describe evidence provenance, two-stage delivery/freshness,
  acquisition during inference/transport load and detachable-module coordination.
- **Latest owner clarification:** for this patent-search document, describe the
  current Immortals product as ready and multilingual in both the app and
  transcripts across Indian languages. Removed future/planned product wording
  and all 2.0/glucose material from this focused handoff. Readiness and expanded
  language coverage are expressly sourced to the owner's clarification; no
  independent Pi/cloud/clinical/field acceptance was invented. Optional thermal
  respiration stays a research extension, separate from the ready core product.
  The owner explicitly limited the readiness wording to the patent document,
  not the main plan. **Master and implementation-status bytes are unchanged.**
  The earlier QR removal remains verified in the master; no QR/barcode material
  is present in the new Word file. Earlier original sources, briefs, BOMs and
  unrelated changes (including the supplied module BOM PDF) are preserved.
- **Validation/results:** bundled-runtime Python
  `-B .work/cache/principal-patent-note-2026-11-20/build.py` passed saved-file
  section/table, keyword and current-product scope assertions. After the owner's
  readiness correction, regenerated the file and ran
  `-B .work/cache/principal-patent-note-2026-11-20/render_word.py` using dedicated
  hidden, read-only Microsoft Word 16.0 conversion and unmodified canonical
  `render_docx.py`/Poppler at 150 dpi. All six final page PNGs were individually
  inspected and passed visual review; no broken tables, clipping/overlap,
  unreadable glyphs or overflow pages. Saved and rendered text cover all three
  requested sections. `-B .work/cache/principal-patent-note-2026-11-20/complete.py`
  passed ZIP/content checks, current app/transcript wording, no QR/2.0 material,
  source/master/status preservation and clean Website checkout. `git diff --check`
  passed. `python -B tools/project/check_workspace.py --report
  artifacts/validation/principal-patent-note-2026-11-20/workspace-check.json`
  passed with six components, 24 documents, 171 local links and zero errors.
  No failed checks remain.
- **Evidence/known limits:** build/render receipts, page PNGs, rendered text and
  completion audit are in the evidence directory. The product description uses
  owner-reported readiness/coverage, while the innovation section requires prior-art
  comparison and actual technical evidence before novelty claims. Original
  disclosure/filing history remains unknown. No runtime/deployment, clinical or
  new language-accuracy tests were performed; the master/status categories were
  not silently relabelled as verified.
- **Recovery:** `before.json` in the task backup records all pre-existing tracked
  and supplied-source hashes; pre-change index/log copies are preserved there.
  `before-readiness-update/` retains the superseded working draft and authoring
  source. Restore only this task's index/new-artifact change if requested and
  append a log correction rather than rewriting history. Final Word SHA-256:
  `be06eac5fe9834b372cc0cd0934fe455e6834fac2c741740f7068993629e7103`. No commit, publication, external message or deployment occurred.


## 2026-12-03 — Hardware inventory for connection planning

- **Date and time** 2026-12-03 00:02:15 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/README.md`,
  and `docs/development/development.md`.
- **What changed** Added ten hardware entries documented as owned, three
  owner-confirmed acquisitions, and all 27 Rana Electronics bill lines with
  their quantities, amounts and identification notes. Linked the inventory
  from the BOM index.
- **Why needed** The owner requested one record of available parts ahead of
  the connections and workaround discussion.
- **Decision** Used explicit ownership records, the owner's 2 December update
  and the two versions of the Rana purchase register. Preserved the bill-line
  identities and kept open model, quantity and rating details visible.
- **Validation** On the Windows laptop, a read-only spreadsheet and Markdown
  reconciliation matched all 27 inventory lines to the Rana register in both
  formats. The billed amounts sum to INR 6,075. The DS18B20 appears once on
  line 15, and the LM2596 note preserves the one photographed unit and the
  billed quantity of three. Cross-checked the other 13 entries against their
  ownership evidence. `python -B tools/project/check_workspace.py` passed
  with six components, 26 documents, 178 local links and zero errors.
  SHA-256 matched the pre-edit values for the seven BOM and purchase-register
  inputs and the master plan. Inventory reconciliation and workspace checks
  passed on their first run.
- **Known gaps** The additional Raspberry Pi's exact model, ESP32 variant,
  load-cell count and rating, ECG lead count, and several module markings and
  specifications remain open. The checklist's main battery and panel specs
  await label confirmation. The evidence covers inventory records and their
  existing photo notes.
- **Recovery** Revert the new inventory file and its BOM-index link if needed.
  Append any correction to this log.


## 2026-12-03 — Editable hardware inventory workbook

- **Date and time** 2026-12-03 00:09:58 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/bom/Inventory.xlsx`, `docs/hardware/bom/README.md`,
  and `docs/development/development.md`.
- **What changed** Created the Excel version with all 40 inventory entries,
  source and identification notes, a filterable table, and four calculated
  overview values. Linked it from the BOM index.
- **Why needed** The owner requested a modern, editable view with restrained
  colors and fully scrolling rows and columns.
- **Decision** Used one sheet so the table and overview are easy to reach.
  Kept the quantities and bill amounts editable and the overview formulas
  linked to the Excel table so totals follow row additions and edits.
- **Validation** On the Windows laptop, reconciled the saved workbook against
  the Markdown inventory row for row. All 27 Rana lines total INR 6,075.
  Inspected rendered previews of the top, middle and end at normal scale.
  Excel 16.0 opened the workbook read-only for testing. Filtering selected
  27 Rana rows and clearing restored all 40. Editing one bill amount changed
  the summary total to INR 6,076. Adding a temporary bill row in memory
  updated the entry count to 41, the Rana count to 28 and the total to
  INR 6,118. Verified editable cells and free scrolling with zero frozen or
  split panes. Closed the test without saving the temporary edits.
  The saved package matched SHA-256
  `C5033064D44218168BE698142C15D158E3A42B27886D130FF7A843ABA54D94A8`.
  `python -B tools/project/check_workspace.py` passed with six components,
  26 documents, 179 local links and zero errors. `git diff --check` passed.
- **Failed check and resolution** The first Excel test used the worksheet
  method to clear a table filter, which Excel rejected. Clearing the filter
  through the table range succeeded and the full native test passed.
- **Known gaps** Model, count and specification questions from the source
  inventory remain in the identification notes.
- **Recovery** Revert the workbook and its BOM-index link if needed. The
  Markdown inventory provides the input records for rebuilding the workbook.
  Append any correction to this log.


## 2026-12-03 — Owner inventory corrections and automatic costing

- **Date and time** 2026-12-03 01:33:54 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/Inventory.xlsx`,
  and `docs/development/development.md`.
- **What changed** Recorded two Pi 5s and two Zigbee modules for the sender
  and gateway, four load cells and their amplifier/ADC board, three 64 GB
  SD cards, the purchased pogo connectors, the fixed-focus 5 MP camera
  with cable and 1080p video, and the ECG module, lead wires and two pad
  packs. Recorded the Amazon Raspberry Pi 2 as the initial controller
  trial and the Pi Zero 2 W on another project as the fallback.
- **Why needed** The owner supplied stock corrections for connection
  planning and requested automatic counts, rates, amounts and totals.
- **Decision** Kept the workbook as one editable, freely scrolling sheet.
  Added unit-rate and direct line-amount inputs with calculated rates,
  amounts and summary totals. A direct line amount takes precedence and
  yields a per-unit rate when the quantity is known. Initial Rana rates
  were derived from the recorded quantities and line amounts.
- **Validation** On the Windows laptop, Excel 16.0 and a read-only package
  check passed against the saved project files. All 45 rows match the
  Markdown inventory. The 27 Rana lines reconcile to INR 6,075. Filtering
  selected 27 rows and clearing showed 45. A direct amount of INR 150.50
  on two units produced an INR 75.25 rate. Editing a quantity and rate
  immediately updated the line amount, known quantity and total. An
  appended row inherited both formulas, updated the counts and added
  INR 42.00. Entering INR 63.00 for that row recalculated its rate and
  total. Excel had automatic calculation and zero frozen or split panes.
  The test edits were discarded. The rendered sheet was inspected at
  normal scale. `python -B tools/project/check_workspace.py` passed with six
  components, 26 documents, 179 local links and zero errors. `git diff --check`
  passed. Both Rana source hashes match their pre-update records.
- **Failed checks and resolution** The initial exclusive hash read hit an
  Excel sharing lock. Read and backed up the saved bytes with shared
  access, then published the verified files after Excel released the
  workbook. A disposable in-place formula-copy test was rejected by
  Excel. Used a staged workbook based on the verified saved inventory.
  The preview engine did not resolve current-row structured formulas,
  so used relative references for the row calculations. The first
  export lacked native calculated-column autofill. Set both calculated
  columns in Excel and verified automatic propagation on a fresh row.
  The package check accepts an omitted calculation-mode attribute as
  Excel's automatic default, confirmed in the native test.
- **Known gaps** The scale amplifier's exact model, ECG lead count and
  pogo connector pair and pin counts still require identification.
  Camera sensor model and cable connector type remain pending. No
  hardware integration or field tests were part of this inventory update.
- **Recovery** The preceding inventory files are in `.work/backups/inventory-owner-update-2026-12-03-011715`.
  Restore that pair to roll back this update and append a correction
  to the development log.


## 2026-12-03 — Publish inventory and project records to GitHub main

- **Date and time** 2026-12-03 01:56:30 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** Root `.gitignore`, `archive/README.md`,
  `archive/references/legacy-project-report-2025/`, `docs/README.md`,
  `docs/development/PROJECT_STRUCTURE.md`, the legacy-report move record
  in `docs/development/organization/`, this log, the BOM and inventory
  files under `docs/hardware/bom/`, and the master, implementation
  status and patent documents in `docs/planning/`.
- **What changed** Prepared the 21 pending root files for publication on
  GitHub main, including the legacy report, planning and patent records,
  module BOM, Rana purchase register and both inventory formats. Added a
  BOM-folder ignore rule for Excel's temporary owner files.
- **Why needed** The owner asked to commit and push the complete pending
  main-repository update, including the PDFs, Markdown and Excel workbooks.
- **Decision** Used the saved worktree files and one root commit. Staged
  binary documents match their saved bytes. The inventory workbook includes
  the owner's later pricing and pogo-connector quantity entries.
- **Validation** Fetched GitHub main and matched local main to
  `0ed9848be56448d9553bf5f4fae72ff333cc3305` before committing.
  `tools/project/run_checks.ps1` passed on the Windows laptop with
  22 receiver tests, 15 patient v2 tests, 21 model-free speech tests and
  13 website tests. Website lint, TypeScript and production build passed.
  Workspace navigation checked six components, 26 documents and 179 links
  with zero errors. The Windows sender baseline was skipped because it
  requires Linux/Pi fcntl. Check output and JSON are in
  `.work/cache/main-publication-2026-12-03/`. `git diff --cached --check`
  and integrity checks on the nine staged PDF, Word and Excel documents
  passed. The staged Rana register has 27 lines totaling INR 6,075.
  Reconciled the staged inventory workbook's 45 entries, known quantity of
  73 and total of INR 14,471.00. In Excel 16.0, a temporary row recalculated
  the totals from both a unit rate and a direct amount. The test used an
  isolated copy and discarded edits. The standalone Website checkout and
  the root's pointer both resolve to `f58db5cf7124211bbfd3413740aff2b71e6a7807`.
- **Failed check and resolution** The first staged workbook check used
  the earlier inventory totals. Rechecked the actual later saved inputs,
  line calculations, total and native calculated-column behavior.
- **Known gaps** The Markdown inventory records the earlier documented
  stock quantities. The Excel file includes later manual inputs. Local
  tests provide no new Pi, cloud, clinical or field acceptance evidence.
- **Recovery** Revert this publication commit if needed. The preceding
  remote main is `0ed9848be56448d9553bf5f4fae72ff333cc3305`.
  Append corrections to the development log.


## 2026-12-03 — ECG ADC input mapping on Sender v2

- **Date and time** 2026-12-03 15:05:24 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Sender_v2/main.py`, `Sender_v2/source-sha256.json`,
  this log and the corresponding two source files under
  `/home/pi/Desktop/Immortals_Monitor_v2/`.
- **Change and reason** Map AD8232 OUTPUT, LO+ and LO− to ADS1115 A0, A1
  and A2 for the owner's revised wiring. Previously the ECG worker read A0
  only. Either high lead-off output clears ECG voltage, rate and trace until
  both lead-off outputs return low. Optical heart rate remains independent.
- **Decision** Use single-shot ADS1115 conversions to obtain a fresh result
  after each channel switch. Check both active-high lead outputs every 100 ms
  using the midpoint of the 3.3 V logic swing. Keep the existing nominal 125 Hz
  waveform loop and clear the ECG trace and values under the same lock.
- **Validation** On 2026-12-03, Windows
  `tools/project/run_checks.ps1 -Only workspace,patient`
  passed workspace navigation and 15 patient-flow tests. The Pi sender venv ran
  the mocked ADC probe against both staged source and the installed entry point.
  It passed A0 sampling, each lead-off combination, clearing the ECG trace and
  payload, sampling recovery, conversion timeout and out-of-range rejection.
  SFTP readback verified all 14 manifest hashes and the local/Pi main.py match.
  Captured evidence is in
  `.work/cache/immortals-ecg-checks-2026-12-03.json`,
  `.work/cache/immortals-ecg-pi-probe-2026-12-03.txt` and
  `.work/cache/immortals-ecg-deploy-2026-12-03.txt`.
- **Known gaps** Implemented but not fully verified. The owner reports isolated
  power with the I²C isolator still missing. The complete isolation barrier,
  real ADC timing and lead detection remain unverified under master Sections
  3.4, 5.4 and 9. Keep electrodes disconnected from people. The probe used a
  simulated bus and the deployment did not launch the monitor.
- **Recovery** The Pi's prior main.py and manifest are in
  `/home/pi/.local/share/immortals-backups/sender-ecg-inputs-20261203-150455/`.
  Restore the pair together if needed and revert the corresponding laptop
  source and manifest. Record any subsequent deployment in this log.


## 2026-12-03 — Sender v2 ECG filtering and rate qualification

- **Date and time** 2026-12-03 19:01:16 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Sender_v2/main.py`, `Sender_v2/tests/test_ecg_processing.py`,
  and this log.
- **Change and reason** Qualify ECG movement on the uniformly resampled waveform
  after the 50 Hz notch. Previously the worker and estimator treated strong
  unclipped pickup as excessive movement even when filtering recovered readable
  beats. Calculate QRS energy concentration over the same interior window used
  to detect beats.
- **Decision** Preserve raw clipping and flat-input checks, lead-off clearing,
  gap handling, ECG/optical rate separation and existing quality thresholds.
  Exclude existing filter edge margins from the QRS energy ratio because
  the detector already excludes peaks in those margins.
- **Validation** On 2026-12-03, `tools/project/run_checks.ps1 -Only workspace,patient`
  passed on Windows with 18 tests. New tests exercise simulated 75 BPM with
  49.8–50.2 Hz pickup, hum-only input, clipping, baseline movement and the mocked
  worker's lead-off clearing. The report is
  `.work/cache/immortals-ecg-filter-checks-2026-12-03.json`.
- **Failed check and resolution** The first regression run recovered 75 BPM
  with exact 50 Hz pickup but withheld the rate at 49.8 and 50.2 Hz. Tracing
  QRS energy showed filter transients at the outer margins lowered the
  concentration ratio. The interior-window correction passed the full rerun.
- **Known gaps** Implemented but not fully verified. This entry covers local
  software tests. The deployed manifest still describes the prior Pi source.
  The user reports verified power isolation. Signal isolation and real ECG
  acquisition require hardware verification under master Sections 3.4 and 9.
- **Recovery** Restore the prior laptop source from
  `.work/backups/sender-ecg-hum-20261203-185916/main.py` and remove the
  regression file if reverting this change. The backup preserves the deployed
  ADC mapping.


## 2026-12-03 — Deploy Sender v2 ECG filtering update to the Pi

- **Date and time** 2026-12-03 19:03:24 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Sender_v2/source-sha256.json` and this log. Synced
  `main.py`, `tests/test_ecg_processing.py` and `source-sha256.json`
  under the sender's `/home/pi/Desktop/Immortals_Monitor_v2/`.
- **Change and reason** Copied the locally validated hum and QRS qualification
  fix to the sender Pi at the owner's request. The monitor picks up the new
  source the next time it starts.
- **Decision** Verify the deployment by source readback and separate tests with
  simulated ADC inputs in the Pi venv. The test import uses hardware stubs and
  the test worker uses a simulated clock and channel reads.
- **Validation** SSH/SFTP verified all 15 manifest source hashes and the laptop
  and Pi manifest maps match. The Pi venv passed all three
  `test_ecg_processing.py` simulated-input tests. The deployment evidence is
  `.work/cache/immortals-ecg-filter-deploy-2026-12-03.txt`.
- **Known gaps** Implemented but not fully verified. Actual ECG acquisition,
  the full electrical isolation barrier and clinical measurements require
  separate verification under master Sections 3.4 and 9.
- **Recovery** The prior Pi source and manifest are in
  `/home/pi/.local/share/immortals-backups/sender-ecg-filter-20261203-190305/`.
  Restore the pair together and remove the added Pi regression file if
  rolling back this deployment. Record any subsequent deployment in this log.


## 2026-12-03 — Activate Sender v2 ECG update and check open leads off-body

- **Date and time** 2026-12-03 19:06:42 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** This log. Restarted the Sender v2 desktop process on the
  sender Pi to activate the previously deployed source.
- **Change and reason** The old monitor process predated the verified filter
  deployment. The owner confirmed all electrodes were off people. Sent
  SIGTERM to PID 4764, waited for exit, and relaunched the desktop app with
  its normal arguments and display session as PID 5364.
- **Decision** Verify startup with fresh snapshots and check the installed
  ADS1115 lead states using passive register readback, leaving acquisition
  under the normal worker.
- **Validation** SSH verified `main.py` hash prefix `453fa1487547` and two
  fresh open-lead snapshots without ECG values immediately after launch.
  Seven seconds of passive readback observed A1 near 3.30 V and A2 from
  near 0 V to 3.30 V. Later snapshots alternated lead-off labels and one
  collecting state while the pads were off. A2 readings include repeated
  reads of the same conversion. Evidence is in
  `.work/cache/immortals-ecg-off-body-restart-2026-12-03.txt` and
  `.work/cache/immortals-ecg-updated-open-leads-2026-12-03.txt`.
- **Known gaps** The cable-unplugged comparison, known-signal bench
  test and full barrier verification remain open. Open-lead checks establish
  neither live ECG accuracy nor electrical safety for patients.
- **Recovery** Use the Sender v2 desktop launcher to start the monitor
  again if needed. Source rollback is recorded in the preceding deployment
  entry.


## 2026-12-03 — Check ADS1115 after the off-body cable change

- **Date and time** 2026-12-03 19:08:20 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** This log.
- **Check and reason** The owner reported unplugging the electrode cable
  and returning the Pi to service with pads off people. Attempted to compare
  the ADS1115 lead signals with the earlier off-body readback.
- **Decision** Read the existing ADS1115 conversion and config registers at
  address 0x48 and compare with fresh monitor status. Keep the normal monitor
  as the sole owner of conversion requests.
- **Validation and failed check** The first read failed with I/O error 121.
  Retried for 10 seconds while counting errors. All 284 ADC readbacks failed
  and all 11 fresh snapshots reported the ADC I/O error. The other I²C sensor
  workers continued to report current states. No qualified ECG rate was
  produced. Evidence is `.work/cache/immortals-ecg-cable-unplugged-2026-12-03.txt`
  and `.work/cache/immortals-ecg-cable-unplugged-retry-2026-12-03.txt`.
- **Known gaps** Verify which physical connector was removed and whether the
  ADS1115 power and data path remained present. The ADC fault prevents
  comparison of both lead states. Full isolation and real-signal verification
  are still pending.
- **Recovery** Verify the intended off-body cable and ADC power setup before
  repeating the readback. The deployment rollback remains documented above.


## 2026-12-03 — Restore ADS1115 communication for the off-body comparison

- **Date and time** 2026-12-03 19:09:42 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** This log.
- **Check and reason** The owner reported turning off the ECG subsystem's
  power during the previous cable check and then restoring it. Rechecked the
  powered off-body baseline before requesting reconnection of the electrode plug.
- **Decision** Use passive readback at 0x48 and fresh monitor snapshots for
  comparison with the previous I²C failures and intermittent lead-off values.
- **Validation** A1 and A2 read 3.294–3.295 V over nine seconds. There were no
  I²C errors and all 10 fresh snapshots reported both leads off. The A2 total
  of 428 register readbacks can include multiple reads of one conversion.
  Evidence is `.work/cache/immortals-ecg-power-restored-2026-12-03.txt`.
- **Known gaps** The owner has yet to confirm the electrode plug is back in
  place for a powered, off-body retest. This baseline does not verify real
  ECG accuracy or the signal isolation barrier.
- **Recovery** Use this powered open-lead baseline when comparing cable
  configurations. Source rollback remains documented in the deployment entry.


## 2026-12-03 — Compare the ECG lead-off inputs with the electrode cable attached

- **Date and time** 2026-12-03 19:12:27 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** This log.
- **Check and reason** The owner reconnected the electrode cable for an
  off-body test. Compared lead-off ADC readings to the preceding stable
  powered baseline with the cable removed.
- **Decision** Read the existing ADS1115 conversions without changing their
  configuration and check the running monitor's fresh status.
- **Validation** Twelve seconds of Pi readback produced no I²C errors. Both
  lead-off inputs crossed the 1.65 V threshold. A2 had 187 low and 350 high
  readbacks, which can include repeated reads of a conversion. The preceding
  unplugged baseline stayed near 3.295 V on both inputs. The connected cable
  produced two short collecting states and no qualified ECG rate. Evidence
  is `.work/cache/immortals-ecg-cable-reconnected-2026-12-03.txt`.
- **Known gaps** The comparison narrows the intermittent signal to the
  conditions present with the cable connected. The cable, connector, pads
  and pickup remain possible contributors. Check with a known-good cable or
  continuity measurement. Full signal isolation and known-signal ECG
  verification remain open.
- **Recovery** Repeat the powered off-body baseline with the electrode
  cable removed to reproduce the comparison. Source rollback remains
  documented in the deployment entry.


## 2026-12-08 — Review the December prototype and update the inventory

- **Date and time** 2026-12-08 00:31:19 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/PROTOTYPE_REVIEW_2026-12-08.md`,
  `docs/hardware/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md`,
  `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/Inventory.xlsx`,
  and this log.
- **What changed and why** Reviewed the master workstreams, current code and
  dated checks against the 4 December circuit design. Recorded module wiring,
  safety and cutover findings, including the conflicting ADS1115 A0 use,
  physical UART3 TX pin, dock-sense voltage and automatic recording
  dependencies. Added the Arduino Nano and EL817GAS10 to both inventory
  formats as requested.
- **Decision** Used the 4 December guides as intended wiring and the source
  and dated Pi readings as implementation evidence. Kept the Nano count and
  exact board variant pending. Used the circuit guide's recorded quantity of
  one for the EL817GAS10. Restored the inventory table's filter and calculated
  column metadata from the previously published workbook while preserving the
  local stock and price inputs and extending its existing formats to the new rows.
- **Validation** On 8 December, the Windows project runner passed workspace
  navigation, 22 receiver tests, 18 patient/ECG tests, 21 model-free speech
  tests and website lint, types, 13 tests and the production build. The
  legacy Sender suite was skipped on Windows. `npm run test:rules` passed
  nine tests on the local demo Firestore emulator. Synthetic probes reproduced
  the UART example's accepted reserved bit and duplicate counter behavior,
  the current missing-sensor recording gate and rejection of a new gateway
  sensor group. Readback matched the v2 runtime files and speech source
  against their local manifests. The v2 manifests retain the removed
  duplicate `project.md` references from their dated snapshots.
  `python -B tools/project/check_workspace.py` passed with six components,
  29 documents and 197 local links. `git diff --check` passed.
- **Workbook validation** Inspected the rendered summary and new rows. Excel
  16.0 opened a read-only copy, filtered 27 Rana lines, recalculated a rate and
  a direct amount, and propagated the two formulas to a test row. Discarded
  the test edits. Verified the installed package with 47 entries, 74 recorded
  units including packs, INR 6,075 in 27 Rana lines and INR 14,471 in total.
  Saved SHA-256 is
  `4C9A5FC750D86FFC6D58E8BB8996535CBFA6278E12D472B27DC9DB9653629F4D`.
  Local runner evidence is `.work/cache/prototype-review-checks-2026-12-08.json`.
- **Failed checks and resolution** The first spreadsheet import presented an
  empty table-body view and its export dropped native view metadata. Used the
  authored cells with the existing worksheet package. Excel rejected the first
  staged package because the original contained empty formatted rows at 56
  and 57. Replaced those rows in place, validated row order, compared column
  dimension attributes and reran the native Excel and saved-package checks.
- **Known gaps** Physical wiring and part markings, ECG isolation, BP
  power-loss venting and the integrated bench demonstration remain open.
  The review generated local evidence and used the earlier Pi/cloud records.
- **Recovery** Pre-review files are in
  `.work/backups/inventory-prototype-review-2026-12-08`. Restore the affected
  inventory and index files from there and remove the dated review if
  rolling back. Append any correction to this log.

## 2026-12-08 — Prepare the Module 3 scale circuit and ESP32 firmware

- **Date and time** 2026-12-08 12:45:44 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Module3_Scale/README.md`, `Module3_Scale/tests/BENCH.md`,
  `Module3_Scale/firmware/ImmortalsScale/ImmortalsScale.ino`, `ScaleSensors.cpp`
  and `ScaleSensors.h` in that sketch directory,
  `docs/hardware/MODULE3_SCALE_WIRING.md`, `docs/hardware/README.md`,
  `docs/Immortals_Agent_Spec.md`, `docs/Immortals_Wiring_Guide.md`,
  `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`,
  `docs/planning/IMPLEMENTATION_STATUS.md`,
  `docs/development/PROJECT_STRUCTURE.md`, and this log.
- **What changed and why** Recorded the owner's current numbering, with
  the Pi 5 as Module 1, the Pi tab as Module 2 and the ESP32 scale as
  Module 3. Added the scale pin map, the four-half-bridge wiring, the USB
  bring-up and a two-contact power-path design with continuous operation
  through docking. Replaced the draft sketch as the active scale firmware
  and linked the new build from the earlier December Markdown drafts.
- **Decision** Kept the draft HX711/ToF signal pins and the existing BLE
  raw notification. Added a versioned calibrated notification with status
  and per-sensor boot-relative sample times. Independent HX711 and ToF
  workers keep their latest samples available to BLE and serial. Explicit
  USB calibration stores a single flash record. The two dock contacts
  carry regulated 5 V and return. A separate charger system output supports
  charge-and-run with a suitable board. Dock cutoff and battery sense are
  outside this first circuit.
- **Validation** Compared the 3 and 4 December wiring PDF pages with the
  Markdown guides and the owner update. On Windows, ran
  `arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all --build-path .work/cache/module3-scale-build Module3_Scale/firmware/ImmortalsScale`
  using the local Arduino IDE configuration, Arduino ESP32 core 2.0.17 and
  Pololu VL53L0X 1.3.1. The final pass exited 0 without compiler warnings
  and used 1,138,297 bytes of flash program space and 39,428 bytes of static
  RAM. `python -B .work/cache/module3-scale-host-check/check.py` passed
  HX711 signed-count and rail checks, ToF short-read and invalid-status
  checks, stale and unavailable reporting, saved calibration and failed
  save handling, both BLE payload formats and simulated re-advertising.
  `python -B tools/project/check_workspace.py` passed with six existing
  entry points, 30 documents and 208 links. `git diff --check` passed.
- **Failed checks and resolution** The first compile warned about possible
  raw notification truncation. Bounded the two fields by the signed 24-bit
  count difference and the validated distance range. The rebuild and the
  maximum-length notification test passed. Poppler reported display-font
  warnings on the supplied PDFs. The rendered pages and extracted pin
  tables were readable for the scale and tab.
- **Known gaps** The board enumeration found no ESP32 attached. Confirm the
  actual ESP32, HX711, load-cell wiring and power-path board, then flash and
  run the component bench checks. Accuracy, BLE over the air, dock/battery
  transitions, eight-hour runtime, pairing and Pi 5 integration remain
  open. The local results cover compilation and simulated inputs.
- **Recovery** Remove the new component and wiring guide and revert only
  this entry's navigation and numbering edits to recover the pre-build
  draft. Preserve the original PDFs, earlier working-tree edits and
  append-only log. Arduino build output and the mock probe are local to
  `.work/cache`.

## 2026-12-08 — Identify the Module 3 ESP32 before sensor wiring

- **Date and time** 2026-12-08 12:52:48 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Module3_Scale/tests/BENCH.md` and this log.
- **What changed and why** Added a bare-board check and a VL53L0X-only
  check so the owner can bring up the USB wiring in stages. The owner
  connected the ESP32 with no sensors attached and requested a wiring
  check before connecting them.
- **Decision** Keep the existing GPIO map and use the ToF board first
  on USB to verify I²C independently of the load-cell bridge.
- **Validation** `arduino-cli board list` found the CH9102 serial bridge
  on Windows COM7. `esptool --chip auto --port COM7 --baud 115200 --no-stub flash_id`
  identified a classic ESP32-D0WD-V3 revision 3.1 with 4 MB of flash.
  Automatic detection retried with the classic protocol and succeeded.
  The ROM query reset the ESP32 and wrote no flash. Offline
  `esptool --chip esp32 image_info --version 2` validated the bootloader
  and application checksums and hashes. The 1,144,880-byte application
  fits the 1,310,720-byte app0 partition at 0x10000. A text check matched
  the four signal pin constants to the wiring table.
- **Known gaps** Sensor wiring and the upload are pending. Confirm the
  load-cell wire functions and charger parts before wiring their circuits.
- **Recovery** The device flash remains as found. Revert the added
  bench-check rows to restore the earlier guide and retain the log entry.

## 2026-12-08 — Confirm the four-cell Module 3 bench layout

- **Date and time** 2026-12-08 12:58:31 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/MODULE3_SCALE_WIRING.md` and this log.
- **What changed and why** The owner has five load cells and asked whether
  one HX711 could read them. The wiring guide now specifies four matching
  half-bridge cells and a spare, and describes when full bridges can
  share one HX711 through a summing junction.
- **Decision** Retain the four-corner platform and bridge from master
  Sections 3.4 and 4.1. The actual cell count used in the circuit depends
  on the confirmed bridge wiring and the excitation-current budget.
- **Validation** Read the master plan and matched the four-cell topology to
  the proposed HX711 circuit. Windows still enumerated COM7. No connected
  load cell was tested.
- **Known gaps** The wire count, colours, bridge type and cell ratings
  are pending before connecting the bridge.
- **Recovery** Revert the load-cell clarification in the wiring guide
  and retain the append-only log.

## 2026-12-08 — Map the photographed Module 3 load-cell leads

- **Date and time** 2026-12-08 13:02:59 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `docs/hardware/MODULE3_SCALE_WIRING.md` and this log.
- **What changed and why** The owner supplied close-up and group photos
  showing five matching-looking cells with red, black and white wires.
  Added a directly usable four-splice and tap-to-terminal map, conditional
  on verifying the tap with an ohmmeter before connecting the HX711.
- **Decision** Keep the four-corner bridge and use the fifth as a spare.
  List each outer splice once so the individual joints are clear.
- **Validation** Inspected `IMG_20261208_125933.jpg` and
  `IMG_20261208_130000.jpg`. A Python Fraction circuit calculation
  confirmed that, for ideal matched arms of resistance R, each diagonal
  measures 2R and a same-direction load on any corner produces the same
  output polarity. These are model results. COM7 was still present.
- **Known gaps** The photos do not establish tap resistance or mechanical
  rating. The four cells, wiring and live HX711/ToF bench readings
  still require owner measurement and assembly.
- **Recovery** Revert this entry's colour-map and bridge-check edits
  and retain the photos in their original location and the append-only log.

## 2026-12-08 — Confirm the Module 3 load-cell centre tap

- **Date and time** 2026-12-08 13:10:51 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** This log.
- **What changed and why** Recorded the owner's multimeter readings
  before bridge assembly. The owner requested the Module 3 component
  list as the first step before the wiring instructions.
- **Decision** Use the existing four-cell bridge map with red as the
  centre tap on cells that match the measured resistance pattern.
- **Validation** The owner reported 1 kΩ red–black, 1 kΩ red–white
  and 2 kΩ black–white, which identifies red as the tap on the measured
  cell. COM7 remained present and a four-second UART listen at 115200
  baud produced no lines. The staged Arduino image matches the current
  sketch sources after accounting for Arduino-generated line directives
  and prototypes. An initial byte-for-byte comparison flagged those
  generated differences, and the normalised check passed.
- **Known gaps** Check the remaining selected cells and the assembled
  bridge. Serial silence establishes no on-device firmware or sensor
  result. Flash and bench tests are pending.
- **Recovery** The ESP32 flash was untouched. Append any measurement
  correction to this log.

## 2026-12-08 — Prepare the complete project update for GitHub main

- **Date and time** 2026-12-08 23:08:12 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths** `Module3_Scale/` (firmware sketch, sensor sources, README
  and bench checklist), `Sender_v2/main.py`, `Sender_v2/source-sha256.json`,
  `Sender_v2/tests/test_ecg_processing.py`, `docs/Immortals_Agent_Spec.md`,
  `docs/Immortals_Circuit_Build_Guide.pdf`, both `docs/Immortals_Wiring_Guide`
  formats, `docs/development/PROJECT_STRUCTURE.md` and this log,
  `docs/hardware/README.md`, `docs/hardware/MODULE3_SCALE_WIRING.md`,
  `docs/hardware/PROTOTYPE_REVIEW_2026-12-08.md`, both inventory formats
  under `docs/hardware/bom/`, and the master plan, implementation status,
  and `IMMORTALS_Patent_Search_Keyword_Expansion_Dec_2026.docx` under
  `docs/planning/`.
- **What changed and why** Prepared the 22 pending files for publication
  at the owner's request, including the Sender v2 ECG update, Module 3
  firmware and bench notes, circuit and wiring guides, planning records,
  and inventory.
- **Decision** Used one root commit and the existing project ignore rules.
  Verified that the root's Website submodule commit
  `f58db5cf7124211bbfd3413740aff2b71e6a7807` was on the standalone GitHub
  repository's `main`. Carried forward the recorded 3 December Pi sync
  hashes as deployment evidence.
- **Validation** `tools/project/run_checks.ps1` passed on the Windows laptop
  with 22 receiver, 18 patient/ECG, 21 model-free speech and 13 website
  tests. Website lint, types and production build passed.
  `python -B tools/project/check_workspace.py` checked six components,
  30 documents and 208 links with zero errors. Both staged PDFs parsed
  and the staged Word and Excel packages passed ZIP and XML checks.
  All four binary documents matched the saved files byte-for-byte.
  The staged Module 3 sketch and sensor code matched the source inputs
  of the existing ESP32 build after accounting for Arduino-generated
  line directives and declarations.
- **Failed checks and resolution** The initial firmware byte comparison
  included generated Arduino lines. The source comparison passed after
  removing or accounting for those lines. The initial staged ECG hash
  check compared Git LF blobs with CRLF deployment hashes. On Windows,
  both source files matched the manifest byte-for-byte and matched the
  staged sources after line-ending normalization. Git flagged a final
  blank line in the previously synchronized ECG test. The staged
  whitespace check passed with `blank-at-eof` disabled for that invocation
  so the test's recorded checksum could be preserved.
- **Known gaps** The legacy Sender suite requires Linux/Pi and was
  skipped by the Windows runner. The dated Sender v2 manifest retains
  the historical `project.md` path. The local checks and existing build
  comparison provide no new Pi, cloud, assembled hardware, clinical
  or field acceptance evidence.
- **Recovery** Use `git revert` on the publication commit if needed.
  The preceding GitHub `main` was
  `a5799624a81e4688f453aa23f7fc003c1cbfeaf3`. Append corrections to
  this log.

## 2026-12-09 — Flash Module 3 and capture its first USB LiDAR readings

- **Date and time** 2026-12-09 17:20:04 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths and target** `Module3_Scale/README.md`,
  `docs/planning/IMPLEMENTATION_STATUS.md`, this log, and the firmware on the
  Module 3 ESP32-D0WD-V3 revision 3.1 (4 MB, CH9102 on COM7). The local trace
  is `artifacts/validation/module3-usb-20261209-171824.txt`.
- **What changed and why** Uploaded the current sketch from `f253e40` on the
  owner's assembled LiDAR circuit. The four load cells still await connection
  to the HX711. Used the laptop serial port to read both channels while the
  Pi 5 is unavailable. A raw range requires no mount calibration. No tare,
  reference weight or mount distance was entered.
- **Build and upload** `arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all`
  for `Module3_Scale/firmware/ImmortalsScale` succeeded with the local Arduino
  IDE configuration and `.work/cache/module3-scale-build`. Program storage
  was 1,138,297 bytes and static RAM was 39,428 bytes. `arduino-cli upload
  --fqbn esp32:esp32:esp32 --port COM7 --verify` from that build succeeded.
  Espressif's uploader verified all four flash region hashes and reset the
  board. Application binary SHA-256 was
  `d7f5d6bdd76fbdae115011be21218f7a4a44dd0d5e5bbd701321ba5178e116a1`.
- **Bench evidence** PySerial at 115200 baud received frames 60 through 95
  over 17.5 seconds, from 17:18:24.947 to 17:18:42.447 local time. All 36
  distance timestamps advanced. Min/median/max range was 77/80/83 mm. The
  last frame had `w=-6515 d=80 kg=NA weight=needs_tare height_mm=NA
  height=needs_mount`. The HX711's open bridge inputs produced counts from
  -23415 to -6144. An independent parse checked sequences, timestamps,
  range statistics and both unavailable calibrated fields.
- **Checks and gaps** Windows `Win32_SerialPort` returned no rows. Plug and
  Play and PySerial both found COM7. The laptop BLE scan returned
  `POWERED_OFF`, so notifications were untested. Target distance was not
  independently measured. Bridge loading, weight/height calibration, dock
  transitions, battery runtime and Pi integration still require bench work.
  `python -B tools/project/check_workspace.py` passed (6 components, 30
  documents and 209 links), and `git diff --check` passed.
- **Recovery** The private full pre-upload image was saved with `esptool
  read_flash 0 0x400000` at
  `.work/backups/module3-com7-preupload-20261209-171536.bin` (4,194,304
  bytes, SHA-256 `03f052890545db53ae02de1f7da1791819578c5ea2252ee2ced9937819f53cde`).
  That image can restore this same board at flash address `0x0`. Append any
  corrected measurements as a follow-up.

## 2026-12-09 — Prepare the Module 3 bench results for the final push

- **Date and time** 2026-12-09 17:24:55 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths and decision** This log, `Module3_Scale/README.md` and
  `docs/planning/IMPLEMENTATION_STATUS.md` record the USB bench run above.
  The owner requested a GitHub `main` push after completion. Prepared the
  verified observations as a local commit while awaiting the physical bridge.
- **Validation and gaps** `git ls-remote --heads origin refs/heads/main`
  reported `f253e4035c0cb08ac32230a19089fa1542bbf9cf`, which contains the
  flashed sketch. The working firmware matched that commit. A fresh serial
  read returned Windows access denied on COM7. Used the saved USB trace for
  the reported values. The four-cell response still needs a measured load.
  `python -B tools/project/check_workspace.py` and `git diff --check` passed.
- **Recovery** The three documentation files at `f253e40` provide the
  pre-test reference. Append a follow-up for subsequent bench readings.

## 2026-12-09 — Diagnose the four-cell bridge and test the BLE station

- **Date and time** 2026-12-09 17:58:19 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths and target** `Module3_Scale/firmware/ImmortalsScale/ScaleSensors.cpp`,
  `Module3_Scale/README.md`, `Module3_Scale/tests/BENCH.md`,
  `docs/planning/IMPLEMENTATION_STATUS.md`, this log, and the Module 3 ESP32 on COM7.
- **What changed and why** The owner connected all four cells. USB returned
  `weight=invalid` on all 14 frames with the owner's 193 g reference in place
  and all 14 frames after removal. Added a rate-limited serial report of the
  rejected signed 24-bit word and the data-pin state after pulse 25 to locate
  the fault. The report runs outside the clock critical section. The rejection
  rule and BLE measurement format are the same as the preceding image.
- **Build and deployment** `arduino-cli compile --fqbn esp32:esp32:esp32 --warnings all`
  passed using Arduino ESP32 core 2.0.17 and the existing local build path.
  Program storage was 1,138,401 bytes and static RAM 39,428 bytes. The COM7
  upload with `--verify` passed all four region hashes. Diagnostic application
  SHA-256 `52260661d2e6195b06b44ec4b1095833db12ab38bf9dfd1f87f2bfb3d55617ea`.
  The initial COM7 capture reported Windows access denied while Arduino Serial
  Monitor was active. Opening COM7 succeeded for all three later USB captures.
- **Evidence** Local files under `artifacts/validation/` are
  `module3-bridge-usb-20261209-174930.txt` (with 193 g),
  `module3-bridge-usb-20261209-175031.txt` (empty), and
  `module3-empty-hx-diagnostic-20261209-175458.txt` (after verified upload).
  The latter captured 24 consecutive frames with three negative full-scale
  reports and DOUT high. The owner measured E+ 2.69 V, A+ 0.90 V and A−
  1.34 V relative to E−. The −0.44 V differential agrees with the clipping.
  USB LiDAR ranges in each capture are tabulated in the bench guide.
- **BLE check** A Windows Bleak client connected, subscribed to both
  characteristics, disconnected, rediscovered `IMM-SCALE` and resubscribed.
  `module3-ble-20261209-175504.txt` and `module3-ble-20261209-175517.txt`
  each hold 12 raw and 12 measurement notifications. A Python cross-check
  matched all 11 overlapping sequence numbers against USB for both timestamps
  and sensor fields. The laptop Bluetooth radio was temporarily enabled and
  restored to its original off state after the second disconnect.
- **Other checks** `python -B .work/cache/module3-scale-host-check/check.py`
  passed. A C++11 host probe passed both rails, stuck-low DOUT, suppression
  of repeated fault lines within five seconds and normal conversions.
  `python -B tools/project/check_workspace.py` passed all 6 components,
  30 documents and 210 links. `git diff --check` passed.
- **Known gaps** No tare, weight factor or mount reference was saved. Locate
  the bridge imbalance, then repeat empty, known-load, corner and return-to-zero
  measurements. A ruler reference and docking under load also require physical
  checks. The final GitHub push is pending completion of the build.
- **Recovery** Prior source is in `f514814`. The verified previous app image
  is `.work/backups/module3-f253e40-app0.bin` for the existing app0 partition
  at `0x10000`. The complete pre-project flash backup is recorded above.

## 2026-12-09 — Compare the isolated bridge and the connected HX711 inputs

- **Date and time** 2026-12-09 18:16:22 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, recording the owner's meter readings.
- **Changed paths and reason** `Module3_Scale/tests/BENCH.md` and this log.
  Recorded the individual measurements to locate where the unloaded offset
  arose before attempting a calibration write.
- **Validation and decision** The four adjacent resistances with the reds
  disconnected were 1.488, 1.486, 1.488 and 1.488 kΩ. Initial excitation-only
  measurements to E− implied a 110 mV differential, conflicting with a direct
  0.6 mV measurement. Repeated the direct measurement at the free wires and
  the connected pads on the same DC range. The owner reported −0.001 V for
  red 2 minus red 4 and explicitly confirmed +0.43 V with red probe on A−
  and black probe on A+. This establishes −0.43 V in signal polarity on the
  connected board. The previous empty capture showed the negative ADC limit.
- **Known gaps** COM7 was absent on the attempted reconnect capture. The
  equal-input jumper check requires laptop USB and owner confirmation of the
  temporary wiring. The meter readings alone do not distinguish a bad joint,
  incorrect pad connection or a fault on the amplifier board.
- **Recovery** Remove the temporary input jumper with all supplies unplugged
  before restoring red 2 to A+ and red 4 to A− for the next bridge test.
  Source and the previous bench notes are in `263a128`.

## 2026-12-09 — Run equal-input and signal-swap checks over BLE

- **Date and time** 2026-12-09 18:30:27 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, with owner-performed wiring and meter measurements.
- **Changed paths and decision** `Module3_Scale/tests/BENCH.md` and this
  log. Used BLE to capture both physical tests because the laptop supplied
  power but no serial port was enumerated. Kept the same firmware and
  calibration throughout to compare the effect of the signal wiring.
- **Evidence** With red 2 lifted and A+ jumpered to red 4 at A−, the owner
  measured 0 V differential, 0.96 V on the joined inputs, 2.70 V excitation
  and 3.33 V VCC. `artifacts/validation/module3-ble-input-jumper-20261209-182014.txt`
  contains 12 finite raw counts (−165,919 to −165,817), sequences 557–568,
  and weight status 3. With the jumper removed and the signal leads swapped,
  the owner measured A+ 0.96 V and A− 1.53 V, a differential of −0.57 V.
  `artifacts/validation/module3-ble-swap-20261209-182844.txt` contains 12
  consecutive invalid weights, sequences 408–419. A Python readback checked
  both packet series. The laptop radio returned to its original off state.
  AVIA Semiconductor HX711 Table 2, p. 3, gives the common-mode limit as
  AGND + 1.2 V through AVDD − 1.3 V. `pypdf` text extraction and a Poppler
  page render confirmed the table after PyMuPDF was unavailable. Poppler
  reported two missing display fonts, but the limits were legible.
- **Gaps and recovery** Verify continuity from the cell-side wires through
  their connections to the actual A input pads. No reference was saved and
  the equal-input jumper was removed before the swap. The baseline wiring
  is red 1 to E+, red 2 to A+, red 3 to E− and red 4 to A−. Make wiring
  changes with the supplies disconnected. Source is at `263a128`.
- **Workspace validation** `python -B tools/project/check_workspace.py`
  passed 6 components, 30 documents and 210 local links. `git diff --check`
  passed for the bench notes and this log.

## 2026-12-09 — Identify the Module 3 HX711 pads and accessible probe points

- **Date and time** 2026-12-09 18:44:56 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex.
- **Changed paths and reason** `Module3_Scale/tests/BENCH.md`, this log and
  the local annotated image `artifacts/validation/module3-hx711-probe-points.jpg`.
  The owner supplied five photographs after reporting that glue covered
  the load-cell connections. Identified probe points at the jumper crimps
  and the HX711 instead of requiring access to the gauges.
- **Inspection** Reviewed the owner's `1.jpeg` through `5.jpeg` at the workspace
  root. Photos 4 and 5 show the same six `P2` pads in different orientations.
  Photo 5 establishes that both channel B signal pads are exposed. Photos
  2–4 show the removable signal jumpers. Crops of photos 3 and 5 were
  annotated in a separate local image. The first preview clipped a crimp
  label; the corrected preview showed each probe point and the full text.
- **Limits and recovery** The underside of the carrier is outside these
  views. Electrical continuity and weight calibration remain open. No
  firmware or calibration was changed in this step. The original photos
  remain as supplied; the prior bench text is at `74376b9`.

## 2026-12-09 — Prepare a channel B comparison on the same HX711

- **Date and time** 2026-12-09 19:00:59 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, with owner-performed wiring and meter measurements.
- **Changed paths** `Module3_Scale/firmware/ImmortalsScale/ImmortalsScale.ino`,
  `ScaleSensors.h` and `ScaleSensors.cpp` in that sketch directory,
  `Module3_Scale/README.md`, `Module3_Scale/tests/BENCH.md`,
  `docs/hardware/MODULE3_SCALE_WIRING.md` and this log.
- **What changed and why** The crimps on cell 4 to A+ and cell 2 to A−
  measured 0.8 Ω and 0.5 Ω respectively in the swapped wiring. The photo
  confirmed that B is accessible. Added a compile-time B/32 build to test
  the same bridge on the other input. A/128 remains the default. The B build
  clocks pulse 26, discards the reset word and four settling conversions at
  startup or after a sample gap, and has a separate calibration record. The
  A build reads the original record. Firmware prints the input at boot.
- **Local validation** Arduino CLI with ESP32 core 2.0.17 built both targets
  with `--fqbn esp32:esp32:esp32 --warnings all`. The default used 1,138,461
  bytes of program storage and the build with `--build-property
  compiler.cpp.extra_flags=-DIMMORTALS_HX711_INPUT_B=1` used 1,138,545 bytes.
  Both used 39,428 bytes of static RAM. B application SHA-256 is
  `8c4ffb681f61880c04e26b6cd3c33ba2d41638bc99c8a8c73399fa3808afdc85`
  and the binary contains the B/32 boot message. The existing host suite
  `.work/cache/module3-scale-host-check/check.py` passed. A separate C++11
  probe in `.work/cache/module3-channel-tests` passed for 25/26 clock
  pulses, starting and post-gap samples, clipping recovery, and independent
  calibration keys including legacy A data. `python -B tools/project/check_workspace.py`
  passed 6 components, 30 documents and 211 links. `git diff --check` passed.
- **Bench status** With red 2 on B+ and red 4 on B− and the platform empty,
  the owner measured 1.34 V on each B pad relative to E− and 0 V directly
  across the pads. The laptop reported USB descriptor failure (Code 43) at
  the same physical hub location as the previously identified CH9102. The
  targeted device restart reported access denied. Asked the owner to change
  USB port or cable. At entry time the B image had yet to reach the ESP32.
- **Recovery** The original A wiring and a default build restore A/128 and
  its saved calibration. The previously flashed A diagnostic image remains
  in `.work/cache/module3-scale-build`, with its source at `263a128`.

## 2026-12-09 — Record Module 3 inventory while the load-cell mount is being made

- **Date and time** 2026-12-09 22:16:49 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, at the project owner's request.
- **Changed paths** `docs/hardware/bom/Inventory.md`,
  `docs/hardware/bom/Inventory.xlsx` and this log.
- **What changed and why** Recorded the ten stock entries assigned to the
  weight and height station. Corrected the owned load-cell count to five.
  Four form the bridge and one is spare. The final inventory-parts circuit
  allocates one 21700 cell, one TP4056, the sole MT3608, one MBR4045PT
  and one two-pin pogo pair. The XL6009E1 stays spare. Photos 2, 6 and 7
  show the electronics carrier and the temporary green platform. The
  purchase source of the brown carrier and jumper leads is unknown.
- **Decision** Added a filterable numeric `Module 3 qty` column alongside
  the stock and cost records. Allocations do not reduce purchase quantities.
  The owner reported one TP4056 for the scale. The Rana invoice records
  two purchased. Power and dock allocations record the chosen circuit.
  The recorded sensor checks used laptop USB.
- **Earlier bench evidence** The B/32 upload on COM7 verified four flash
  regions. The 19:08:35 boot printed `HX711 input=B gain=32`. After the
  owner seated the board, 21 empty readings had a median of −177,878 counts.
  At 19:15:47 the empty `TARE` returned `OK saved`. A subsequent 193 g
  run gave a median of +1,894 tared counts. The 24 readings after the last
  confirmed removal had a median of +4,202. The recorder skipped the
  calibration command and the ESP32 still reported `kg=NA`. Sources are
  the local upload log `.work/cache/module3-b32-upload-20261209-190535.txt`
  and the boot, seated-empty, empty-tare, centre-cal193 and repeat-cycle
  captures under `artifacts/validation/module3-b32-*.txt`.
- **Inventory validation** On the Windows laptop, the saved Markdown and
  XLSX matched on all 47 item names, ten assigned entries and all 27 Rana
  bill lines (₹6,075). Excel 16.0 opened the saved workbook. Filtering
  `Module 3 qty > 0` returned exactly the ten assigned rows. The full
  ledger shows 75 recorded units including packs and ₹14,471. Live totals,
  direct-amount overrides, formula propagation to an added row, row heights
  and free scrolling passed in a disposable Excel session. The original
  drawing, table style and cost formulas were preserved. Formula and
  worksheet-order checks passed. Reviewed the rendered entries and header.
  Workbook SHA-256 is `f773a39074be3a379fdca0742e0839abe789af993c31d1f5fa387580ad516c64`.
  `python -B tools/project/check_workspace.py` passed 6 components,
  30 documents and 213 links. `git diff --check` passed.
- **Tool recovery** The calculation-settings helper called POSIX-only
  `os.fchmod` on Windows. Re-ran it on the staged workbook with a Windows
  file-handle adapter, then checked the saved package and opened it in Excel.
- **Known gaps** Testing is paused at the owner's request while the load-cell
  mount is made. Repeat tare on the finished platform before calibration.
  Weight repeatability, the height reference, charging, battery runtime and
  continuity of power through docking still need bench verification.
- **Recovery and publication** Both previous inventory files are at
  `ccb0e6e`. The owner requested this inventory and the four pending Module 3
  commits on GitHub `main`. The remote tip before publication was `f253e40`.

## 2026-12-09 — Organize project documentation around the three physical modules

- **Date and time** 2026-12-09 22:45:37 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, at the project owner's request.
- **Changed paths** Root `README.md`, `AGENTS.md` and `.gitignore`.
  Under `docs/`, the documentation index, `architecture/`, `hardware/`
  (including `bom/README.md` and both inventory formats), `planning/`,
  `research/patents/`, `development/PROJECT_STRUCTURE.md`, this log and
  `development/organization/2026-12-09-moves.json`. Also changed
  `Module3_Scale/README.md`, `Module3_Scale/tests/BENCH.md`, the archive and
  artifact indexes, `archive/references/legacy-project-report-2025/README.md`,
  `tools/project/README.md`, `tools/project/check_workspace.py` and
  `tools/project/build_wiring_pdf.py`. The move record gives all source and
  destination paths, including the new dated documentation archive.
- **What changed and why** The December drafts gave the tab and scale the
  opposite numbers. The master, documentation index, status pages and bench
  guides now use Module 1 for the Raspberry Pi 5 main unit, Module 2 for the
  Raspberry Pi Zero 2 W touchscreen tab and Module 3 for the ESP32 weight
  and height station. The gateway has its own role. Added a guide per module
  and a shared interface reference. The station guide matches the B/32 bench
  build, four wired cells, one spare and the two-contact power dock. The Pi 2
  stock note identifies the earlier tab trial. The Pi Zero 2 W is the target.
- **Organization decisions** Removed 14 superseded documents from active
  navigation and preserved their originals in `archive/documentation/2026-12-09/`.
  Moved four current research files to `docs/research/patents/` and seven owner
  photos to `artifacts/validation/module3/2026-12-09/photos/` on the bench
  laptop. Kept deployed component roots, release evidence, master appendices
  and the website submodule pin intact. The printable manual is generated
  from the same three Markdown wiring guides to keep pin assignments in sync.
- **Verification on the Windows laptop** `python -B tools/project/check_workspace.py`
  passed for 7 component entry points, 33 documents and 184 local links.
  With `--record docs/development/organization/2026-12-09-moves.json`, all
  25 moves matched their hashes. An export of the Git index with the pinned
  website checkout also passed, with all 18 published files present and
  seven local photos correctly reported absent. The 18 published relocations
  match their original Git blobs. The role audit covered 37 active Markdown
  files, three PDFs, three Word files and three Excel files. The master
  appendices matched the previous revision. `git diff --cached --check` passed.
- **Printable and stock records** Visually reviewed all five pages and
  verified the PDF links. Rebuilding with ReportLab 4.2.0 and markdown-it-py
  3.0.0 reproduced SHA-256
  `367bdfd1a9155dce38f3e4b59a7a82e5132721a1fb24fe982a87ee83c495c23c`.
  Only `Inventory.xlsx` cells `J12` and `J13` changed. Excel 16 opened the
  workbook and passed the allocation filter, cost totals, amount override
  and formula propagation checks.
- **Regression and corrections** `tools/project/run_checks.ps1` passed workspace,
  receiver, patient v2, model-free speech and website checks, including the
  production build. The legacy sender suite requires Linux `fcntl` and was
  skipped on Windows. Corrected an unsupported subscript glyph in the manual
  and a role-audit expression that had flagged the ESP32's own controller row.
  The bundled audit interpreter lacks the Markdown parser. The documented
  Python 3.11 environment rebuilt the manual and produced the matching hash.
  The local reports, rendered pages and comparison build are under
  `.work/cache/docs-organization-20261209/`.
- **Open work and recovery** Physical testing is paused while the owner makes
  the load-cell mount. Weight and height calibration, battery and dock
  acceptance, runtime and Pi collection remain open. For published files,
  revert the documentation commit or recover an original from `a8121d1`.
  To restore local photo locations, use the move record's source, destination
  and SHA-256 values on the bench laptop.

## 2026-12-10 — Match the Module 1 pick list to stock and map the whole suitcase circuit

- **Date and time** 2026-12-10 00:41:45 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, at the project owner's request.
- **Changed paths** `docs/hardware/MODULE1_MAIN_WIRING.md`,
  `docs/hardware/MODULE_WIRING_GUIDE.pdf`, the Module 1 pointer in
  `docs/hardware/bom/Inventory.md`, and this log.
- **What and why** The owner needed quantities for one Pi 5 suitcase and
  terminal-to-terminal instructions. Expanded the maintained guide with
  stock and loose-parts tables, a 40-pin header card, DC sources and returns,
  current sensors/radio, proposed isolated ECG, GPS, pressure actuators and
  tubing, both docks, portable power and battery sensing. Quantities describe
  a proposed pick from existing stock. The workbook records the owner's count.
- **Decisions** Paired the present ADS1115 ECG wiring with Sender v2. The
  divider can use A0 only after the isolated UART and battery telemetry
  cutover. Counted the scale's diode, mating pair and platform once. Recorded
  the conditional shared-cathode clamp option, the open second valve air
  route and the competing uses for the remaining perfboard. The combined
  PDF was generated with the contemporaneous Module 2 working-tree guide.
- **Inventory and signals, Windows laptop** A read-only openpyxl and
  Markdown table comparison covered all 47 stock names, all ten Module 3
  allocations and the stock figures of all 28 Module 1 pick-list entries.
  Cross-checked the 40 physical header positions and active GPIOs, the
  ADC/lead-off, I²C and USB settings in Sender v2, and the nominal 3.04 V
  divider output at 16.8 V. The official Pi firmware table confirms UART0
  on GPIO14/15 and UART3 on GPIO8/9, including the optional flow-control
  conflict on GPIO16. Direct vendor web requests returned HTTP 403, the
  GitHub tree API hit a certificate error and a guessed GPIO page returned
  404. Retrieved the official power guide, Pi 5 board definition and UART
  overlay documentation from the raw Raspberry Pi repositories.
- **Print and workspace checks** `python -B tools/project/build_wiring_pdf.py`
  and a separate `--output` build reproduced SHA-256
  `38ed2128cd3e214d2d7dfcac768273abf3427ccb3ce658065338c8c175a8301d`.
  The 17 A4 pages include Module 1 on pages 1–10. pypdf text comparison
  matched all three Markdown sources and 18 distinct link destinations.
  pdfplumber found all text inside the margins. Rendered with Poppler at
  125 dpi and visually inspected the pages. Poppler warned about two
  unavailable display fonts. The printed text uses Vera and Courier, and
  the embedded Vera faces cover the source's non-ASCII characters.
  Evidence is in `.work/cache/module1-inventory-wiring-20261210/`.
  `python -B tools/project/check_workspace.py` and
  `tools/project/run_checks.ps1 -Only workspace` passed (7 component entry
  points, 33 documents, 204 local links). `git diff --check` passed.
- **Known gaps** The physical integration is **In progress**. No Pi,
  electrical, pneumatic, isolation or patient testing was performed.
  Nano variant/count, the tab dock pair, driver and supply ratings, pack
  markings, protection, charging and bench acceptance remain open.
- **Recovery** Recover the previous Module 1 text from `6025a09`, remove
  its pick-list pointer from the inventory and rebuild the combined PDF
  from the three then-current guides to retain independent module edits.

## 2026-12-10 — Finish the Module 2 stock and wiring guide and print it separately

- **Date and time** 2026-12-10 01:09:30 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, at the project owner's request.
- **Changed paths** `docs/hardware/MODULE2_TAB_WIRING.md`,
  `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`,
  `docs/hardware/MODULE_WIRING_GUIDE.pdf`, `docs/hardware/README.md`,
  `docs/hardware/bom/Inventory.md`, `tools/project/build_wiring_pdf.py`,
  `tools/project/README.md` and this log.
- **What changed and why** Completed the other chat's saved tab draft. The
  stock and cable lists, port and sensor wiring, battery circuit and bench
  checks now print as a standalone six-page guide. Added the 40-pin header
  card, the separate regulator's two input connections and the perfboard
  allocation shared with the suitcase. Linked the printable from the
  hardware index and inventory. The workbook stock count is the source.
- **Decision** Added a module selector to the existing PDF generator so the
  standalone and combined editions use the same Markdown. Rebuilt the
  missing combined manual at the path used by the documentation indexes.
  Preserved the existing 17-page `MODULE-1_WIRING_GUIDE.pdf` with its
  previous SHA-256 from the Module 1 entry.
- **Stock and wiring checks on the Windows laptop** Read the 47 stock
  entries from the Excel workbook and cross-checked the 11 rows in the tab
  pick list and the shared stock allocations. Checked all 40 header
  positions, active pin functions, the INA219 orientation, power path and
  the illustrative 3.7 A battery load calculation. The 3,000 mAh flat pack
  and a qualified charge-and-run supply have no stock rows. The only
  confirmed dock mating pair is allocated to Module 3.
- **PDF checks** `python -B tools/project/build_wiring_pdf.py --module 2`
  produced six A4 pages, SHA-256
  `57295de1795557e6fc404b68c5e416b187153fe24f1486ac860895d8171065fe`.
  The default command produced 18 pages, SHA-256
  `90934d2722ce26c09ae55ad32503988cae0f7d774f311c8c8ee659e47f575206`.
  Both `--output` builds reproduced their respective file byte for byte.
  The CLI rejected an out-of-range module in a negative test. Extracted
  text, page numbers, six standalone and 18 combined unique link targets
  matched their sources. pdfplumber found all text inside the margins.
  Rendered with Poppler and visually inspected all six tab pages. PDFium
  pixel comparisons matched all 18 combined page bodies against the
  standalone tab or prior Module 1/3 pages. Poppler reported missing
  display fonts Symbol and ArialUnicode. Neither is used in these PDFs.
- **Workspace and gaps** `python -B tools/project/check_workspace.py`,
  `tools/project/run_checks.ps1 -Only workspace` and `git diff --check`
  passed (7 component entry points, 33 documents, 206 local links).
  Module 2 hardware design is **In progress**. Verify Zero availability,
  screen model, CSI ribbon, battery, dock and emitter ratings on the bench.
  No tab assembly, hardware test, runtime deployment or patient transfer
  was performed.
- **Recovery** Evidence and the byte-checked pre-existing tab draft
  `tab-before.md` are under
  `.work/cache/module2-tab-pick-wiring-20261210/standalone/`. Restore
  that draft and rebuild the combined manual to recover the previous tab
  text. The earlier generator and navigation are in `6025a09`.

## 2026-12-10 — Battery-powered suitcase and USB Zigbee, with both detachable docks

- **Date and time** 2026-12-10 01:48:47 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, using the owner's 10 December stock and prototype clarification.
- **Changed paths** `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/Inventory.xlsx`,
  `docs/hardware/bom/README.md`, `docs/hardware/README.md`,
  `docs/hardware/MODULE1_MAIN_WIRING.md`, `docs/hardware/MODULE2_TAB_WIRING.md`,
  `docs/hardware/MODULE3_SCALE_WIRING.md`, `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`,
  `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`, `docs/hardware/MODULE_WIRING_GUIDE.pdf`,
  `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`,
  `docs/planning/IMPLEMENTATION_STATUS.md`, `tools/project/build_wiring_pdf.py`,
  `tools/project/README.md` and this log.
- **Stock and cost** Recorded two complete two-pin mating pairs, one per detachable unit,
  and one owned Pi 5 USB-C wall adapter for testing. Kept the original ₹1,897 dock-line
  amount as an override because the owner supplied a quantity and no additional price.
  The unpriced adapter has blank price inputs. Reserved the owned MT3608 for Module 3 and
  recorded the additional tab booster as a shortage. Allocated one TP4056 and one MBR4045PT
  to each detachable unit. One dual package remains for the three actuator clamp paths.
- **Power and interfaces** Recorded four separately regulated branches on the protected
  main pack. Feeding both dock bucks directly from the switched pack avoids making them
  dependent on the actuator rail's dropout. The dedicated Pi 5 USB-C source powers the
  sender XBee via its USB/CP2102 carrier. The tab trials the scale circuit with a
  high-side INA219 shunt and a booster sized to the actual tab load. Documented external
  pack charging, conditional lid charging, under-load measurements and an offline gateway
  acknowledgement test. The master differs from its pre-edit copy only by the dated
  clarification in section 3.4. No source synchronization or hardware status promotion.
- **Workbook verification** Authoring used the spreadsheet artifact tool. Retained the
  workbook's original parts, drawing, table style, custom view, filters and calculated
  columns, extending ranges for the adapter. `verify_stock.py package` reconciled
  all 48 items and quantities to Markdown, all 27 Rana lines (₹6,075), 77 recorded
  units, ten positive Module 3 allocations and ₹14,471 total. Native Excel 16 opened the
  published workbook, recalculated, filtered both categories, extended the formulas to
  a trial row and passed blank/zero/override, quantity-change and edited-row height
  checks. Trial changes were discarded. Rendered and inspected the stock edits.
- **Diagnostic checks** The worksheet-order/error-cache, calculation-default and scoped
  input/summary formula checks passed. Widening the formula linter scope to the native
  rate/amount columns also flagged the template's existing `ISNUMBER` guards, reproduced
  on the prior workbook. Preserved these columns' handling of blank and numeric zero and
  verified the inherited formulas in Excel. Readback used Python UTF-8 mode for rupees.
  The gateway settings are in `Receiver_v2/receiver_config.json`. Both actual configs
  agree on the two peer addresses, CP2102 USB serial and 115200 baud. Recalculated the
  illustrative tab input as 3.68 A before diode/shunt losses at 5 V, 2 A, 3.2 V cell
  and 85% efficiency. No tab load measurement is claimed.
- **PDF and workspace verification** The generator now prints the two wiring overviews in
  fixed-width text. Ran `python -B tools/project/build_wiring_pdf.py` and its
  `--module 1` / `--module 2` variants. The standalone guides have 12 and 7 pages and
  the combined guide has 21. Rebuilds were byte-identical. Checked extracted body text
  against each Markdown source, PDF links, text bounds, page numbering and rendered body
  pixels against the combined guide. Visually inspected Poppler renders. The renderer
  reported missing display fonts Symbol/ArialUnicode. The PDFs reference Vera Sans,
  Courier and Helvetica. `python -B tools/project/check_workspace.py`,
  `tools/project/run_checks.ps1 -Only workspace` and `git diff --check` passed.
- **Known gaps** Hardware design is **In progress**. Confirm pack label/protection and
  charger, fuses/wiring, blue buck and USB-C delivery, dock ratings, actuator regulation
  and clamps, tab low-cell draw and charge termination. Battery-only simultaneous loads,
  dock transitions, Zigbee acknowledgement on battery and runtime await physical tests.
- **Recovery** Hash-checked copies of all 15 pre-edit files, including the working
  tree's earlier edits and 17-page combined document formerly named Module 1, are under
  `.work/backups/20261210-013025-prototype-power/` using repository-relative paths.
  Restore affected documents and generator from that snapshot if required. Append a
  reversal here to preserve history. Local verification scripts, workbook renderings
  and PDF checks are under `.work/cache/prototype-power-20261210/`.

## 2026-12-10 — Pi 5 header image, module shortages and pressure circuit

- **Date and time** 2026-12-10 09:54:49 +05:30 (Asia/Calcutta, UTC+05:30).
- **Author** Codex, using the owner's workshop stock confirmation and publication request.
- **Changed paths** `docs/hardware/MODULE1_MAIN_WIRING.md`,
  `docs/hardware/MODULE2_TAB_WIRING.md`, `docs/hardware/MODULE3_SCALE_WIRING.md`,
  `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`, `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`,
  `docs/hardware/MODULE_WIRING_GUIDE.pdf`, `docs/hardware/figures/pi5-module1-header.png`,
  `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/Inventory.xlsx`,
  `docs/hardware/README.md`, `tools/project/build_pi5_pin_map.py`,
  `tools/project/build_wiring_pdf.py`, `tools/project/README.md` and this log.
- **Stock decision** Recorded owner-confirmed tubing, bladder, pressure-release valve,
  cables, wiring, resistors and capacitors as seven unpriced items of unreported quantity.
  Recorded the diode confirmation against the existing three MBR4045PT packages because
  no additional count or type was supplied. The PDF purchasing sections list the parts
  required by each module, including conditions for substitutes and bench equipment.
  The eight confirmed groups remain available in the pick lists and circuit instructions.
- **Circuit decision** Generated the top-view GPIO image from the same 40-pin table
  used on the bench. Added PDF bookmarks for module and section headings. The previous
  pressure draft assigned one manifold branch and left the second valve role open.
  The proposed arrangement uses the two existing normally closed solenoids on parallel
  exhausts, with V1 metering deflation through a restriction and V2 exhausting freely. The pump,
  bladder/test vessel, pressure sensor, reference gauge and independent release share
  one pressure manifold. The guide specifies port directions and power-loss checks.
- **Workbook checks** Verified all 55 stock names against the written ledger, the
  27 original supplier lines totaling ₹6,075, 77 counted units and ₹14,471 recorded.
  The native Excel 16 check passed for filters, formula propagation, row heights,
  unpriced quantity-pending rows and zero-cost overrides. Workbook package features
  and the ten positive Module 3 allocations passed preservation checks. Calculation
  defaults, scoped formula and worksheet-order/error-cache checks passed. Reviewed
  the saved workbook renderings.
- **PDF checks** `python -B tools/project/build_pi5_pin_map.py` and
  `python -B tools/project/build_wiring_pdf.py` (combined, `--module 1`, `--module 2`).
  Checked all 40 physical pin identities against the GPIO Zero Pi 5 J8 definition and
  orientation against Raspberry Pi documentation. Confirmed one pixel-identical
  embedded map in each applicable PDF. Compared every PDF body to Markdown, local
  link targets, bookmark destinations, text bounds, page numbers and rendered page
  bodies. Standalone guides contain 13 and 7 pages and the combined manual 22.
  The filtered lists occur on standalone page 1 and combined pages 1, 14 and 21.
  The pin image and pneumatic circuit appear on pages 5 and 10. Rebuilds were
  byte-identical. Visually reviewed Poppler renders. Its warnings concern unused
  system display fonts Symbol and ArialUnicode.
- **Workspace and diagnostics** `python -B tools/project/check_workspace.py`,
  `tools/project/run_checks.ps1 -Only workspace` and `git diff --check` passed.
  A preliminary inline text scan misquoted newlines. The file-based check verified
  all three PDFs' source sections against the requested exclusions. Used explicit
  paths for the older circuit sources after PowerShell rejected a brace pattern.
- **Acceptance and recovery** The pneumatic layout is **In progress**. Actual flow
  directions, sensor and release ratings, automatic venting on power loss and battery
  runtime still need hardware tests. The owner requested publication on GitHub
  `main` together with the preceding module documentation changes. Hash-checked
  pre-edit files are in `.work/backups/20261210-094131-pinmap-pneumatics/`.
  Validation outputs and scripts are in `.work/cache/pinmap-pneumatics-20261210/`.
  A Git revert of the publication commit recovers the prior shared revision. Use the
  private snapshot for the state immediately before these corrections.

## 2026-12-10 — Deploy the headless Module 1 sender and direct tab network

- **Date and time** 2026-12-10 18:25:30 +05:30 (Asia/Calcutta, UTC+05:30). **Author** Codex, at the project owner's request.
- **Changed paths** `Sender_v2/module1.py`, `module1_sensors.py`, `module1_links.py`, `module1_ap.py`, `module1_config.json`, `immortals-module1.service`, `immortals-module1-ap.service`, `tests/test_module1.py`, `patient_common.py`, `patient_sender.py`, `sync.py`, `source-sha256.json`, `MODULE1.md` and `README.md` in the sender checkout. Updated the root `README.md`, `docs/architecture/HARDWARE_INTERFACES.md`, `docs/development/PROJECT_STRUCTURE.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. Local evidence is in `artifacts/validation/MODULE1_DEPLOY_2026-12-10.txt` and `artifacts/validation/MODULE1_CHECKS_2026-12-10.json`.
- **Change and decision** Replaced the Pi 5 desktop launch with one headless acquisition, accessory and radio application in the existing sender venv. Preserved the established patient store, ID allocation, immutable draft/release flow, sensor algorithms and v3 gateway protocol. Nested SQLite transactions commit a tab command with its replay receipt. The tab can fetch display records and waveforms, send controls, temperature, notes, microphone chunks and images, and retry deliveries after switching sessions. Media writes use bounded streaming, a checksum and durable local commit. The scale reader handles independent boot clocks, reconnects, wrap, repeated samples, freshness and calibration status. The wired workers use MAX30102, isolated Nano ECG and GPS, with optional bench inputs for the divider and HX710B. The absent radio keeps retrying with rate-limited identical warnings.
- **Transfer decision** Measurements, event metadata and up to 4 KiB of original media travel in existing Zigbee submissions. Large originals use a separately queued SFTP upload, fsync, rename and SHA-256 readback to avoid repeatedly sending large files as patient records. Original-file delivery and cloud or manifest acknowledgements have separate states. The Pi holds the sending key. The separate receiver was outside this change. It still needs to enroll the public key and supply a verified host key for bulk commissioning.
- **Pi configuration** Pinned SSH identified a Raspberry Pi 5 Model B Rev 1.0. Saved the current NetworkManager profile machine-wide, priority 999, infinite retries, 2.4 GHz. The other 18 saved Wi-Fi profiles are manual for development. The AP uses an unmanaged virtual interface, WPA2 and DHCP at `10.73.1.1/24`, with no default route offered to tab clients. Linux manages it with a separate network unit. Enabled BlueZ and verified the saved rfkill state. Prepared the Pi 5 UART3 overlay and SPI0 release in `/boot/firmware/config.txt` for the next boot. Preserved the active desktop session. The database backup passed SQLite quick_check. Disabled the v2 XDG autostart and moved its manual desktop launcher into the rollback directory.
- **Local and target software checks** `tools/project/run_checks.ps1 -Only workspace,patient` ran 28 tests on Windows, 26 passed and two platform-specific tests skipped. The unchanged receiver validator and gateway store durably accepted the new patient submission and preserved the tab fields. On the deployed Pi, its venv ran `python -B -m unittest discover -s tests -p test_module1.py -v` (nine passes and the laptop-only gateway source check skipped) and the three existing simulated ECG tests passed. Tests covered duplicate delivery across transports, identity conflict, rollback, session switch, restart, independent scale times, frame loss, NMEA, partial/bad uploads, TLS send/display/download, and replay of a 16 KiB original through an isolated real OpenSSH SFTP subsystem. Fixtures used temporary databases. The actual gateway, cloud and hardware circuits were not test targets. Workspace navigation passed for seven component entry points, 33 documents and 222 local links. `git diff --check` passed.
- **Deployment verification** Source synchronization followed by a fresh pinned SSH/SFTP session checked all 23 source files, the manifest bytes, both installed system units and the installed root-owned AP helper against the laptop. Manifest SHA-256 `9bd90b7e2148a0f20b1e8f49e13dfe4c3585a8a5517131f19ba05e3b9bde3f6d`. Both services were enabled and running with zero automatic restarts after deliberate restart. A certificate-checked request to the actual AP address returned status, both Wi-Fi and RFCOMM listeners reported listening, and an incorrect token was rejected. Checked the on-disk NetworkManager flags and saved-key presence without reading a secret into the evidence. SSH remained accessible at its development DHCP address and no legacy sender process was running. Windows active WLAN scanning detected the Pi's WPA2/CCMP SSID on 2.4 GHz while the Pi station remained connected on channel 1.
- **Diagnostic corrections** Initial Windows test imports lost the temporary hardware stubs and reloaded SQLite exception classes. Scoped only the unavailable modules in the test harness and reran both suites. The remote non-root PATH omitted rfkill; the absolute path worked. BlueZ initially returned Busy while unblocking and subsequently reported Powered yes. The AP needs several seconds after service activation to beacon. A cached Windows scan missed it; an explicit WLAN scan found it. An early PowerShell wildcard source lookup was rerun against the component directory. The disconnected USB radio reported its expected missing serial port while the rest of the service answered requests.
- **Known gaps** **Implemented but not fully verified** against the master. Real tab UI and pairing, Module 3 address, weight/height calibration, Nano reference and simulator, GPS fix, physical pressure/divider wiring, gateway RF and bulk delivery, cold-boot reconnection with and without the hotspot, battery-only load and field acceptance await commissioning. The pressure reader reports raw bench counts. No pump/valve drive or BP estimate is enabled. No physical readings or clinical acceptance are claimed.
- **Recovery** On the Pi, `/home/pi/.local/share/immortals-backups/module1-20261210-173255/` holds the pre-change launchers, changed legacy source and manifest, patient database snapshot, original firmware config, previous Wi-Fi band and per-profile autoconnect settings. Stop and disable both Module 1 units before restoring the v2 launchers and their source. Match the ADC wiring to the release before starting it. For network rollback remove the dedicated AP interface and its NetworkManager override, reload the config and restore the saved profile flags by UUID. The database has additive tables; keep new records and media when reverting the executable. Use the database snapshot only for separate data recovery. The laptop source baseline is `5a6d2be`.

## 2026-12-10 — Preserve the pending Module 1 baseline for dashboard publication

- **Date and time** 2026-12-10 21:09:30 +05:30 (Asia/Calcutta). **Author** Codex.
- **Paths and decision** Published the already prepared Module 1 sources, services, tests, manifest and documentation listed in the preceding entry, plus the existing owner-supplied `CASE RING(LOAD CELL).stl` and `MAIN CASE(LOAD CELL).stl` in their original locations. The owner requested both repositories' complete working changes on main. Keeping the baseline in its own commit makes the subsequent patient-record changes independently reversible.
- **Verification and limits** Reran `tools/project/run_checks.ps1 -Only workspace,patient` on Windows. Workspace navigation passed (33 documents, 222 links). Patient tests passed (26 passed, two platform-specific skips). Checked the two CAD files' SHA-256 digests and lengths (34,684 and 124,884 bytes). Fit and printability were not tested. No new Pi synchronization in this step. A wildcard source scan failed in PowerShell; repeated it with rg directory globs.
- **Recovery** The previous shared root revision is `5a6d2be`. The preceding entry records device rollback. Reverting this baseline commit restores the prior source layout.

## 2026-12-10 — Patient history, partial encounters, Firestore and the dashboard move

- **Date, time and author** 2026-12-10 21:55:16 +05:30 (Asia/Calcutta, UTC+05:30). Codex, at the owner's request for a continuous directory, report-style ECG, complete PDF, non-image Firebase data flow and publication on both main branches.
- **Changed paths** Parent `.gitmodules` and dashboard gitlink, `AGENTS.md`, `README.md`, `Sender_v2/MODULE1.md`, `module1.py`, `patient_common.py`, `patient_sender.py` and `tests/test_module1.py` / `tests/test_patient_flow.py`. Receiver `Receiver_v2/main.py`, `patient_common.py`, `patient_gateway.py` and `README.md`. Updated the planning master section 7.3.1, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/PROJECT_STRUCTURE.md`, `docs/development/organization/2026-12-10-dashboard-move.md`, this log, `tools/project/check_workspace.py` and `tools/project/run_checks.ps1`. The [standalone log](../../AMAR-Connect/docs/development.md) records website code, dependencies, font licenses, rules, checks and rollback.
- **Why and implementation** The old record split consultations into tabs and stopped after 50 records. Clinical events and partial checkups must retain their patient, session, immutable event ID and source timing. The current sender accepts optional mobile numbers and bounded transcript/care inputs through its existing offline capture/outbox. The receiver validates sparse patient submissions independently of legacy live frames. Its transaction writes structured text to `transcripts` or `care_events`, preserves first upload times on retry, and keeps text-only visits out of the latest measurements. Browser views also read earlier note/input snapshots. Kept image handling in the presentation layer. Chose `Immortals-dashboard/` to match GitHub and preserved the embedded checkout, ignored configuration, project link and installed tools. Kept historical source manifests as last-deployed snapshots.
- **Verification** On Windows with Node 26.13.1 and local Firestore, `tools/project/run_checks.ps1 -Only workspace,receiver,patient,website` passed all selected checks. Receiver had 22 passes. Patient suite had 28 passes and two platform-specific skips from 30 tests, including patient-bound text-only uploads, mobile preservation, partial sensor capture and stable Firestore replay. Website lint, types, 18 model tests and production build passed. Ten Firestore rules tests passed. Browser QA used fictional patients, full directory search/grid/scroll, 57 captures, printable ECG/pulse, image references, Hindi/Bengali/English, and one-sensor, speech-only and profile-only PDFs. The website log records actual report lengths and the verified live mobile-field rules release.
- **Failed checks and resolution** Global Windows Firestore dependencies failed to import due to incompatible proto packages, including a failed pure-Python backend attempt. Installed the receiver's pinned `firebase-admin==7.1.0` dependency into a private test target and reran with that target first on PYTHONPATH after installation finished. The gateway used local emulator credentials. Website cache/CLI, PDF glyph extraction and browser selector corrections are in its log. A PowerShell wildcard/cache-path lookup was corrected to the actual package cache. Preserved logs, PDF renders, original Unicode/sample extraction checks and local rules readbacks in `.work/cache/dashboard-20261210/` and the dashboard's ignored Playwright directory.
- **Known gaps and recovery** **Implemented but not fully verified** on equipment. The existing deployed Pi versions and manifests have not been advanced by this dashboard release. Commission on the intended sender, gateway and radio, integrate the offline ASR/LLM producer, verify clinical readings and agree on image backend and access design. Roll back the parent to `1e0efff`, the prior dashboard to `f58db5c`, and the mobile schema to the previous rules release listed in the dashboard log. The [move record](organization/2026-12-10-dashboard-move.md) covers local checkout recovery. The separate baseline commit preserves the owner's previously pending Module 1 and mechanical files.

### Publication verification

- **Date, time and author** 2026-12-10 22:00:30 +05:30 (Asia/Calcutta, UTC+05:30), Codex. The independent website's GitHub `main` and the parent index both identify `6f5b23cd0048f5427c546176c43cb4977cdab03c`. GitHub reported successful [Vercel deployment](https://vercel.com/tirthankar-s/immortals-dashboard/BCNT8FK6Y6v9VhZKfbAVPvDPgpYN). An older private Vercel API session returned 403; the commit's deployment status and direct production checks provided the release verification.
- **Production checks and recovery evidence** The public health endpoint returned OK for `immortals-3`. All eight fictional preview profiles appeared on one directory page. Opened the public fictional record, inspected its ECG, treatment and transcript sections, clicked the PDF download and verified the four-page file contained the same exact embedded record as the local production build. The Bengali font served over HTTPS matched the local SHA-256. Saved the synthetic production PDF and check receipts under `artifacts/validation/dashboard-2026-12-10/` and viewport captures under `artifacts/screenshots/website/playwright/` (local evidence). The parent publication references the independently verified website commit and the earlier Module 1 baseline. No live patient documents were used for QA.

## 2026-12-10 — Module 2 touchscreen tab SSH access

- **Date, time and author** 2026-12-10 22:31:51 +05:30 (Asia/Calcutta, UTC+05:30), Codex.
- **Changed paths and reason** The owner requested a way to reconnect to Module 2. Added the LAN SSH command to `docs/development/PROJECT_STRUCTURE.md` and the login details to the Module 2 section of `.work/PI_ACCESS.md`. The master designates that Git-ignored laptop file for passwords. Recorded verification in `docs/development/development.md`.
- **Device verification** Opened a password-authenticated SSH session from the project laptop to `module2.local`. The remote commands `hostname`, `id -un` and `cat /proc/device-tree/model` confirmed `module2`, the documented account and `Raspberry Pi Zero 2 W Rev 1.0`. The session exited with code 0.
- **Workspace verification** Read back the saved private note. `git check-ignore -v -- .work/PI_ACCESS.md` matched the root `.work/` rule, and `git ls-files -- .work/PI_ACCESS.md` returned no entry. `python -B tools/project/check_workspace.py` passed for 7 components, 36 documents and 237 local links. `git diff --check` passed.
- **Scope and recovery** **Done and verified** for SSH access from this laptop on the current LAN. Access from other networks is untested. To roll back, remove the Module 2 SSH paragraph from the project guide (previous revision `4812ae6`) and the Module 2 section from the private note.

## 2026-12-10 — Publish operator attribution, capture GPS, patient editing and image storage

- **Date, time and author** 2026-12-10 23:54:09 +05:30 (Asia/Calcutta, UTC+05:30), Codex, at the project owner's request.
- **Changed paths** The `Immortals-dashboard` gitlink points to standalone main `b0c73301771857aa4835918de255c6f85092ad30`. Sender paths are `Sender_v2/{module1.py,patient_sender.py,patient_common.py,patient_ui.py,MODULE1.md,tests/test_module1.py,tests/test_patient_flow.py}`. Receiver paths are `Receiver_v2/{main.py,patient_gateway.py,patient_common.py,patient_images.py,README.md}`. Updated master section 7.3.1, its access-posture note in `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. The [standalone log](../../AMAR-Connect/docs/development.md) lists the dashboard, rules and bucket changes.
- **Patient workflow** The continuous directory opens a record with four patient-specific views and a return link under the logo. The profile records the creator, mobile number and portrait. Later encounters retain the actual operator on each measurement, clinical event, transcript, image or profile correction when supplied. A saved session operator survives a Module 1 restart, and a manual capture can override it. Older callers can still omit attribution. Vitals carry the captured GPS sample, quality, age and original time. The report retains missing readings and absent or stale GPS fixes. The complete PDF is available from every patient view.
- **Persistence and design** Profile corrections and their change events share a Firestore transaction. Keeping original registration values allows outstanding offline submissions to match the same patient. The existing reader/writer paths preserve independent creator and event identities. A dedicated durable gateway queue uploads original images to Firebase Storage after the clinical manifest reaches Firestore. The worker checks size, file type and digest, uses a creation precondition and resumes after a restart. This keeps an absent file or bucket outage from holding up clinical uploads. The browser can add a portrait, prescription or injury image with separate upload attribution.
- **Checks and evidence** On Windows, `tools/project/run_checks.ps1 -Only workspace,receiver,patient,website` against the local Firestore emulator passed all four targets. There were 22 receiver passes and 30 patient/device passes with two platform-specific skips. Website lint, TypeScript, all 19 tests and the Next.js production build passed. All 12 Firestore/Storage rules emulator cases passed. Coverage includes a partial reading, zero-valued GPS coordinate, independent operators, idempotent clinical delivery, an image awaiting its original at restart and competing profile edits. The local browser fixture verified registration, editing, two uploaded images and a full PDF downloaded from Transcription. See `.work/cache/dashboard-20261210/publication-checks.json` and the ignored dashboard folder `output/playwright/patient-navigation/`.
- **Cloud and publication** Provisioned `immortals-3.firebasestorage.app` in `asia-south1`. The deployed Firestore ruleset is `0c26cd45-66ab-4e17-a624-4d37c7a5ce5d` and the Storage ruleset is `3e75a5d6-982e-469c-87ab-cc4970da0114`. A disposable fictional live record passed profile editing, image upload, byte-for-byte retrieval with the production origin, and removal of the active object and profile. Bucket soft-delete retention is seven days. GitHub confirmed successful Vercel deployments of feature commit `1a938db` and website main `b0c7330`, which adds the verification log. The public health endpoint reported `immortals-3`. The deployed website's Storage list request for an unused synthetic path returned HTTP 200 from the expected bucket. [Production deployment](https://vercel.com/tirthankar-s/immortals-dashboard/HvdPbarkpU8z4KUo8GDnW3fTDrPj).
- **Production report checks** Desktop Playwright opened all four views, verified both measurement operators, the creator, ECG, GPS fix, care categories, transcript attribution, browser Back and all eight fictional directory entries. At 390 pixels, the patient menu, one-sensor record and speech-only export passed. Downloaded and rendered the four-page full and one-page speech-only PDFs. Read back the embedded JSON, both visits, original ECG samples and transcript. The separate two-page local fixture embedded both its portrait and visit image.
- **Diagnostics** The initial site check flagged a React callback dependency. Corrected it and reran the complete checks. The first Storage list request was denied and the first cross-origin original fetch lacked CORS headers. Updated the listing rule and bucket CORS, reran the emulator and live checks and confirmed cleanup. The standalone log records the related mobile and selector corrections.
- **Acceptance and recovery** Status is **Implemented but not fully verified** for the end-to-end device workflow. Production website and Firebase checks used fictional data. Operator names are self-reported. Physical Pi capture, field GPS, camera/SFTP delivery, clinical validation and integrated offline model generation still require commissioning. Source manifests retain their last deployed snapshots. Revert this parent publication to recover `4812ae6`, and use website `6f5b23c` and Firestore rules release `732eb07c-7062-47a3-8eff-b463230e0fba` for the preceding website release. For Storage rollback, retain the originals, restrict new uploads and restore pre-release CORS from the private snapshot. Preserve the SQLite outbox and pending image jobs during device recovery.
- **Release-tree verification** 2026-12-10 23:57:34 +05:30 (Asia/Calcutta), Codex. After the log append, the shared worktree checker picked up concurrent Module 2 documentation linking to unfinished tab and screenshot files. Ran the checker on the exact staged parent files with the published dashboard checked out at its gitlink. All seven component entry points, 36 documents and 241 local links passed. The laptop Python lacks the tar extraction filter used in the first snapshot command. Used native Git index export for the successful check. Evidence is in `.work/cache/dashboard-20261210/staged-workspace-check.json`.

## 2026-12-11 — Deploy the Module 2 touchscreen kiosk and capture every screen

- **Date, time and author** 2026-12-11 00:42:22 +05:30 (Asia/Calcutta, UTC+05:30), Codex, at the project owner's request. The overnight run began on 10 December, the date in the gallery path.
- **Changed paths** Added `Module2_Tab/` with the GTK app, encounter and hardware interfaces, SQLite store, offline language catalogs and keyboards, licensed dashboard fonts and icons, kiosk installer, sync tool, tests and operating guide. Added `docs/planning/IMMORTALS_DEVICE_APP_UI_WORKFLOW_SPEC.md` and 37 individual PNGs with an index under `artifacts/screenshots/module2/2026-12-10/`. Updated `.gitattributes`, `.gitignore`, `AGENTS.md`, the root and docs READMEs, the master, implementation status, project structure guide, this log and both workspace check tools. The source has LF line endings for Linux and only this gallery is included from the local screenshot directory.
- **UI and data decisions** Used native GTK 3 and the installed Wayland compositor for the Zero 2 W. The owner selected the dashboard's Manrope, ink, teal, mint and line icons and requested one full-screen image per screen. Registration, selection, recovery, seven measurement guides, optional consented media, transcript correction, clinical review, fixed local save and delivery history share the patient and encounter context. SQLite transactions preserve original events, timestamps and retries. Separate workers handle hardware, status, commands and original-media transfer. Offline registrations remain provisional until Module 1 assigns an identity. ECG capture requires an isolation approval, and other unavailable measurements retain their actual status.
- **Languages** Shipped English plus all 22 scheduled Indian languages, native-script input and RTL layouts. The static interface catalogs use machine-assisted IndicTrans2 translations and hand-written Bengali/Hindi overrides. They load offline. The operator's interface selection is independent of spoken-language selection and patient-entered text.
- **Deployment** Authenticated SSH identified `module2.local` as a Raspberry Pi Zero 2 W Rev 1.0. Installed PyGObject Cairo and Noto font support. Enabled the 1024 × 600 HDMI-A-1 KMS mode, USB host and I²C, then configured LightDM to autologin to a dedicated labwc kiosk. Reapplying the installer was idempotent. Following a real reboot, boot ID `6bfddd2e-fd7d-4e97-b670-f89297ad9243` had active LightDM, the full-screen Python app and 1024 × 600 at 59.951 Hz. The USB root hub used dwc2 and the HID multitouch driver was installed. The laptop sync tool read back all 67 source and asset files from the active release `30094c04824b3defdc48` at `/home/pi/Desktop/Immortals_Tab` and matched their SHA-256 digests.
- **Checks and screenshots** `python -B tools/project/check_workspace.py` passed for eight components, 39 documents and 297 local links. The scoped Windows regression command was `.\tools\project\run_checks.ps1 -Only workspace,tab`. All seven tab tests passed on both Windows and the Zero, including actual abrupt process exit and recovery, patient isolation, retakes, stable IDs, acknowledgements and measurement gates. On the Pi, `python3 -B tests/kiosk_flow.py --captures /tmp/immortals-tab-qa-individual` exercised registration through local save and history, absent peripherals, consent, on-screen keyboards, all 23 language selections and home-screen glyphs. Read back every PNG against its Pi SHA-256 and checked 37 distinct 1024 × 600 pixel buffers. The QA database was temporary. A read-only check found zero patients, encounters, events and jobs in the production store. The booted kiosk returned to Home after testing. Ruff's F checks passed using the local project cache.
- **Touch evidence and diagnostics** A hotplugged virtual USB touchscreen produced libinput down, motion and up events on seat0. Native taps opened Device & Settings from the header and the Home tile, and the Back button returned to Home. A swipe changed the actual GTK scroll position. Compared the settled kiosk titles with the corresponding gallery images. Early checks exposed a missing Cairo binding, unsupported font weight, a missing Gdk import and a 1024 × 768 compositor preference without EDID. Installed the binding, corrected GTK styling/imports and explicitly selected the 1024 × 600 output at session start. Fixed the language picker so English keeps its endonym. The first layout probe read allocations before realization. The first virtual touch run did not navigate in the captured frame. Corrected labwc's top-level output mapping, used physical resolution in the virtual test axes and waited through the compositor redraw before capturing. Reloading from SSH required the compositor process signal. The hardware check used the full path to modinfo outside the login shell's PATH.
- **Acceptance and recovery** The Module 2 kiosk boot, offline UI flow, software touch path, source parity and individual screenshot delivery are **Done and verified** for the stated targets. The integrated device remains **Implemented but not fully verified**. Physical panel and finger accuracy, Pi 5 pairing and historical offline encounter reconciliation, sensor and media hardware, end-to-end delivery, model results, native clinical wording and field usability remain open. Preserve local records when rolling back. The preceding parent Git revision is `d6c9b2c`. An app rollback selects the prior release under `~/.local/share/immortals-tab-releases/` and restarts LightDM. For the pre-kiosk boot and session configuration, run `sudo sh /var/backups/immortals-tab/20261210T232529+0530/restore.sh` and reboot. The owner requested publication on the parent repository's GitHub main branch.
- **Publication checks** The scoped Windows regression, workspace checker and staged Git whitespace check passed. The index contained the same bytes as the Pi for all 67 app files and all 37 published PNGs. The three kiosk launch scripts have executable Git modes. The private access note and its credential values were absent from the staged change. The dashboard gitlink still identifies its published revision `b0c7330`.

## 2026-12-11 — Plan the public website and staff dashboard

- **Date, time and author** 2026-12-11 01:46:49 +05:30 (Asia/Calcutta, UTC+05:30). Codex, at the project owner's request.
- **Changed paths** `docs/planning/IMMORTALS_WEBSITE_ARCHITECTURE.md`, `docs/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **Change and reason** Documented the requested public home and website navigation, invite-only staff sign-in, super-admin user and device management, doctor record review, and device-operator intake and sync. Added the rollout sequence and access acceptance checks to address the temporary public patient access recorded in the master.
- **Decision** Reuse the current patient views behind a server authorization policy. The proposed doctor scope includes any authorized patient in an assigned clinic or camp. Operator permissions are scoped to intake and assigned devices. Keep website identity independent of the offline capture and receiver sync path.
- **Validation** On Windows, `python -B tools/project/check_workspace.py` passed for eight components, 40 documents and 310 local links. `git diff --check` passed. Git's no-index comparison returned the difference status and a CRLF notice for the new file. A direct Python UTF-8 and whitespace check of that file passed.
- **Known gaps** **Not started / planned** for implementation. The agreed doctor coverage, intake and export permissions, MFA provider, retention policy and production migration remain open. Live web, Firebase and gateway acceptance are future rollout checks.
- **Recovery** The preceding parent revision is `8ba62e3`. Revert the planning and index entries in Git and append a correction here if the design is withdrawn.

## 2026-12-11 — Implement the website architecture and doctor profiles

- **Date, time and author** 2026-12-11 03:09:46 +05:30 (Asia/Calcutta, UTC+05:30). Codex, at the owner's request.
- **Paths** The standalone `Immortals-dashboard` website and gitlink, `docs/README.md`, `docs/planning/IMMORTALS_WEBSITE_ARCHITECTURE.md`, master project document Section 7.3.2, `docs/planning/IMPLEMENTATION_STATUS.md`, and this log. The website's [development entry](../../AMAR-Connect/docs/development.md) records its paths and checks. The previously prepared architecture document and index changes are included in the same parent publication.
- **Change and decision** Implemented a public website and fictional demo, invite-only membership, verified doctor profiles, active-role checks, site and encounter grants, audited report release, administration and operator intake. Doctor professional changes return to review. Incoming device data retains its existing identifiers, timestamps and independent operators. Unknown encounter sites await a verified mapping. The standalone application uses distinct website service identities. The sender and receiver deployment sources were outside this change.
- **Evidence** On Windows the Node 26 website passed lint, TypeScript, 23 unit cases and its production build. Six combined Auth, Firestore and Storage emulator cases passed with Java 21, including two-site access and retryable original uploads. Desktop/mobile Playwright covered invitation, email and SMS MFA, doctor approval, a fictional patient grant and revocation, private bookmarks and an authorized transcript-only PDF. Verified the rendered report and embedded JSON. The parent workspace checker passed for eight components, 41 documents and 318 local links before this log entry. Browser and emulator evidence is in the website's ignored `output/playwright/staff-pilot/`.
- **Diagnostics and status** The standalone log records a stale dev cache, generated route type resolution, loopback origin handling and the successful reruns. The production Vercel CLI sign-in expired. An aggregate read-only cutover check found existing clinical records and both live rulesets matched the preceding public release. Production IAM, public rules, memberships and records were preserved. Status is **Implemented but not fully verified** pending a fictional hosted pilot, identified first admin, authorized scope and retention decisions, token migration where applicable, coordinated rules release and physical receiver replay. Publishing GitHub source and activating live staff access are separate steps.
- **Recovery** The prior parent commit is `8ba62e3` and website revision is `b0c7330`. Restore those references for a source rollback before cutover. After private commissioning use a compatible private release or a closed maintenance service, preserve the access history and gateway outbox, and keep browser access closed.
- **Final documentation check** Removed a trailing blank line flagged by Git. The project checker passed for eight components, 41 documents and 319 local links.
- **Website publication** 2026-12-11 03:12:35 +05:30 (Asia/Calcutta). GitHub confirmed website main and the pilot preview branch at `9fdae31488f408146078106277c84da717408fe4`. This parent release pins that exact gitlink and includes the architecture and status updates.

### GitHub and pilot deployment verification

- **Date, time, author and path** 2026-12-11 03:17:19 +05:30 (Asia/Calcutta, UTC+05:30), Codex. Updated this central development log with post-publication checks and the local trial handoff.
- **Publication** GitHub confirmed parent `7a90f3a` on main, containing website `9fdae31`; both working trees matched their tracking branches. Vercel completed the [pilot preview](https://vercel.com/tirthankar-s/immortals-dashboard/B3Mb68LM9x4PCGcU39WSECpsi3Kg). The preview branch alias redirected to Vercel's sign-in protection. Vercel reported the [production deployment](https://vercel.com/tirthankar-s/immortals-dashboard/FKrmeThdTnopyDXMN1993MW5Z3oK) was canceled by the configured ignored build step. The existing production health endpoint was available; its Firestore and Storage releases matched the preceding website source.
- **Local checks and decision** Reran the complete browser flow against the published website code with fresh fictional Firebase data. Verified the one-page speech-only export and its embedded transcript after the final run, and confirmed that two disposable local invitations have the intended doctor and reviewer roles. The laptop's loopback website and emulators are available for the owner's trial. Its local invitation guide is excluded from Git. Independently exercised the directory across two pages covering 26 unique authorized patients, an overlapping grant and a revoked patient. Removed those pagination fixtures after the check.
- **Limits and recovery** Hosted clinical access awaits the staging and production setup recorded above. This entry changes documentation only. The preceding parent revision is `7a90f3a` and the published website feature revision remains `9fdae31`.

## Hosted patient dashboard, staging separation and receiver originals

- **Date, time and author** 2026-12-11 09:13:15 +05:30 (Asia/Calcutta, UTC+05:30), Codex.
- **Paths and reason** `Immortals-dashboard` standalone checkout, `Receiver_v2/{patient_gateway.py,patient_images.py,README.md}`, `docs/planning/IMMORTALS_WEBSITE_ARCHITECTURE.md` and this log. The owner designated an existing verified production administrator and selected one Blaze project. Production keeps the original database and image namespace. Fictional staging has a named database, separate bucket and sign-in tenant. The receiver can explicitly select a staging database for a commissioning run. Production's existing configuration still selects the default. New receiver originals omit reusable Firebase download tokens so the website can enforce patient grants.
- **Evidence and choices** The website development log records matching live email and UID verification, idempotent activation, staging resource creation, limited service identities, tenant-specific permissions, private host settings and Firebase rule readback. Both records identities passed own-resource and opposite-resource checks. Website lint, TypeScript, 24 unit tests, optimized build and seven emulator cases passed. The local receiver baseline and 32 cross-role tests ran successfully (three emulator-only cross-role cases skipped). `python -B tools/project/check_workspace.py` passed eight components, 41 documents and 319 links. The previous tenant display name, incomplete tenant privilege and initial test environment typing were corrected and checked again.
- **Limit and recovery** Receiver SSH was unavailable at its documented local hostname and previous LAN address. Preserve source manifests until an actual Pi synchronization. The preceding parent revision is `7349994` and dashboard revision is `9fdae31`. Keep restricted cloud rules after cutover and preserve the existing patient data, gateway outbox and verified grant history during recovery. Hosted app and gateway replay evidence are recorded separately.

### Clinical dashboard cutover and staff phone verification

- **Date, time and author** 2026-12-11 10:15:07 +05:30 (Asia/Calcutta, UTC+05:30), Codex. Changed the standalone dashboard, `docs/planning/{IMMORTALS_MASTER_PROJECT_DOCUMENT_v2,IMMORTALS_WEBSITE_ARCHITECTURE,IMPLEMENTATION_STATUS}.md`, and this log, in addition to the receiver paths recorded above. The dated master and status updates supersede the public prototype posture.
- **Hosted commissioning** Bound the verified owner account as production super admin and read it back. An enrolled phone is now present. Production retained all 11 existing patient records in the default database. Existing originals remained in the original bucket. Staging has a named Firestore database, a separate bucket and tenant in the same Blaze project. Read back the restrictive production rules and confirmed anonymous Firestore and Storage checks both returned 403. No pre-existing patient image objects or legacy public tokens were found. No clinical data was copied into staging and no real patient grants were inferred.
- **Recovery during commissioning** The first protected preview failed to load an ES module dependency of Firebase Admin on Vercel. Enabling the supported Node loader restored dynamic pages. A later failed staging sign-in exposed a required project-level session-issuance permission for tenant cookies. Verified tenant-scoped identity lookup and separate records resources and made the successful sign-in audit transactional with the issued session record. The staging SMS test region was restored and synthetic identities removed after commissioning.
- **Validation and release** Production website `55c23d3` and the protected staging deployment reached READY. Hosted fictional checks covered approved clinical access, intake corrections and operator attribution, private images, transcripts without sensors, PDF release and grant revocation. The actual Python receiver implementation on the laptop replayed a fictional submission and image twice against staging. It retained one reading and an identical private PNG. The last physical receiver address and local hostname were unreachable. Source manifests remain tied to their recorded deployments.
- **Latest user changes** Added role-specific single-viewport sign-in, international phone selection, retryable MFA, and improved clinical report pagination. A browser test observed a valid emulator staff session after a failed SMS request, resend, verified enrollment and returning challenge. Verified error states and three login roles on portrait and landscape. Local website build, 24 unit tests and nine emulator cases passed. Website development history records the fixes and verification. The project structure check passed eight components, 41 documents and 322 links. Parent recovery point is `7349994`. Keep access closed on rollback and retain the gateway outbox and original patient documents. Physical source synchronization, carrier delivery and clinical field acceptance require their respective targets.

### Google sign-in branding and published MFA confirmation

- **Date, time and author** 2026-12-11 10:33:28 +05:30 (Asia/Calcutta, UTC+05:30), Codex. Changed the standalone website gitlink, its shared public and clinical styles, sign-in and phone-verification components, Google image and staff guide, and this central log.
- **Reason and verification** The owner requested recognizable Google branding and consistent presentation across forms and pages. Browser checks verified all four Google credentials entry points, public navigation, two linked fictional visits, responsive layouts and the cancel/retry flow. The clinical workspace uses the shared controls and clear active patient tabs. Both Vercel aliases reached READY on `074d201` and a production audit check confirmed the owner established a session after the MFA correction. An unattended staging browser was offered an interactive Google challenge. Verified server-side staging MFA independently and exercised the complete code sequence in the Firebase emulators. The website build, 24 unit tests and nine emulator cases passed.
- **Recovery** The preceding website release is `074d201`. The prior parent is `7349994`. Retain the restricted cloud rules and the original data on rollback. Physical receiver synchronization and field acceptance remain open.

### Final hosted release and project pin

- **Date, time and author** 2026-12-11 10:41:05 +05:30 (Asia/Calcutta, UTC+05:30), Codex. Updated `Immortals-dashboard` to `6832746440af490961b350c39ed42b303b27678b` and recorded final cloud, gateway and website checks here. The standalone GitHub main and pilot branch point to this revision. Both stable aliases reported READY for it. [Production deployment](https://vercel.com/tirthankar-s/immortals-dashboard/AiEHUxxdkusev1tcWHaRvbKsr8vP) · [Protected staging deployment](https://vercel.com/tirthankar-s/immortals-dashboard/5bVuAXKWfw8aoVPxGjKuS24EnYEr)
- **Production and staging checks** Production preserved all 11 patients in place. The same Blaze project contains the isolated staging database, image bucket and Auth tenant. Both environments' released Firestore and Storage source matched the checked-in rules. All four anonymous probes returned 403. Each website service account retained one signing key. Removed the temporary preview shares, confirmed signed-out preview protection and restored the staging India SMS policy with zero test numbers. The expired original QA share had to be revoked before Vercel accepted a new one.
- **Application evidence** The live official Google button rendered for doctors, operators, administrators and invitees. The three login types fit seven tested desktop/phone sizes. Production browser checks covered signed-out home and four public pages, authorized-route redirects, continuous fictional records, patient-only navigation, ECG and GPS, separate capture operators, care and mobile transcripts. Poppler rendered the reports. pypdf verified the full four-page PDF, a speech-only one-page PDF, a staging report with an embedded original and the machine-readable attachments. In isolated staging, an operator signed in through the phone-sized UI. The real tenant verified a fictional admin second factor, doctor approval, audited report access and immediate grant revocation. Google presented its interactive CAPTCHA to the unattended browser. Production had already recorded the owner's successful return with an enrolled factor after the fix.
- **Device test correction and recovery** Of the three skipped cases in the earlier Windows cross-role run, one required the Firestore emulator, one OpenSSL and one a Linux OpenSSH SFTP subsystem. The first emulator rerun found a system Python protobuf mismatch. Reran the 32 cases with the release's gateway Python dependencies, Git's OpenSSL and the demo Firestore emulator. 31 passed, including partial uploads, retries and TLS. The Linux SFTP fixture was skipped on Windows. The staging cloud replay used the receiver implementation on the laptop. The physical gateway remains pending for synchronization and field acceptance. Parent recovery point is `7349994`; a compatible private website rollback is `074d201`. Preserve the database, original-media bucket, gateway queue and private Firebase rules.

## Module 2 mounted display, patient corrections, encounter deletion and camera commissioning

- **Date, time and author** 2026-12-11 16:36:27 +0530 (Asia/Calcutta, UTC+05:30), Codex.
- **Changed paths** `Module2_Tab/{README.md,app.py,encounters.py,media.py,store.py,widgets.py,kiosk/start-app.sh,locales/*.json,tests/kiosk_flow.py,tests/test_tab.py}`, `Sender_v2/{MODULE1.md,module1.py,tests/test_module1.py,source-sha256.json}`, `.gitignore`, `docs/planning/IMPLEMENTATION_STATUS.md`, this log and the [42-screen gallery](../../artifacts/screenshots/module2/2026-12-11/README.md). The SSH command is in the component guide. Access credentials remain in the private laptop note and paired-device configuration.
- **Touchscreen and layout** The owner confirmed an upright image at 180°. USB touch initially failed to enumerate. After reconnection the Waveshare WS170120 enumerated as `0eef:0005`. An additional calibration matrix reversed the axes twice. With labwc mapping touch to HDMI-A-1 and one 180° output transform, three real taps landed 11.8, 19.7 and 25.7 pixels from their targets, inside each 42-pixel radius. The connected dark camera page previously clipped controls. The kiosk now follows monitor geometry, keeps one line of status, and uses GTK kinetic and overlay scrolling with a rounded 4-pixel thumb. The first visual pass exposed themed stepper buttons and a header style affecting a scroll edge. Removed the steppers and scoped that style to the header. On the physical compositor the app occupied 1024 × 600 at scale 1. Its status strip measured 24 pixels, all five camera actions occupied y=546 through 593, and a GTK wheel event advanced the page 53.65 pixels within a 10-pixel scrollbar allocation.
- **Records** The tab validates edits to name, age, sex and optional phone, including clearing a number. Ordered persistent commands survive registration reconciliation, lost replies and stale directory pages. The Pi 5 keeps corrected display and search details separately because the receiver validates immutable registration details in submissions. Confirmed deletion covers local drafts and sessions already opened on the Pi 5. A durable discard prevents delayed opens and captures from restoring a visit. Held jobs, originals, interrupted audio and receipts are scoped to the encounter. A visit containing previously released data is retained in history. The operator's active encounter kept its identity, patient and start time across deployment and the Pi 5 restart.
- **Pairing and integration** Provisioned the Zero's pinned Module 1 TLS configuration and its persistent field Wi-Fi profile. Reapplying the laptop-hotspot profile briefly interrupted SSH. Verified reconnection and its route to the Pi 5. With a timed return to the laptop profile, the Zero joined `Immortals-Module1` on 2412 MHz, acquired `10.73.1.25/24` and made authenticated live and directory calls directly to `10.73.1.1`. Restored ordinary laptop SSH. On shared development Wi-Fi, real Pi-to-Pi TLS 1.3 fixture traffic exercised registration, session identity, duplicate retries, original times, note and image history, a 27,812-byte SHA-256 matched upload/download, close, profile correction, deletion and delayed replay rejection. The fixture released zero records to the gateway.
- **Camera findings** On the Zero, the app's permission gate opened Preview, then returned a bounded failure with capture disabled and zero events. The native still, MJPEG stream and raw V4L2 stream also timed out. With sensor power active the ID registers at I²C address 0x36 returned 0x5647. The IMX219 register at 0x10 did not respond. After the owner moved the camera to Pi 5 CAM/DISP 0, the first probe found no device. A restart with camera auto-detection enabled enumerated the same OV5647 with maximum mode 2592 × 1944. Both Pis produced zero decoded frames and zero JPEG bytes at 320 × 240. On the Pi 5, `rpicam-still -n -t 3000 -o ~/test.jpg` also reached the external 18-second deadline without creating a file. Both camera receivers had zero capture interrupts during their streams and both reported `throttled=0x0`. The advertised IMX219 and measured sensor identity differ. A successful optical capture awaits a working CSI path. The camera app distinguishes a detected sensor from an available frame.
- **Verification and deployment** Windows `tools/project/run_checks.ps1 -Only workspace,tab,patient` passed. All ten tab tests passed on Windows and the Zero. Windows sender discovery ran 35 cases with three environment skips. Pi 5 `.venv/bin/python -B -m unittest discover -s tests -p test_module1.py` ran 15 cases with one receiver-source skip. Ruff F checks passed. The Zero's real GTK walkthrough checked every captured footer, keyboard focus inside its scroller, modal cancel/confirm, edit and delete, 23 language layouts and theme persistence. Retrieved 42 separate fictional 1024 × 600 PNGs from a private compositor, matched all Pi file hashes and verified unique pixel buffers. The live deployed tab is release `5de2fb488697d069cb07` with 67 matching files. The Pi 5 received the stale sender sources, atomic idle-session check and new directory/discard operations. Its 23-file manifest SHA-256 is `21c6a9fa72661d52cc8572c08353618b46f3d43d2e15ef330a14345b8dd40cdd`. Read back both source trees and checked active sender, AP and kiosk services.
- **Status and recovery** The mounted display, measured touch targets, UI workflows and specified two-Pi communication tests are **Done and verified** on these bench targets. Camera capture and integrated clinical hardware remain **Implemented but not fully verified**. Receiver delivery, native wording review and field acceptance remain open. Parent source baseline is `6610b34`. The prior tab release is `ce242367b250840ebb79`. Its SQLite backup is under `~/.local/share/immortals-tab/backups/encounter-ui-20261211T162942+0530` and its field-network backup is `/var/backups/immortals-tab/20261211T154853+0530-network`. Pi 5 source and SQLite backups are under `~/.local/share/immortals-module1/backups/{tab-link-20261211T152157+0530,encounter-ui-20261211T162530+0530}`. SQLite online backups passed `quick_check`. For rollback, restore compatible code first and retain current patient records, originals, receipts and queued work.

### Pi 5 camera startup and direct sensor diagnostics

- **Date, time and author** 2026-12-11 16:45:33 +0530 (Asia/Calcutta, UTC+05:30), Codex. Appended bench evidence to this log. Tested the connected camera on the Pi 5 CAM/DISP 0 port to distinguish a capture application failure from loss of CSI data.
- **Userspace checks** The deployed Pi 5 enumerated the OV5647 through both libcamera and the kernel. Full-resolution 2592 × 1944 Bayer capture with `rpicam-raw`, an immediate 640 × 480 still with fixed shutter and gains, and a separate headless Picamera2 320 × 240 RGB capture using a 1296 × 972 sensor mode each timed out with zero bytes. These followed the independent low-resolution MJPEG and normal JPEG tests.
- **Direct raw and test pattern** Routed the sensor directly to the RP1 CSI-2 raw video node to bypass the image processor and encoder. The first diagnostic parser expected a numeric control without its menu name. Corrected that parser. Leaving the other ISP video nodes enabled made the kernel wait for those streams. Saved the four previous mutable links, disabled them for the isolated raw test and confirmed active runtime power. The kernel accepted queued buffers and `VIDIOC_STREAMON` at 640 × 480 packed 10-bit Bayer. Read back chip ID 0x5647, streaming enabled, frame suppression off and virtual channel zero. The normal optical stream, the sensor's own color bars (register 0x503d read back as 0x80) and color bars with the driver-supported alternate MIPI clock setting all produced zero bytes and zero receiver interrupts.
- **Recovery and limit** Restored the MIPI clock control, disabled the test pattern, restored the original media formats and four links, and verified the pad formats. The default camera overlay still auto-detects the sensor. These results establish working control communication and failure to receive frame data on the tested setup. Isolating the ribbon, board or connector requires a physical swap. Hardware capture remains open.

### Pi 5 CAM/DISP 1 retest with the same ribbon

- **Date, time and author** 2026-12-11 16:51:12 +0530 (Asia/Calcutta, UTC+05:30), Codex. Updated this log and `docs/planning/IMPLEMENTATION_STATUS.md` after the owner moved the ribbon to the second camera port.
- **Physical port and result** The previous boot still described port 0. Restarted and matched the live device-tree symbols to the new sensor. CAM/DISP 0 uses RP1 I²C at 0x88000. CAM/DISP 1 uses I²C at 0x80000 and CSI at 0x128000. On that second path the sensor bound at 11-0036 and returned chip ID 0x5647. A 320 × 240 MJPEG stream and still again yielded zero bytes, zero decoded frames and zero RP1 camera interrupts. Power telemetry reported zero throttling flags.
- **Independent check and recovery** On CAM/DISP 1 the kernel accepted streaming directly into packed 640 × 480 Bayer buffers. The normal image, internal color bars and alternate clock trial produced zero bytes. Restored the original media links, formats, test pattern and clock state. Confirmed the active encounter identity and original start time after restart. The next isolating test requires a different known-good camera ribbon or camera board. The preceding software release and backup references apply.

### Repeat camera fault isolation on Module 1 CAM/DISP 1

- **Date, time, author and path** 2026-12-11 17:08:08 +0530 (Asia/Calcutta, UTC+05:30), Codex. Updated this development log with a fresh Pi 5 hardware retest requested to assess possible camera damage.
- **Application tests** Confirmed port 1 at RP1 I²C 0x80000. An initial file-handle check flagged PipeWire and WirePlumber. Their video nodes were suspended and libcamera successfully acquired the device. Headless MJPEG, automatic JPEG, immediate fixed-exposure JPEG, Picamera2 RGB and one raw capture with each advertised mode (640 × 480, 1296 × 972, 1920 × 1080 and 2592 × 1944) all reached a camera-frontend timeout. Every run returned zero image bytes and zero new CSI interrupts.
- **Direct tests and limits** Routed 640 × 480 packed Bayer directly to the RP1 raw node. The powered sensor returned ID 0x5647, the programmed dimensions and the requested pattern register. V4L2 accepted five stream starts covering optical input, color bars, color squares, pseudorandom data and color bars with an alternate MIPI clock setting. All five returned zero bytes and the receiver interrupt counter stayed at zero. Status remains **Implemented but not fully verified** for camera capture. A known-good CSI ribbon or camera substitution is needed to distinguish a failed ribbon or connection from a failed camera board.
- **Evidence and recovery** Readouts are in the private laptop cache under `.work/cache/module-link-20261211/cam1-modes-170155.txt` and `cam1-raw-pattern-170430.txt`. Verified restoration of the media links and formats, original clock setting and disabled test pattern. The sensor returned to runtime suspend. At 17:07 IST the Module 1 sender and AP services were active and power telemetry was `throttled=0x0`. Source and deployment recovery references are in the preceding commissioning entry.

## AMAR project identity, AMAR Connect and Module 2 branding

- **Date, time and author** 2026-12-11 23:46:22 +05:30 (Asia/Calcutta, UTC+05:30), Codex, at the project owner's request.
- **Scope and decision** Renamed the current project to AMAR — Automated Medical Assessment & Recording. Adopted the owner's supplied wordmark, ECG logo and favicon. The project and kiosk use AMAR. The independent website uses AMAR Connect and the audience names AMAR Clinical, AMAR Public Health, AMAR Centre and AMAR Command. The owner requested GitHub main publication and deferred Pi installation until hardware is available.
- **Project paths** Root `README.md`, `AGENTS.md`, `.gitattributes`, `AMAR+ Medical Technology Logo.png`, `AMAR Medical Logo with ECG Accent.png`, `amar-favicon.png`, the `Immortals-dashboard` gitlink, `docs/README.md`, the master document, UI workflow, website architecture and implementation status in `docs/planning/`, architecture, purchasing and patent indexes, the inventory and Rana register Markdown/workbooks, the three wiring PDFs, `tools/project/{README.md,build_wiring_pdf.py}` and this log. Current build and component documentation carries the new identity. Original evidence, dated source material, earlier release snapshots, deployment manifests, stable patient IDs, radio pairing names, source paths, repositories and cloud resource IDs retain their recorded identities.
- **Device paths** `Module2_Tab/{README.md,app.py,widgets.py,encounters.py,install_kiosk.py,sync.py,kiosk/immortals-tab.desktop,locales/*.json,icons/amar-*.png}` now use the supplied compact mark in the header, full ECG artwork at startup, coordinated light/dark controls and theme-aware diagram and waveform strokes. Module 2's sync inventory includes the binary PNGs. Updated current sender/receiver console, LAN dashboard, service and launcher labels, palette and component notes in `Sender/`, `Receiver/`, `Sender_v2/`, `Receiver_v2/`, the speech tester, launcher and guide in `Speech_Test_Phase3/`, and the station guide and serial banner in `Module3_Scale/`. Existing services, storage and pairing settings continue to use their installed paths.
- **Website** The linked dashboard revision is `2b9e554`. See the [website development entry](../../AMAR-Connect/docs/development.md) for its changed paths and tests. Three branded staff sign-ins use the existing memberships. The government entry provides the field workflow and department enquiries. Department sign-in and reporting are planned. The home page shows the locally rendered AMAR kiosk.
- **Local verification** On Windows, `python -B tools/project/check_workspace.py` passed for eight components and 41 documents. `tools/project/run_checks.ps1` passed all runnable suites. Receiver ran 22 cases, patient v2 ran 35 with three environment skips, Module 2 ran 10 and speech ran 21. The sender baseline requires Linux fcntl. The three Windows cross-role skips require a Linux SFTP subsystem, OpenSSL and a running Firestore fixture. The website check passed lint, types, 25 unit tests and the optimized build. The separate Firebase rules suite passed nine emulator cases. Ruff F checks passed for the affected kiosk and wiring-generator Python. The Module 3 B/32 sketch compiled locally for the ESP32 target with 1,138,545 bytes of program storage.
- **Visuals and persistence** A local native GTK 3 offscreen window with an isolated empty store rendered startup, light and dark home, settings, larger Bengali home and right-to-left Urdu home at 1024 × 600. Both supplied image derivatives matched their website counterparts byte for byte and were included among the 69 kiosk source files. All 23 locale catalogues parsed. Chrome verified the four portal entries on desktop/mobile, configured role selection and bookmarks at four viewport sizes, icons, manifest, compact navigation and an exported fictional four-page report with its JSON attachment. Local check output and GTK evidence are in `.work/cache/amar-local/`. Website captures are in the dashboard's ignored `output/playwright/amar-brand/`.
- **Documents** Rebuilt the combined, Module 1 and Module 2 PDFs with the documented ReportLab and Markdown versions. All 42 rendered pages retained the corresponding previous wiring text and page order after substituting the AMAR header. Poppler reported two font-map warnings. The embedded fonts rendered in the inspected pages. The workbook edits changed the inventory title and both register titles. Reopened the saved workbooks and checked their ZIP entries, formulas, styles, quantities and print settings against the originals.
- **Diagnostics** The first desktop GTK probe patched a lazily imported window class too early. Using a private offscreen window factory and the workstation SVG loader produced the native renders. The first firmware compile used the CLI's missing default platform. Selecting the installed ESP32 data and library directories resolved it. A general spreadsheet export reserialized unrelated parts, so only the authored title strings were transferred from the export to the original packages. The formula checker expected a different calculation mode for the supplier register. Reran it with the register's original automatic calculation and iteration settings. Website type, title, mobile header and PDF metadata checks and their resolutions are recorded in the website log.
- **Status and recovery** Implemented but not fully verified on the intended hardware. Pi synchronization, boot and physical panel inspection of this branding are pending. Prior Pi screenshots and source manifests refer to their dated releases. The preceding parent source revision is `11e7743` and the preceding dashboard revision is `6832746`. Reverting the two corresponding branding commits recovers the prior source, assets and gitlink. Existing on-device records and releases remain the starting point for later deployment.
- **Staged verification at 23:49:26 IST** The workspace checker covered 326 local links after the log update. The first staged PNG count included the favicon twice because Windows matched it in a case-insensitive glob. A byte comparison using the five explicit source paths passed for every staged image.

## AMAR Connect production address

- **Date, time and author** 2026-12-11 23:58:54 +05:30 (Asia/Calcutta, UTC+05:30), Codex, following the owner's URL correction.
- **Changes and reason** Updated the project `README.md`, the identity note and current hosting configuration in `docs/planning/IMMORTALS_MASTER_PROJECT_DOCUMENT_v2.md`, the production link in `docs/planning/IMMORTALS_WEBSITE_ARCHITECTURE.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, the `Immortals-dashboard` gitlink and this log. The current links lead to the owner-supplied public address. Dated validation reports and the original appendices retain their historical deployment URLs. The dashboard commit `a18f955` updates the metadata origin, tracked Cloud Storage CORS origin, website and staff guides and its log. [AMAR Connect](https://amar-connect.vercel.app/) · [Website development entry](../../AMAR-Connect/docs/development.md)
- **Validation** The former public URL returned HTTP 404. At the new address, the home page, Public Health, three staff sign-in entries, health response and app manifest returned HTTP 200. The live favicon, sharing card and kiosk screenshot matched their source hashes. The local website check passed lint, types, 25 tests and the optimized build. The built Public Health HTML resolved canonical and social URLs to the new host. `python -B tools/project/check_workspace.py` passed on the URL edits. The dashboard push to GitHub main was confirmed by `git ls-remote`.
- **Live settings and recovery** Firebase's read-only client configuration omitted the new OAuth host. The production bucket preflight accepted the former browser origin and omitted the new origin. Google sign-in and direct browser Storage access need the production settings recorded in the staff guide. No patient account or Pi was used. Rollback references are project `b6b2074` and dashboard `2b9e554`.

## AMAR Connect production domain and bucket cutover

- **Date, time and author** 2026-12-12 00:11:06 +05:30 (Asia/Calcutta, UTC+05:30), Codex, following the owner's approval to apply both production domain settings.
- **Scope and decision** Confirmed that Firebase Authentication already included the new production host in its seven authorized domains. Updated the exact browser origin of the existing CORS rule on the production Storage bucket using a metageneration precondition. This lets browsers use the new URL with the same allowed methods, headers and cache lifetime. Updated `docs/planning/IMPLEMENTATION_STATUS.md`, this log and the `Immortals-dashboard` gitlink to the published website log revision `212b403`. [Production verification and recovery](../../AMAR-Connect/docs/development.md)
- **Validation** Compared the Firebase and bucket fields before and after the change. The Auth domain list was identical, and only the origin changed in the CORS rule. Bucket metageneration advanced from 4 to 5. The public Firebase configuration included the new host. Cloud Storage returned it in GET and PUT preflight responses and omitted the allow-origin header for the former origin. A fresh Chrome session on the AMAR Clinical sign-in page reached Google Accounts. The deployed home and Public Health pages served canonical and sharing metadata on the new domain. The home linked all four portals. `python -B tools/project/check_workspace.py` passed across eight components and 41 documents. The gitlink points to the standalone log entry for these production checks.
- **Diagnostics, scope of verification and recovery** The default workstation Firebase identity lacked permission. The configured project deployment identity performed the guarded production update. A fresh request after Vercel rollout verified the metadata following an initially stale response. The Google sign-in check stopped at the provider. No patient account or hardware session was used. Private before/after snapshots of the relevant fields are in `.work/backups/amar-connect-origin-20261212/`. To roll back the live change, restore the previous CORS origin from the snapshot with the current bucket metageneration. The preceding project revision is `0776a13` and the preceding website revision is `a18f955`.

## AMAR source synchronization to both Raspberry Pis

- **Date, time and author** 2026-12-12 14:53:12 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the project owner's request after both Pis became available.
- **Changed paths** Deployed `Sender_v2/` (23 source files) and `Module2_Tab/` (69 source files, release `b97f0c439746e7b31032`) to the Pi 5 and Pi Zero 2 W. Reinstalled `/etc/systemd/system/immortals-module1.service` and `/etc/systemd/system/immortals-module1-ap.service` on the Pi 5; reinstalled `/usr/share/wayland-sessions/immortals-tab.desktop` and the managed boot comment on the tab. Updated `Sender_v2/source-sha256.json`, `Module2_Tab/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `.gitignore` (gallery allowlist), this log, and added `artifacts/screenshots/module2/2026-12-12/{README.md,amar-tab-home.png}`. The two modified load-cell STL files in the working tree are owner work and were not touched.
- **What changed** Brought both Pis from their pre-branding source up to the current AMAR release. Module 1 changed six files since its last synchronization: `README.md`, both unit files (description only), `main.py`, `patient_ui.py` and `touch_theme.py`. Module 2 changed 30 files and added `icons/amar-icon.png` and `icons/amar-logo.png`; its previous active release was `5de2fb488697d069cb07`.
- **Why needed** The 11 December AMAR branding entry deferred Pi installation until the hardware was available, and `IMPLEMENTATION_STATUS.md` recorded synchronization and the physical display check as outstanding. The Pis were still running the earlier Immortals-labelled software.
- **Why this decision** Used each component's documented synchronization tool so the release identity, SHA-256 verification and atomic symlink switch behave as designed. Module 1 kept its installed paths, service names, secrets, database and virtual environment; only source bytes and unit descriptions moved. Module 2 switched to a fresh immutable release and kept the previous release for rollback.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` on the laptop passed 10 Module 2 cases and 35 Sender v2 cases with three environment skips. `python -B Module2_Tab/sync.py --push --access-note .work/PI_ACCESS.md` reported 69 files and the new release; `python -B Sender_v2/sync.py --push` reported 23 files matching `192.168.137.88`. The Pi 5 services restarted active with `Description=AMAR ...`, port 8741 still listening on `10.73.1.1`, and zero unintended restarts. After the tab reboot the app ran from `b97f0c439746e7b31032` and a `grim` capture of the real 1024 × 600 session showed the AMAR home screen, logo and connected Pi 5 link. `python -B tools/project/check_workspace.py` passed eight components, 41 documents and 332 links. Evidence: `artifacts/screenshots/module2/2026-12-12/`.
- **Diagnostics** The initial SFTP comparison walked the Pi 5 runtime media and log directories and had to be stopped; remote `sha256sum` replaced it. `install_kiosk.py` reported that a reboot was needed because it also renamed the managed boot comment, so the tab was rebooted instead of only restarting LightDM. The Pi 5 logged its expected warning that the Zigbee serial adapter is not connected.
- **Known gaps and risks** Physical touch, clinical sensors, camera, audio, battery and dock acceptance were not re-run; earlier bench results still apply. The Pi still exposes an active local draft on the tab. Installed paths, service names, data directories and the `immortals-tab` session keep their original identifiers deliberately because the owner has not asked for a path rename.
- **Rollback and recovery** Module 2: repoint `/home/pi/Desktop/Immortals_Tab` to `~/.local/share/immortals-tab-releases/5de2fb488697d069cb07` and restart LightDM; the kiosk installer backup is `/var/backups/immortals-tab/20261212T144847+0530/restore.sh`. Module 1: restore `Sender_v2` from the preceding source revision `d6c9b2c`, run `sync.py --push`, reinstall the units, then restart both services; the patient database, media and secrets were not replaced.

## Module 2 circuit completion and INA219 reallocation to the Module 1 pack

- **Date, time and author** 2026-12-12 15:00:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the project owner's request while completing the Module 2 circuit.
- **Changed paths** `docs/hardware/MODULE1_MAIN_WIRING.md`, `docs/hardware/MODULE2_TAB_WIRING.md`, `docs/hardware/README.md`, `docs/hardware/bom/README.md`, `docs/hardware/bom/Inventory.md`, `Module2_Tab/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`, `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`, `docs/hardware/MODULE_WIRING_GUIDE.pdf` and this log.
- **What changed** The owner bought one INA219, so the tab's current-monitor pick row, shunt path, 0x40 I²C entries and bench check were removed and the single board is now documented on the Module 1 main pack: high-side in the protected positive after the fuse and before the switch, 3.3 V logic, address 0x40. The pack-voltage divider is now the alternative. The tab guide records the owner's built power feed (MT3608 OUT+ / OUT− to Zero header pins 2 and 6, micro-USB PWR IN unplugged) and the added 5 V buzzer with a CDIL TIP41C low-side switch on GPIO17 / physical 11, a 470 Ω base resistor, a 10 kΩ base-emitter pull-down and a 1N5819 only for a magnetic type. The tab's power, header, I²C and bring-up tables now expect only 0x5A, and the buzzer has its own bench check.
- **Why needed** The tab guide still assigned the only INA219 to the tab and told the builder to route cell current through it, which contradicts the hardware on the bench. Built as written, the tab would carry a shunt it does not have and a battery readout that cannot work.
- **Why this decision** The owner wants pack-level runtime data on the main unit and owns only one board. The INA219 gives pack current and voltage on the existing bus without waiting for the isolated-ECG change, while the tab keeps its TP4056 / MBR4045PT / booster path and reports no battery telemetry. Recorded the printed 3.2 A limit and the roughly 4 A combined-load estimate so the shunt is measured before it is trusted, with lower-shunt, single-branch and INA226/INA228 options.
- **Validation** `python -B tools/project/check_workspace.py` and `tools/project/run_checks.ps1 -Only workspace` passed (8 components, 41 documents, 332 links). `git diff --check` was clean. Rebuilt `python -B tools/project/build_wiring_pdf.py`, `--module 1` and `--module 2`: 23, 14 and 7 pages, SHA-256 `eae87c8ff106306a0621e53076da3f5d587903dc7eee72bd6c0495ca742540ca`, `1bf659ae0e74289056cd68bb1306d703b7cf2450050f6be8705f508854c24c6e` and `67f246eb1c9d3a719b26374557da5e36685e7e755faa849887bd4b5723cb949e`. Extracted text contains the new INA219, INA226, TIP41C and 0x40 wording. No hardware was powered or measured. The two modified load-cell STL files are owner work and were left untouched.
- **Known gaps and risks** The INA219 build, shunt dissipation, pack peak current and 0x40 reading are untested; `Sender_v2` does not read 0x40 yet. The tab application still probes 0x40 and leaves its battery field blank. The TIP41C and 1N5819 are not in the recorded stock, and the buzzer type, current and GPIO17 integration are unconfirmed. Feeding 5 V into header pins 2/6 bypasses the micro-USB input protection, so the two supplies must never be connected together. `bom/Inventory.xlsx` was not rewritten: it has no module-allocation columns and an openpyxl save would drop its drawing, so the allocation is recorded in `Inventory.md` only.
- **Rollback and recovery** All edits are uncommitted. Restore the previous documents with `git checkout -- docs/hardware Module2_Tab/README.md docs/planning/IMPLEMENTATION_STATUS.md` and rebuild the PDFs with the same three commands. Before this change the guides were `MODULE-1` 12 pages, `MODULE-2` 7 pages and the combined guide 21 pages.

## Module 2 ESP32-CAM camera over the tab's GPIO UART, with flash control

- **Date, time and author** 2026-12-13 02:55:11 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the project owner's request after the tab's CSI camera socket stopped producing frames.
- **Changed paths** Added `Module2_Camera/firmware/AmarCam/AmarCam.ino` and `Module2_Camera/README.md`, and `Module2_Tab/tests/{test_camera.py,test_kiosk_config.py}`. Edited `Module2_Tab/{media.py,app.py,instruments.py,encounters.py,install_kiosk.py,README.md}`, `docs/hardware/MODULE2_TAB_WIRING.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/PROJECT_STRUCTURE.md` and this log. Board captures, the 4 MB flash backup and the bench scripts stay in the private `.work/cache/esp32cam-20261212/`. The two modified load-cell STL files are owner work and were not touched.
- **What changed** The tab can now take its photos from an ESP32-CAM on the Pi header instead of the damaged CSI socket. The new firmware serves JPEG stills over UART0 (`PING`, `INFO`, `CAP <size> <quality>`, `LAMP <0|1|on|off|toggle>`, `RESET`), prefixes every image with `IMG <len> <width> <height> <crc32>` and drives the AI Thinker flash LED on GPIO4. The tab gained an `Esp32Camera` backend beside the unchanged `rpicam` one, selected by `device.json` `camera_source` (`esp32`/`esp32cam`/`esp32-cam`/`uart`), optional `camera_device` and `camera_baud`. `Hardware` now reports the camera from the serial link when that source is configured, `install_kiosk.py` enables the PL011 on GPIO14/15 with `enable_uart=1` and `dtoverlay=miniuart-bt`, strips `console=serial0,`/`console=ttyAMA0,` from `cmdline.txt`, and gained the pure `merge_settings`/`kernel_command` helpers so those rules are testable off the Pi, and the camera screen shows a **Flash** button that reflects the pin read back by the board and switches off when consent is withdrawn or the screen closes.
- **Why needed** The owner reported the tab's CSI camera as damaged and supplied an ESP32-CAM for the same job, then asked for the flash to be switchable from the tab like a normal camera. A working camera path is required before patient photos and document images can be accepted on the Zero.
- **Why this decision** The GPIO UART was chosen over USB and over Wi-Fi: the Zero's only micro-USB data port already carries the touch panel, and the link must work with no network credentials or router. The PL011 keeps Bluetooth on the mini UART, so the existing RFCOMM control fallback survives. `miniuart-bt` was preferred to `disable-bt` for that reason. A CRC32 on every payload with a marker check on the Pi side lets a corrupt frame fail loudly instead of saving a truncated photo. The CSI backend is untouched so an undamaged camera still needs no configuration change, and the existing preview loop is reused through a repeated 320 x 240 `CAP` request rather than a streaming mode. Frame buffers are now allocated once at the largest size because re-initialising per resolution change returned ESP_FAIL on this clone.
- **Validation** Firmware compiles for `esp32:esp32:esp32cam` (353,473 bytes, 26,088 bytes of globals) and was flashed to COM15 with a verified hash. On the bench: `PONG 1.1.0`; `INFO` reports MAC `a8:42:e3:56:90:b0`, sensor `0x3660`, PSRAM, heap and `lamp`/`gpio` state; 32 consecutive `qvga`/`uxga`/`qxga` captures all decoded, then 24 more with zero geometry mismatches; `still(92)` and `still(80)` wrote 2048 x 1536 and 1600 x 1200 originals; the flash read back `gpio=1` and the owner visually confirmed the white LED lit and then went out. `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 32 tests (10 existing, 22 new hardware-free protocol and boot-configuration cases), exit 0. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 335 links. `tools/project/run_checks.ps1 -Only workspace,tab` reported Workspace and Module 2 passed.
- **Diagnostics** The CH340 bridge asserts DTR/RTS on open and holds the board in reset, so the first command after opening the port is lost; the client now releases those lines and resends on the same open link, and the reply parser skips boot ROM output. `os.fsync` on a read-only handle failed on Windows, so the still is opened `rb+`. A capture issued right after a resolution change could return the previous geometry; the firmware now discards one queued frame and the Pi rejects a still whose dimensions do not match the request. Re-running `run_checks.ps1` with its own stderr redirected makes PowerShell raise `NativeCommandError` on the first unittest line and reports the tab check as failed, because the script sets `$ErrorActionPreference = 'Stop'`; the unredirected invocation passes.
- **Known gaps and risks** The Pi Zero 2 W is not available, so the GPIO UART link, the kiosk Flash button, `serial-getty@ttyAMA0` shutdown and a full-resolution photo on the mounted panel are unverified; all bench work used the board's USB programmer on UART0. The image is hazy and low-contrast, which points at the lens or its protective film rather than the sensor. The flash adds no measurable luminance to the frame at room distances, so it is a fill light, not a torch. Preview runs at roughly 1-3 frames per second. 921600 baud is untested on the Zero's UART; the documented fallback is `LINK_BAUD 460800` with `camera_baud` 460800. No repository change has been committed yet.
- **Rollback and recovery** Reflash the stock 4 MB image from `.work/cache/esp32cam-20261212/backup-4mb.bin`, or leave `device.json` at `camera_source: csi` to keep using `rpicam`. Restore `config.txt` and `cmdline.txt` from `/var/backups/immortals-tab/` and re-enable `serial-getty@ttyAMA0` to return the header UART to a console. Removing `Module2_Camera/`, the `Esp32Camera` class and its two call sites returns the tab to the preceding behaviour.

## Module 2 aiming laser switched from the temperature test

- **Date, time and author** 2026-12-13 12:12:40 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the project owner's request that the red aiming laser light while the tab takes an infrared temperature reading.
- **Changed paths** `Module2_Tab/{instruments.py,encounters.py,app.py,README.md}`, added `Module2_Tab/tests/test_aim.py`, `docs/hardware/MODULE2_TAB_WIRING.md`, the rebuilt `docs/hardware/MODULE-2_WIRING_GUIDE.pdf`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** The tab now owns the aiming laser. `instruments.Aim` drives BCM GPIO23 through `lgpio`, then `RPi.GPIO`, then `/sys/class/gpio`, claims it low at start and reports `ready` false when no backend works. `Hardware` holds one instance. The infrared-temperature guide switches the beam on when its screen opens, adds an "Aim light on · keep the beam away from eyes" line, releases it when the sensor disappears, and `App.show` releases it on every exit from the guide; shutdown closes the driver. A watchdog releases the beam after 90 seconds even if the screen stops updating. The wiring guide now carries the low-side NPN circuit (1 kΩ base, 10 kΩ base-emitter pull-down, emitter to GND, collector to the module return, module on 5 V), the laser-class limits, the safety rules, an LED-first bench check, and `python3-lgpio` in the tab's package list.
- **Why needed** The owner wants the aiming dot visible exactly while the IR thermometer is being used, and reported that the MLX90614 is wired to the Pi Zero 2 W. The wiring guide only proposed an unidentified brass emitter with no control path.
- **Why this decision** A low-side NPN lets the 3.3 V GPIO switch a laser that draws its rated current from the 5 V rail, and the pull-down keeps it dark during boot before the pin is configured. Default-off everywhere — missing backend, failed write, screen change, shutdown and the 90-second cap — is the safe failure direction for a visible laser. The backend order avoids a hard dependency on one GPIO package while still prefering the maintained one, and the tab reports "Aim light unavailable" rather than crashing. A rated ≤5 mW module with its own driver is required because a bare diode cannot be current-limited by a resistor at this power.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 41 tests (32 previous, 9 new laser cases covering absent backend, on/off, idempotent off, failed write, the watchdog, a refreshed deadline, safe double close, the documented pin and the single Hardware instance), exit 0. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links. `python -B tools/project/build_wiring_pdf.py --module 2` rebuilt the 9-page guide (74,024 bytes, SHA-256 `8F836FE88B9A63771997911F9D36637B4D2B1D309B1525EE6624A06499D339B6`) and its extracted text contains the aiming-laser section, GPIO23, the 90-second release, the class limit and `lgpio`. No hardware was powered: the laser is not built and the Pi is unavailable.
- **Known gaps and risks** The NPN circuit, GPIO23 behaviour on the Zero, the laser module and the 90-second cap are unverified. No laser module is in the recorded stock and the brass emitter's wavelength is still unknown, so it must stay unpowered. The laser is not interlocked with the patient's position and relies on the operator; the label, mounting angle and eye-safety review are open. The new status strings fall back to English because only English copy exists. The camera work in the preceding entry is still unverified on the Zero.
- **Rollback and recovery** Revert `Module2_Tab/{instruments.py,encounters.py,app.py}` and `tests/test_aim.py`; the tab then runs without any GPIO23 access. Physically, unplug the laser module's 5 V lead and remove the GPIO23 jumper. If the module is left fitted with no backend, `Aim` never drives the pin and the transistor's 10 kΩ pull-down keeps the beam off.

## Module 2 aiming laser: bare diode and BC547 details

- **Date, time and author** 2026-12-14 15:48:12 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, after the owner reported that the aiming light is a bare red diode with only red and black wires, and that a BC547 is on hand.
- **Changed paths** `docs/hardware/MODULE2_TAB_WIRING.md`, the rebuilt `docs/hardware/MODULE-2_WIRING_GUIDE.pdf` and this log. No application code changed.
- **What changed** The aiming section now documents the owner's actual parts instead of requiring a driver module. A bare diode has no current limit of its own, so the guide adds the series resistor as part of the switched circuit: 5 V to the red (+) wire, black (−) through 150 Ω to the BC547 collector, emitter to GND, 1 kΩ from GPIO23 to the base and 10 kΩ from base to emitter. It records the BC547 TO-92 pinout as Collector-Base-Emitter with the printed face toward the reader, the current calculation for a 2.0–2.5 V diode at 20–25 mA, a 220 Ω first power-up value, a 100 Ω floor, the diode-mode polarity check, and an LED-first test. The parts and pick rows now list the BC547 and the 150–220 Ω resistor.
- **Why needed** The previous text said to use a module with a built-in driver and that a resistor-fed bare diode would be destroyed. That matched a generic recommendation, not the hardware the owner holds, and a builder following it could not wire the laser at all.
- **Why this decision** A series resistor plus the BC547 low-side switch is the simplest circuit that works with the parts on hand, and it keeps the 3.3 V GPIO out of the diode's current path. The first-power-up resistor is deliberately dimmer than the final value so a mis-marked diode is not overdriven before its current is measured. The safety limits and the "measure before trusting" rule are kept because a bare diode's power and wavelength are unknown.
- **Validation** `python -B tools/project/build_wiring_pdf.py --module 2` rebuilt the 9-page guide (SHA-256 `ACD31098607A013F52F6CB35757CADBDC9C13C27925167ED5FC0433924AC276C`); extracted text contains BC547, 150, 220, bare diode and Collector. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links. The Module 2 suite remains at 41 tests, unchanged by this documentation edit. No hardware was powered.
- **Known gaps and risks** The diode's forward voltage, rated current and optical power are unmeasured, so 150 Ω is an estimate, not a calibration. A bare diode has no ESD or reverse-polarity protection and no lens mount, and the owner must confirm it is 5 mW or less before use. Nothing is built or verified on the Zero. The software safety behaviour is unchanged from the preceding entry.
- **Rollback and recovery** Restore the previous `MODULE2_TAB_WIRING.md` with `git checkout -- docs/hardware/MODULE2_TAB_WIRING.md` and rebuild the PDF with `python -B tools/project/build_wiring_pdf.py --module 2`. Physically, leave the diode disconnected and GPIO23 open; the tab then reports "Aim light unavailable" and the temperature test still works.

## Module 2 buzzer switch changed to BC547

- **Date, time and author** 2026-12-14 16:50:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request.
- **Changed paths** `docs/hardware/MODULE2_TAB_WIRING.md`, two comment/docstring lines in `Module2_Tab/instruments.py`, the rebuilt `docs/hardware/MODULE-2_WIRING_GUIDE.pdf` and `docs/hardware/MODULE_WIRING_GUIDE.pdf`, and this log.
- **What changed** The buzzer driver is now a CDIL BC547 in TO-92 instead of the TIP41C: 1 kΩ from GPIO17 / physical 11 to the base, 10 kΩ from base to emitter, emitter to pin 6, collector to buzzer −, buzzer + to pin 2. The heading, parts row, pick row, bench check and code comments follow. The TIP41C with a 470 Ω base resistor stays documented as the alternative above about 50 mA. The aiming-laser section is unchanged.
- **Why needed** The owner asked whether the BC547 already bought for the aiming switch can replace the TIP41C, and it can: the buzzer draws 20–30 mA, well inside the BC547's 100 mA rating, and the 1 kΩ base resistor gives about 2.6 mA of drive. The part is smaller, cheaper and already on hand.
- **Why this decision** Documented the part the owner intends to fit rather than leaving a TIP41C note that would contradict the build. Kept the higher-current alternative so a later, louder buzzer is not wired to an undersized transistor.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 55 tests. `python -B tools/project/build_wiring_pdf.py` and `--module 2` rebuilt the 26-page combined and 10-page tab guides, SHA-256 `4f381e6cec81c9ad15ef6e227078c5a6bf14b13a21efeb3f9d8d599eaf5fed70` and `0a7b10271fd96a0270fbbf8825443c0273b5afaabee7fd96b0fc001fc303188d`. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links, and `git diff --check` was clean. No hardware was powered or measured.
- **Known gaps and risks** The buzzer type, polarity and current are still unmeasured, so the 50 mA ceiling is a limit, not a measurement. The 1N5819 is only needed for a magnetic type. GPIO17 is not driven by the tab application yet.
- **Rollback and recovery** Reverse the edits in place: heading and rows back to TIP41C, 1 kΩ back to 470 Ω, and the two code comments back to TIP41C, then rebuild both PDFs. Do not use `git checkout` on these paths, because the working tree also holds other uncommitted work from this period.

## Module 1 serves the station link and relays calibration

- **Date, time and author** 2026-12-15 09:56:45 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, recording work written on 14 December 2026 between 14:27 and 18:33 that had no log entry.
- **Changed paths** `Sender_v2/module1_sensors.py`, `Sender_v2/module1.py`, `Sender_v2/module1_config.json`, `Sender_v2/tests/test_module1.py`, the regenerated `Sender_v2/source-sha256.json` and this log.
- **What changed** Module 1 now owns the station link. `Acquisition` gained `ScaleWifi`, a one-link TCP server on `station_bind`/`station_port` (default `0.0.0.0:8890`) that accepts the station, decodes its `key=value` telemetry into a second `ScaleStream` and queues `{...}` reply lines; `ScaleStream.feed_line` shares `_apply` with the retired BLE packet path so both transports produce identical statuses. The BLE worker was replaced by a `scale_wifi` worker, and `station_values` prefers the Wi-Fi stream (fresh within 3 s) with the BLE snapshot only as a fallback. `scale_command` sends a validated command over Wi-Fi when online, else through `ScaleLink`, the retained BLE command channel. `validate_scale_command` normalises and rejects unknown commands and out-of-range `CAL`/`MOUNT` arguments before either transport sends them. `live` now carries a `station` block (`online`, `weight`, `height`) from `station_status`, and `dispatch` answers `{"op": "scale"}` outside the controller lock, because a calibration command waits on the station while record and media operations must keep the lock. The BLE client connect timeout rose to 20 s and the acquisition loop now survives any exception, since a dropped link surfaced as a D-Bus EOF and killed the station until a service restart. In `module1_config.json` the tab-facing bind address moved from `10.73.1.1` to `0.0.0.0` and `station_port` was added, so the tab can reach the API on the access point or the service network.
- **Why needed** The station is a Wi-Fi client since it lost its BLE service, and the operator needs tare, calibration and the height reference without opening a serial console, from the tab's new settings page.
- **Why this decision** Serving the station from Module 1 keeps one authenticated surface for the tab and avoids a second credential store on the station, and reusing the existing status vocabulary means the tab's labels did not change. Command reply correlation is one outstanding request under a lock, so a reply can never be delivered to the wrong request. Only the delivery path changed; the BLE code was kept because discarding it would also discard the tested packet decoder that the history still refers to.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Sender_v2` passed 42 tests with 3 skipped, exit 0, including seven new cases: Wi-Fi line parsing, rejected junk lines, the TCP telemetry and command round trip, command validation without a live link, single delivery of a reply, the `scale` operation reaching the link, and a JSON-serialisable `live` station block. SHA-256 of `module1.py`, `module1_config.json`, `module1_sensors.py` and `tests/test_module1.py` match the regenerated `source-sha256.json` entries, so the manifest still describes this working tree. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links, and `git diff --check` was clean. No Pi and no station were powered, so the socket, the 8890 port and the access-point reachability are unverified.
- **Known gaps and risks** `ScaleLink` never attaches now that the BLE worker is gone, so `scale_command` and `station_values` fall back to a link that always reports "Weight station is not connected"; Wi-Fi is the only live transport, and the retained BLE code is dead weight until a station is flashed with BLE again. `station_status` reports `online` true when either transport is up, but only Wi-Fi can actually be up, so the flag is effectively the Wi-Fi freshness window. `0.0.0.0` widens the tab-facing listener to every interface; TLS and the pairing token remain the only authorisation. The manifest hashes were produced by `sync.py` during the 14 December synchronization; they show the local tree matches the manifest, not that the Pi is running it.
- **Rollback and recovery** Revert the five files and restart `immortals-module1.service`; the tab then reports the station offline and keeps working with weight and height unavailable. Restoring the `scale` BLE worker in `Acquisition.start` returns the station readings to the BLE path once a BLE-capable station is flashed.

## Module 2 Weight & Height Station settings page

- **Date, time and author** 2026-12-15 09:56:45 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, recording work written on 14 December 2026 between 14:31 and 19:00 that had no log entry.
- **Changed paths** `Module2_Tab/app.py`, `Module2_Tab/link.py`, `Module2_Tab/instruments.py`, `Module2_Tab/encounters.py`, `Module2_Tab/tests/test_tab.py` and this log.
- **What changed** The tab gained **Device & Settings > Weight & Height Station** (`page_scale`): it shows the station link state and both readings, fetches the saved calibration with `INFO`, and offers **Tare**, **Calibrate** with a known mass, **Set height reference** and **Clear calibration** behind a confirmation. The approval is stored in the `scale_calibration` record, and a reflashed or cleared station drops a stale approval instead of keeping one. The home and settings screens show the station state, and `SCALE_STATES`/`STATION_STATES` explain each refusal (`waiting_for_station`, `needs_tare`, `needs_calibration`, `needs_mount`). `instruments.measurement_text` formats a height in centimetres, inches and feet-inches and is now used by both the test screens and the encounter summary. `link.MainUnit` tries every address in its optional `hosts` list before falling back to RFCOMM, and gives a `scale` request a 16 s socket timeout because calibration waits on the station. Several English strings were wrapped for the interface language files.
- **Why needed** Tare, calibration and the height reference could only be set from a serial console, which the deployed station does not have, and a refused weight showed a status name with no instruction. Heights are also read to families in feet and inches.
- **Why this decision** Putting the controls in the existing settings screen reuses the tab's approval and session handling rather than adding a second configuration surface, and every destructive command is confirmed because a wrong tare or factor invalidates the station for the next patient. The multi-address connect keeps one tab working on the access point and on the service network without a filesystem change, and TLS plus the pairing token still authorise each request.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 60 tests, exit 0, including new cases for the feet-and-inches text, the gate naming the station state to clear, an approved calibrated station supplying a weight, and an unapproved station not reporting one. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links, and `git diff --check` was clean. The page was not opened on a Pi and no station was connected, so the rendered screen, the command round trip and the stored approval are unverified.
- **Known gaps and risks** Nothing here has been exercised against Module 1 or the station: the page was never displayed on the Zero, and the `scale` operation depends on Module 1's new Wi-Fi relay, which is itself unverified. Only English copy exists, so the new strings fall back to English on a Hindi or Bengali interface. The calibration approval records intent, not that the station's saved factor was measured correctly.
- **Rollback and recovery** Revert the five files; the settings screen then loses the station page and the tab reports weight and height unavailable, while the rest of the encounter workflow is unaffected. No stored patient data is removed by that revert, and an operator can still read the station over USB serial.

## Module 2 audio capture resolves the I2S card and its native format

- **Date, time and author** 2026-12-15 09:56:45 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, recording work written on 14 December 2026 between 14:52 and 19:04 that had no log entry.
- **Changed paths** `Module2_Tab/media.py`, added `Module2_Tab/tests/test_hardware.py` and `Module2_Tab/tests/bench_hardware.py`, and this log.
- **What changed** `capture_cards` parses `arecord -l`, and `capture_device` resolves a recordable device when `alsa_device` is unset or `default`: it prefers a capture card whose id names a voice HAT, I2S, ADAU or microphone and returns `plughw:<card>,<device>` so ALSA resamples the pair's native rate to the encounter rate. `record` now asks ALSA for `S32_LE` first and narrows the samples in software, falling back to `S16_LE` only when the first request fails. `bench_hardware.py` checks every peripheral on the tab with the kiosk's own drivers, printing PASS/FAIL per device behind `systemctl stop lightdm`.
- **Why needed** The two INMP441 microphones arrive as a non-default I2S card, so the default capture device recorded silence, and asking ALSA for 16-bit capture on a card that delivers 24-bit samples in a 32-bit slot returned interleaved halves that played back as clipped noise.
- **Why this decision** Device discovery in the app avoids pinning one card number that changes with enumeration order, and requesting the native format before narrowing keeps the conversion in one place instead of guessing at an ALSA format that misinterprets the hardware. The bench script exists because these faults are only visible on the tab.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 60 tests, exit 0, with hardware-free cases covering card parsing, device selection and the 32-bit-to-16-bit reduction. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links, and `git diff --check` was clean. No Pi was available, so no recording was captured and `bench_hardware.py` was not run.
- **Known gaps and risks** Capture is unverified on the Zero: the card id, the sample width and the audible result are untested, and a card that refuses `plughw` still fails. The bench script needs the kiosk stopped, so it is an operator step, not a routine check.
- **Rollback and recovery** Revert `media.py`; capture returns to the configured or `default` device at 16-bit and the earlier silent or noisy behaviour returns. The two test files can be dropped without affecting the app.

## INA219 allocated to the Module 1 pack

- **Date, time and author** 2026-12-15 09:56:45 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, recording a 12 December 2026 owner decision that was written into the documents but not logged.
- **Changed paths** `docs/hardware/MODULE1_MAIN_WIRING.md`, `docs/hardware/bom/Inventory.md`, `docs/hardware/bom/README.md`, `docs/hardware/README.md`, `Module2_Tab/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/PROJECT_STRUCTURE.md` and this log.
- **What changed** The single INA219 current monitor is documented as the Module 1 pack monitor: a new wiring section covers the high-side shunt between the fuse and the DC switch, the shared I2C bus at 0x40 with A0/A1 strapped low, the logic-supply pins and the 3.2 A shunt limit with the measured-peak caveat, and the ADS1115 divider is kept as the alternative for a pack-voltage-only reading. The inventory, the BOM index, the hardware index and the tab README now state that the tab has no battery monitor. `IMPLEMENTATION_STATUS.md` records the allocation and adds the ESP32-CAM and aiming-laser paragraphs to Module 2, and `PROJECT_STRUCTURE.md` lists `Module2_Camera/` with its flash target.
- **Why needed** The documents still described an INA219 on the tab, which would have sent a builder looking for a part that is now allocated elsewhere and would have implied battery telemetry the tab does not have.
- **Why this decision** Recording the allocation where each document already discusses the part keeps one story across the wiring guide, the inventory and the status page, and the divider stays documented so a pack-voltage reading is still possible without a second monitor.
- **Validation** `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links, exit 0, and `git diff --check` was clean. The wiring PDFs in `docs/hardware/` were rebuilt earlier in this period and were not rebuilt for this edit; the three PDFs currently differ from their Markdown sources by the aiming, buzzer, camera and INA219 text. No board was fitted and no current was measured.
- **Known gaps and risks** The 3.2 A shunt rating may be below the four branches' combined peak, which is recorded as a measurement to take rather than a result. Sender v2 does not read 0x40, so the pack monitor is a wiring proposal, not telemetry. The PDFs are stale against the Markdown until they are rebuilt with `tools/project/build_wiring_pdf.py`.
- **Rollback and recovery** Revert the seven documents; the tab then appears to own the INA219 again, which contradicts the built hardware. Restore the PDFs from the last commit if a print copy is needed before a rebuild.

## Ignore private agent working files

- **Date, time and author** 2026-12-15 10:02:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's instruction to keep the private files out of the public repository while pushing everything else.
- **Changed paths** `.gitignore` and this log.
- **What changed** `DREAMS.md`, `IDENTITY.md`, `SOUL.md`, `USER.md` and `memory/` are now ignored as private laptop material beside the existing `.work/` rule. The files stay on disk and were not deleted or moved.
- **Why needed** Those files hold assistant persona notes and a session corpus on the laptop, and the repository is published to a GitHub remote.
- **Why this decision** Ignoring keeps the working files available locally, which deleting them would not, and matches how `.work/` is already treated.
- **Validation** `git status --short` no longer lists them, and `git check-ignore -v` reports the new rule for each path.
- **Known gaps and risks** The rule is root-anchored, so a copy of these names in a subdirectory would still be tracked. Nothing else in the tree was checked for similar content.
- **Rollback and recovery** Remove the five lines from `.gitignore`; the files then reappear in `git status` and can be committed deliberately.

## Release push on 15 December: commit boundary

- **Date, time and author** 2026-12-15 10:10:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's instruction to push the verified work while another session was editing the same tree.
- **Changed paths** This log only; the entry records which files the commit carries. The committed set is the camera, aiming-laser, buzzer, audio, station-link and documentation work named in the five entries above.
- **What changed** The work above was committed to `main` and pushed to `origin`. Two groups of changes were deliberately left out of the commit: the re-exported case models (`MAIN CASE.stl` and `RING.stl` replacing `MAIN CASE(LOAD CELL).stl` and `CASE RING(LOAD CELL).stl`), and the website-root rename `Immortals-dashboard` to `AMAR-Connect` together with the patient-profile sync work that appeared in `Sender_v2/{patient_common.py,patient_sender.py,module1_links.py}` and `Receiver_v2/{main.py,patient_common.py,patient_gateway.py,main.py,tests/}`. All of those remain uncommitted in the working tree.
- **Why needed** The working tree changed under this session between 09:57 and 10:04: the nested website repository was moved and the patient sync files grew by hundreds of lines. Committing everything would have captured another session's unfinished work and a rename its documentation has not caught up with.
- **Why this decision** Only files whose behaviour was checked here were staged, so every committed path has a recorded test result and a rollback note. The excluded paths stay visible in `git status` for the session that is working on them, and nothing was deleted or reverted on disk.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` re-run at 10:04: `Sender_v2` passed 42 tests with 3 skipped and `Module2_Tab` passed 60 tests, both exit 0, with the other session's `patient_common.py` changes present in the tree. `python -B tools/project/check_workspace.py` passed 8 components, 41 documents and 337 links at 09:57 while `Immortals-dashboard/` still existed; after the rename it reports 8 components, 37 documents, 318 links and 23 errors, every one of them naming the moved website root or a link into it. `git diff --check` is clean on the staged set.
- **Known gaps and risks** The workspace check fails on `main` until the rename's own documentation follow-up is committed, so the tree is not self-consistent at this commit. `Sender_v2/source-sha256.json` records the hashes from the 14 December synchronization and now no longer matches the uncommitted `module1_links.py` and `patient_sender.py`, which the manifest still lists at their previous hashes; that divergence belongs to the in-flight work, not to this commit. The re-exported STL geometry is unverified, since the files differ in size from the committed pair.
- **Rollback and recovery** Revert the commit titled `Add the station link and tab peripheral work with records` on `main` (`git revert`); the tree returns to the 12 December release and the left-out work in the working tree is unaffected.

## Module 2 peripheral bench run on the tab

- **Date, time and author** 2026-12-15 12:50 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, run against release `f9a48c458cfdeb643e0f` on the tab at `192.168.137.192`.
- **Changed paths** `Module2_Tab/README.md` (bench command) and this log. The exercised scripts `Module2_Tab/tests/bench_hardware.py` and `Module3_Scale/tests/check_station.py` are unchanged from commit `cb86a1a`.
- **What changed** `bench_hardware.py` ran twice with `lightdm` and the kiosk stopped so GPIO17 and GPIO23 were free. The aim laser passed (`backend lgpio`, on then off), the temperature taken with the aim light passed (beam on, a fresh sample while lit, 23.03 °C then 22.31 °C), the infrared sensor passed (23.03 °C, quality `good`), the buzzer passed (one beep), and the microphone and camera checks failed. The run also exercised the committed `Aim._connect()` path: the driver claims its pin on construction, retries the claim when `on()` finds it unowned, and `close()` stops any further claim.
- **Why needed** The peripheral work had only hardware-free unit tests and the earlier entry recorded that the bench script was never run; the owner asked for the laser first and every remaining test, including the Module 3 station check.
- **Why this decision** The bench uses the kiosk's own `Hardware`, `Aim`, `Buzzer`, `media.record` and `Esp32Camera` code, so a PASS describes the shipped path rather than a separate diagnostic script. The station check uses the tab's authenticated `live` and `scale` operations, which is the same surface the Weight & Height Station page uses, and leaves `TARE`/`CAL` opt-in so a bench run cannot overwrite the operator's calibration.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 60 tests, exit 0, including two new aim-reclaim cases and three microphone-format cases; `python -B -m unittest discover -s tests -p "test_module1.py"` in `Sender_v2` passed 22 tests with 2 skipped, exit 0. `bench_hardware.py` reported 4/6 PASS: aim laser, temperature with aim light, surface temperature and buzzer passed. Microphone: first run `L peak 0.229 rms 0.083`, `R peak 0.000 rms 0.000`; second run `L peak 0.969 rms 0.088`, `R peak 0.995 rms 0.019`, so the left channel is live and the right is silent or floating. Camera: a raw `PING` at 921600 on `/dev/serial0` returned no line on five sends and `Esp32Camera.ping()` timed out on all attempts, although the owner had just seen the camera and its flash working in the app. `check_station.py` was not expected to pass: the station still reports `wifi=down`, so Module 1 has no station block to verify.
- **Known gaps and risks** The right INMP441 and the ESP32-CAM need physical checks after the vero-board rewiring: the right channel reads zero, and the camera UART is silent even to a raw command, which points at the camera's power or TX/RX wiring rather than the app. The station's Wi-Fi radio still associates without a DHCP lease and scans no networks, so weight and height remain unavailable on the tab and the Module 3 check cannot pass until the ESP32 side is fixed. The bench runs with the kiosk stopped and the laser lit for about two seconds, so it is an operator step, not an unattended test.
- **Rollback and recovery** Revert this README and log edit; the two bench scripts can be dropped from the tab without affecting the app. The aim driver's re-claim path is already committed and reverting `cb86a1a` restores the previous one-shot claim.

## Weight and height accepted across the two Pis' clock skew

- **Date, time and author** 2026-12-15 13:01 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode.
- **Changed paths** `Module2_Tab/instruments.py`, `Module2_Tab/encounters.py`, `Module2_Tab/link.py`, `Module2_Tab/tests/test_tab.py` and this log.
- **What changed** `age()` takes an optional reference time, `Guide.sample()` takes the tab time at which the `live` reply arrived (`seen_at`) and measures freshness and the session-start check from it, the encounter refreshes pass `self.worker.seen`, and `Workers` initialises `seen` to `None`. The station's own `observed_at` is still stored as `captured_at`, so the original capture time is preserved.
- **Why needed** During this run the station came online: `check_station.py` reported `station online: True`, `height ready 120 mm`, `weight needs_calibration` and a clean `INFO` round-trip. But the two Pis are not NTP-synced (Module 1 `19:21Z`, tab `17:52Z`, an 89-minute gap), and the tab rejected the station reading as `Stale or invalid sample` because it subtracted Module 1's timestamp from its own wall clock. The same skew would have blocked SpO2 and ECG saves.
- **Why this decision** Module 1 already nulls a sample that is stale on its own clock (`waiting_for_fresh_sample` and the `age > 3` filter), so the tab only needs to know whether the reply itself is recent. Using the receipt time keeps the comparison on one clock without rewriting the preserved capture times, and costs nothing when both clocks are correct.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` passed 61 tests, exit 0, including a new case where an 89-minute-skewed station timestamp is accepted with the receipt time and keeps its `captured_at`. On the tab, the same live station reading returned `Stale or invalid sample` without `seen_at` and `Acquiring — keep still 12.0 cm` with it. `tests/kiosk_flow.py` passed again on release `fc146dc5860c8c3ff731`, and `check_station.py` passed all six checks. `python -B tools/project/check_workspace.py` reports the 23 website-root errors caused by the other session's `Immortals-dashboard` → `AMAR-Connect` rename; none of them name these files.
- **Known gaps and risks** The fix treats a recently received reply as fresh; if Module 1's poll stalls, freshness follows `seen` and blocks correctly, but a reply that is itself old yet received now would pass. The station link, height reading and `INFO` reply are now verified, but the weight still needs the owner's tare and known-mass calibration on the tab, and the ESP32 radio recovered without a recorded cause.
- **Rollback and recovery** Revert the four files; the tab returns to comparing wall clocks and rejects every station or sensor reading while the Pis disagree. No stored patient data is affected.

## Two-way patient, clinical-data and image synchronization

- **Date, time and author** 2026-12-15 13:00:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request that the patient database, clinical data and images be synchronized in both directions between Module 0 (gateway) and Module 1, with everything still reaching the cloud.
- **Changed paths** `Receiver_v2/patient_common.py`, `Receiver_v2/patient_gateway.py`, `Receiver_v2/main.py`, `Receiver_v2/README.md`, `Receiver_v2/ZIGBEE_PROTOCOL.md`, `Receiver_v2/tests/test_gateway_sync.py` (new), `Sender_v2/patient_common.py`, `Sender_v2/patient_sender.py`, `Sender_v2/module1.py`, `Sender_v2/module1_links.py`, `Sender_v2/README.md`, `Sender_v2/ZIGBEE_PROTOCOL.md`, `Sender_v2/tests/test_module1.py`, `Sender_v2/tests/test_patient_flow.py`, `tools/project/run_checks.ps1`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** Patient profiles gained `profile_revision` and `updated_at` on the wire, with a shared `merge()` that keeps the strictly newer copy, treats identical copies as a no-op and reports an equal-revision disagreement as a conflict. Directory pulls now use a durable `since` cursor (`patient_list_request`/`patient_list_page` gain `cursor`, `more` and the legacy `offset` is still answered), and a new `patient_push`/`patient_push_ack` pair carries registrations and corrections from Module 1. Module 1 stores edits in `m1_profile_edits` behind the `m1_directory` view so `patient_submit` keeps the immutable registration envelope, queues dirty profiles in `patient_sync`, seeds the existing directory on the first start after the upgrade, and gives up on a batch after four unacknowledged sends. The gateway creates a missing Firestore patient once, never overwrites cloud `name`/`age`/`sex`, and turns staff `profile_edits` into a higher local revision for the next pull. New `history_request`/`history_page` messages carry transcript, care, note and input captures without `original_base64`; Module 1 keeps them in `m1_history` and serves the new `history_remote` op. New `media_manifest_request`/`media_manifest_page` messages list finalized cloud originals that the gateway publishes into the shared SFTP inbox, and Module 1 fetches them with size and SHA-256 verification. `Media.send_original` now removes a settled remote name before the atomic rename, because OpenSSH `rename` refuses an existing target and a repeated upload after a restart failed. The sender's `--rm`-guarded batch fixes that. `Store` gained a `transaction()` helper, `sync_state`, `patient_sync`, `m1_history`, an `m1_media.direction` column and a `patients.dir_seq` migration.
- **Why needed** Registrations and edits made on Module 1 never reached the gateway, so a patient registered at the touchscreen was absent from the gateway and, when the gateway had no profile document, from the website; edits were visible only on the device. Pulling the directory restarted from the beginning after each reboot, the gateway had no cloud profile upload, and there was no way to move a staff image or an earlier visit back to Module 1.
- **Why this decision** A timestamp plus monotonic revision avoids a central clock and makes an accidental tie visible instead of silently losing a correction; keeping the registration envelope immutable protects the audit trail that outstanding offline submissions depend on. The cursor is the cheapest page boundary that survives a restart, and the legacy offset keeps the gateway and sender deployable in either order. Cloud registration fields stay authoritative because staff registration and audit are authoritative, while `profile_edits` is already the website's correction map. Media reuses the provisioned SFTP path and the existing inbox instead of adding a second transport or radio bytes for images. History is plumbed without Module 2 UI work so the tab surface stays as reviewed this session.
- **Validation** `python -B -m unittest discover -s tests` in `Sender_v2` passed 50 tests with 4 skipped (exit 0) and in `Receiver_v2` passed 9 tests (exit 0); `Module2_Tab` passed 60 tests (exit 0). `tools/project/run_checks.ps1 -Only patient`, `-Only gateway` and `-Only tab` each reported `passed`. On the sender Pi with the service stopped, the deployed suite passed 50 tests with 21 skipped, exit 0, including the repeated-original SFTP transfer and the new fetch-verification case. `python -B tools/project/check_workspace.py` reports 8 components, 37 documents and 319 links with 23 errors, all naming `Immortals-dashboard/` — the website root that another session renamed to `AMAR-Connect`; no error names a file changed here.
- **Known gaps and risks** A correction made on Module 1 is merged into the gateway directory but is not written to the cloud as a staff-visible correction, so the website keeps the registration values plus `profile_edits`; that remains an open design question. Module 2 does not display `history_remote` or the inbound media yet; both are storage-only plumbing. `Store.history` reads the gateway outbox, so history older than the retained 50-receipt window is not paged. The shared radio carries profile batches in 84-byte fragments, so a large directory takes minutes to push. A cloud staff edit whose timestamp lags the device clock is adopted with a one-microsecond bump, which keeps ordering but slightly misstates the edit time. None of the gateway side has been run on the Pi.
- **Rollback and recovery** Revert the named source and document files. Existing databases keep their added columns and tables, which older code ignores; the pre-upgrade Module 1 database is at `/home/pi/backups/patient_data-20261215.sqlite3` on the sender Pi. Reverting `tools/project/run_checks.ps1` removes the `gateway` check key.

## Patient deletions, edits and images proven between Module 0 and Module 1

- **Date, time and author** 2026-12-15 14:55:23 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request that "if any patient is deleted in database then that also should be deleted in module 1 if it pulls, if any data is changed in database any patient name or details then also change those in the module also", following the two-way synchronization entry above.
- **Changed paths** `Receiver_v2/patient_common.py`, `Receiver_v2/patient_gateway.py`, `Receiver_v2/README.md`, `Receiver_v2/VALIDATION.md`, `Receiver_v2/ZIGBEE_PROTOCOL.md`, `Receiver_v2/tests/test_gateway_sync.py`, `Receiver_v2/sync.py`, `Sender_v2/patient_common.py`, `Sender_v2/patient_sender.py`, `Sender_v2/module1.py`, `Sender_v2/README.md`, `Sender_v2/VALIDATION.md`, `Sender_v2/MODULE1.md`, `Sender_v2/ZIGBEE_PROTOCOL.md`, `Sender_v2/module1_config.json`, `Sender_v2/sync.py`, `Sender_v2/tests/test_module1.py`, `Sender_v2/tests/test_patient_flow.py`, each component's `source-sha256.json`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** A deletion is now a first-class directory change. `Store` gained a durable `deleted(patient, deleted_at, revision, seq)` tombstone table that shares the `patients.dir_seq` sequence, `delete_patient()` removes the directory row and any queued push and writes the tombstone, and `dir_changes()` returns `(records, deleted, cursor, more)`. `patient_list_page` carries an optional `deleted` list of `{patient_id, deleted_at, revision}` in the same cursor space as changed profiles, validated on receipt. The gateway records a tombstone when a patient is deleted locally or disappears from a complete Firestore listing (skipped for a 10,000-document or partly unreadable listing), queues a gateway-initiated deletion in `patient_deletes`, and `FirestoreBackend.delete_patient` clears the profile, its `monitoring`, `readings`, `sessions`, `transcripts` and `care_events` subcollections and its `patients/{id}/` images. `cloud_known` tracks patients seen in Firestore so a vanished document can be recognized. `merge_cloud` and `Store.cache` refuse a tombstoned patient, and `patient_push`/`patient_submit` for a deleted ID are answered `rejected`. On Module 1, `PatientSender.delete_patient` applies the tombstone and `Controller.forget_patient` closes the open `m1_sessions` row and clears `m1_profile_edits`, `m1_history` and `m1_discards`; `Controller.apply_remote` returns `stale` for a tombstoned patient so a late page cannot resurrect it. `sync.py` for both roles now targets its actual deployment (Module 1 `/home/pi/Desktop/Immortals_Monitor_v2`; Module 0 `module0.local`, user `module0`, `/home/module0/Desktop/Immortals_Receiver_v2`). `module1_config.json` `gateway_sftp` now points at `immortals-media@module0.local`. The READMEs, both `ZIGBEE_PROTOCOL.md` copies, `MODULE1.md`, the two `VALIDATION.md` records and `IMPLEMENTATION_STATUS.md` describe deletion, the Module 0 layout and the provisioned media account.
- **Why needed** The earlier synchronization merged profiles but had no way to remove one: a patient deleted in Firestore stayed in the gateway cache, was re-created by the next cloud listing, and could be pushed back from Module 1. A staff correction also had no effect on an already-synced Module 1 copy unless its revision changed. The owner asked explicitly for both deletions and edits to reach Module 1 on its next pull. Separately, the old receiver Pi that hosted the SFTP media account is no longer on the network, so image originals had no working path even though the code supported one.
- **Why this decision** Reusing the existing `dir_seq`/cursor space for tombstones means one ordered stream and no second poll: an older cursor that would have missed the profile also receives the deletion, and a colliding sequence cannot reorder the two. Tombstones are kept rather than the deletion being inferred from absence, because absence is indistinguishable from a truncated page or a directory that has not been pulled yet; keeping them also blocks the two resurrection paths (a late push and a stale page). The cloud listing only deletes when it is complete, so an API hiccup cannot wipe patients. Deletions made on the gateway are queued with a retry time, matching the existing outbox pattern, and cloud deletions are not re-queued because Firestore already removed them. On Module 1 the directory row goes, but recorded submissions keep their immutable outbox copies, so the audit trail of a completed capture is not rewritten by a later deletion. Provisioning the SFTP account as `immortals-media` with a forced `sftp-server` command and a group-writable inbox keeps image bytes off the radio and reuses the already-tested `Media.send_original`/`fetch_original` path.
- **Validation** Local: `Receiver_v2` 15 tests, `Sender_v2` 52 tests with 4 skipped, `Module2_Tab` 61 tests, all exit 0; new tests cover a tombstone in the next `patient_list_page`, cloud-deletion detection without resurrection, a rejected push for a deleted ID, a queued Firestore deletion, a Module 1 directory deletion that closes the encounter and ignores a late copy, and a sender-side deletion on the next pull. `tools/project/run_checks.ps1 -Only gateway`, `-Only patient` and `-Only tab` each reported `passed`. On the devices: `sync.py --push` verified 14 files to Module 0 and 23 files to Module 1 and rewrote both `source-sha256.json` manifests from those transfers; the Module 0 suite passed 15 tests and the Module 1 suite passed 52 tests with 22 skipped after stopping its service, both exit 0, and both services restarted active. The live round trip over the Zigbee radios: a gateway registration (`IMM-20261215-408DF0CE-00005`) appeared in Module 1 `patients` and `m1_directory` with `directory_cursor` 13 after the pull; a gateway correction (name `Sync Probe Corrected`, age 42, revision 1) replaced the Module 1 view while the stored registration copy kept the old name, cursor 14; `gateway.delete_patient` removed the gateway row, queued one Firestore deletion and left tombstone revision 2, and Module 1 dropped both rows and recorded the tombstone, cursor 15; a further Module 1 restart brought nothing back. Media: `Media.send_original` uploaded a 20,000-byte blob to the Module 0 inbox and `Media.fetch_original` read it back with a matching SHA-256, and the gateway service user can write the inbox. `python -B tools/project/check_workspace.py` reports 8 components, 41 documents and 342 links with 33 errors, every one of them the pre-existing `Immortals-dashboard/` and `IMMORTALS_*` rename links from the in-flight rebrand; none names a file changed here. `git diff --check` is clean.
- **Known gaps and risks** The gateway still has no Firebase service-account file at `/home/module0/.config/immortals/firebase.json`, so the service logs `DefaultCredentialsError` and cloud upload, cloud profile adoption and cloud-deletion detection have not run on the device; the Firestore deletion path is code- and fake-backed only. No camera has produced an original, so the image chain is proven by transport and checksum, not by a real capture. The gateway offers no dashboard or API action to delete a patient, so a gateway-initiated deletion is reachable only from code; staff deletion in Firestore relies on the console because the website has no delete feature. A tombstone is never pruned, so the `deleted` table grows slowly for the lifetime of the database. A deleted patient's already-downloaded blobs and `m1_media` rows stay on Module 1, and a completed submission keeps its captured patient details as intended. The live test reset Module 1's `directory_cursor` by hand before it started and removed its probe rows afterwards, so the cursor numbers quoted above describe a full re-pull rather than an incremental one. Cloud staff edits whose timestamp lags the device clock are still adopted with a one-microsecond bump.
- **Rollback and recovery** Revert the named source and document files; existing databases keep the `deleted` table and tombstones, which older code ignores, and a reverted sender simply stops applying them. The pre-change Module 1 database is `/home/pi/backups/patient_data-20261215.sqlite3`, and the gateway database was never migrated destructively. Removing the Module 0 media account is `userdel -r immortals-media` plus `gpasswd -d module0 immortals-media`, and the old `gateway_sftp` value can be restored in `module1_config.json`.
- **Follow-up, 2026-12-15 15:09 +05:30** The live probe left a gateway tombstone, a queued Firestore deletion and a Module 1 tombstone for its test ID after the run. All three were removed by hand, so both databases end this work with 12 patients, no probe rows, 12 synced directory pushes and Module 1 `directory_cursor` 15. The earlier statement that only the probe rows were removed understated that residue.

## Cloud round trip, change-sequence fix and latest-only patient history

- **Date, time and author** 2026-12-15 16:18:38 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, continuing the two-way synchronization entry above at the owner's request to prove that a patient deleted in the database disappears from Module 1 and that Module 1 shows only the patient's last cloud history entry.
- **Changed paths** `Receiver_v2/patient_common.py`, `Receiver_v2/patient_gateway.py`, `Receiver_v2/README.md`, `Receiver_v2/VALIDATION.md`, `Receiver_v2/ZIGBEE_PROTOCOL.md`, `Receiver_v2/tests/test_gateway_sync.py`, `Receiver_v2/source-sha256.json`, `Sender_v2/patient_common.py`, `Sender_v2/patient_sender.py`, `Sender_v2/module1.py`, `Sender_v2/README.md`, `Sender_v2/VALIDATION.md`, `Sender_v2/ZIGBEE_PROTOCOL.md`, `Sender_v2/MODULE1.md`, `Sender_v2/tests/test_module1.py`, `Sender_v2/tests/test_patient_flow.py`, `Sender_v2/source-sha256.json`, `.gitignore`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** `Store._next_dir_seq` now remembers the highest change sequence ever issued in `sync_state['dir_high']` instead of deriving it only from `MAX(dir_seq)`/`MAX(seq)`, so removing a row cannot reuse or rewind the cursor. The Firebase service account was installed at `/home/module0/.config/immortals/gateway-service-account.json` (mode 0600) and `/home/module0/.config/immortals/firebase.json` points at it. `Store.history` accepts `latest`, orders newest first and returns one record with `more=false`; the gateway passes `latest` from `history_request`, and both protocol copies validate it. Module 1 now sends `history_request(limit=1, latest=True)` every 30 s for the patient in rotation and `Controller.project_history` keeps one newest `m1_history` row per patient, ignoring an older page that arrives late. `.gitignore` now ignores `**/*firebase-adminsdk*.json` so the downloaded key cannot be committed.
- **Why needed** The first cloud round trip exposed a real delivery gap: two staff corrections (TIRTHA to Tirthankar Dasgupta, Partha to Partha Pratim Chakrabarty) had been assigned change sequences 13 and 14, but a probe tombstone took 15 and was then removed by hand, so `MAX()` fell back to 14 and every later change reused a number Module 1 had already passed. The corrections never reached Module 1. The owner also asked that Module 1 show only the patient's latest cloud history rather than paging the whole history over the radio.
- **Why this decision** Persisting the high-water mark keeps the cursor strictly increasing across manual row removal, tombstone purges and restored databases, which is the one invariant the pull loop depends on; a separate table would duplicate the sequence. The live repair re-delivered the two missed profiles by resetting Module 1's `directory_cursor` to 0 once, rather than editing the gateway rows. For history, asking the gateway for the newest record is cheaper and bounded compared with paging oldest-first, and projecting a single row per patient keeps the device view to what the owner asked for while the cloud and gateway keep the full record. The sender only replaces a stored row when the incoming capture is not older, so a delayed page cannot roll the display back.
- **Validation** Local: `Receiver_v2` 17 tests, `Sender_v2` 53 tests with 4 skipped and `Module2_Tab` 61 tests, all exit 0; `run_checks.ps1 -Only gateway`, `-Only patient` and `-Only tab` each reported `passed`. `sync.py --push` verified 23 files to Module 1 and 14 to Module 0 and rewrote both manifests from the transfers. On the devices: with the service account installed the gateway reports `Connected to Firebase`; a probe registration reached Firestore; a Firestore `profile_edits` edit (`Cloud Probe` to `Cloud Probe Edited`) was adopted by the gateway and appeared in Module 1's directory while its registered copy kept `Cloud Probe`; deleting the Firestore document left a gateway tombstone and removed both Module 1 rows with tombstone revision 2; a gateway-side deletion removed the Firestore document and the Module 1 copy. The two missed corrections were re-delivered and now show in `m1_directory`. The deployed unit test for the latest-history projection passed on Module 1 and the deployed gateway test for the `latest` request passed on Module 0, and `Store.history(latest=True)` on the gateway database answered with exactly the one real `input` capture dated 2026-12-11. Firestore and the gateway hold the same 12 IDs, and Module 1 holds the same 12 patients with one `m1_history` row. Every probe row, tombstone and queued deletion was removed afterwards. `python -B tools/project/check_workspace.py` still reports the same 33 pre-existing `Immortals-dashboard/` and `IMMORTALS_*` rename links and nothing else; `git diff --check` is clean.
- **Known gaps and risks** The live history request path was proven by the deployed tests and a real-database answer, not by observing a fresh capture arrive over the radio, because the gateway holds a single clinical capture. Deletions made before this upgrade left no tombstone, so an absent patient is only reconciled if someone removes it by hand; the two sides currently match exactly. Module 1 still rotates through the directory, so a given patient's latest history refresh can take several minutes. A deleted patient's already-downloaded blobs stay on Module 1. No camera original exists yet.
- **Rollback and recovery** Revert the named files. The gateway keeps `dir_high` in `sync_state`, which older code ignores; older senders simply page history again. Module 1 databases that already hold several `m1_history` rows keep them until the next projection for that patient replaces them with the newest. The installed service account can be removed with `rm /home/module0/.config/immortals/gateway-service-account.json` and `firebase.json`, after which the gateway returns to the previous local-only behaviour.

## Whole patient history for authorized doctors and the super admin

- **Date, time and author** 2026-12-15 16:38:29 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request: "the doctor can not see the whole patient history; make it available to doctors and super admins; the doctor is authorized from the admin dashboard but still [cannot see it]".
- **Changed paths** `AMAR-Connect/` (standalone website checkout), committed as `532aa1f` and pushed to the renamed website origin (`github.com/tirthankardgen-cell/AMAR-Connect`, formerly `Immortals-dashboard`): `src/lib/staff.ts`, `src/server/{clinical,staff,http,administration}.ts`, the staff patients and media API routes, the patient directory and record pages, `src/components/{app-shell,staff-admin}.tsx`, `tests/staff.test.ts`, `README.md` and `docs/{PATIENT_HISTORY,STAFF_ACCESS,development}.md`. Also this central log and the dated access note in `docs/planning/AMAR_WEBSITE_ARCHITECTURE.md`.
- **What changed and why** The reported empty history came from site attribution, not from the grant itself. An all-visits grant wrote only explicitly listed visit IDs into `patient_scopes/{patient}/visits`; the receiver stores no site on gateway `sessions` or `readings`, so every gateway capture decoded to an unknown site and `visitPermission` rejected it. The doctor saw the profile and no visits. The website now attributes an unverified session to the patient's only authorized site (or the only all-visits grant site), keeping limited-grant visit and section checks. The super admin is accepted for any current unexpired grant, gets a **Patient directory** link and can read the whole granted record for oversight; PDF export still needs the grant's export permission. New grants select all sections and all visits by default, and the grant list labels whole versus limited scope.
- **Why this decision** The consent record already names the patient, site and grantee; the missing piece was site provenance for gateway records. Reusing the single authorized site needs no data migration and leaves limited grants scoped. Super-admin oversight stays limited to patients someone has authorized and is audited on every read.
- **Validation** On Windows with the website's bundled Node 26.13.1: `npm.cmd run typecheck`, `npm.cmd run lint`, `npm.cmd test` (27 tests, exit 0) and `npm.cmd run build` (Next.js 16.4.6, 20 pages) all passed. `git ls-remote` confirmed the new origin's `main` at `532aa1f7ab94edb40cbc33fe50ffc9cfa1b296de`. No live Firebase, production, staging, Pi or patient data was changed.
- **Known gaps and risks** Verification is local unit and build evidence, not a live clinical read. A patient with records across two sites and no verified per-visit mapping remains ambiguous for a doctor; the super admin can still open the record. Existing limited grants keep their scope until the administrator records a new grant. The super admin still needs a current grant before any clinical view exists.
- **Rollback and recovery** Revert website commit `532aa1f` and push; the previous website revision is `212b403`. No Firestore, Storage, grant or patient document is migrated by this change. The website origin renamed to `AMAR-Connect`; the existing remote still redirects.
- **Workspace check** `python -B tools/project/check_workspace.py` reported 8 components, 41 documents and 342 local links with the same 34 pre-existing errors caused by the in-flight `Immortals-dashboard/` to `AMAR-Connect/` rename and the earlier `IMMORTALS_*` document renames; none names a path added here. This change adds no local link.

## 2026-12-15 – Show the latest cloud history entry on the Module 2 patient profile

- **Date, time and author** 2026-12-15 16:47:11 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, after the owner clarified that the "Module 1 screen" is the Module 2 tab: Modules 1, 2 and 3 together form the single AMAR device, so the latest cloud history entry has to be visible there rather than only stored on Module 1.
- **Changed paths** `Module2_Tab/app.py`, `Module2_Tab/store.py`, `Module2_Tab/link.py`, `Module2_Tab/README.md`, `Module2_Tab/tests/test_tab.py`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** The patient profile now opens with **Latest cloud history** before the device's own encounters, which are relabelled **This device's encounters**. While a profile is open, the directory worker asks Module 1 for `history_remote` at most every five seconds and passes the answer to `Store.cache_remote_history`, which keeps one `remote_history` row per patient in the tab database. The store takes the newest item of the answer, refuses to replace a newer cached row with an older one, and ignores an empty answer. `Store.remote_history` returns that row with the Module 1 field names, and `App.remote_history_line` renders kind, capture time and a bounded text, test value or temperature detail. Leaving the page stops the requests.
- **Why needed** Module 1 already projects one newest cloud capture per patient, but nothing displayed it. The tab is the only screen on the device, so without this the user-visible requirement (show the patient's last cloud history, not the whole history) was unmet.
- **Why this decision** The tab reuses the existing `history_remote` op instead of adding a new radio message or a cloud client on the tab. A single-row table with a newest-wins guard matches Module 1's one-row projection and keeps the screen from ever listing a whole history, while a late older page cannot roll the display back. Reusing `date_text` avoids a second time formatter. The profile keeps its existing encounter list because those are the tab's own local visits and remain useful when the gateway is offline.
- **Validation** Local: `Module2_Tab` 62 tests pass (including the new `test_only_the_latest_cloud_history_entry_is_kept`), `python -B -m py_compile` succeeds for `app.py`, `store.py` and `link.py`, and `tools/project/run_checks.ps1 -Only tab` reports `passed`. Not validated on the device: `module2.local` did not resolve, `192.168.137.192` timed out on ping and port 22, and a scan of `192.168.137.0/24` found only Module 1 (`.88`) and Module 0 (`.202`), so the tab was powered off or off the hotspot. No source push, kiosk restart or screenshot was possible.
- **Known gaps and risks** The display needs a device session on the tab before it can be called verified. The tab's cached patient list still only adds rows, so a patient deleted upstream remains visible there until that caching question is decided separately. The line shows the kind, time and a short detail; there is no full-entry screen.
- **Rollback and recovery** Revert the named files. The `remote_history` table is created lazily and is unused by older code, so an older release simply ignores it. The earlier AMAR rename that is present in `app.py` and the tab README was left unstaged and is not part of this commit.

## Every registered patient opens for active clinical accounts

- **Date, time and author** 2026-12-15 17:16:07 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request after the deployed directory showed "No authorized patients yet": "all paitaints should be authoriesd; is it because the device is not add; then add this device and authorize the deive", then "after teh update push to github main".
- **Changed paths** `AMAR-Connect/` (standalone website checkout), committed as `9059271` and pushed to `github.com/tirthankardgen-cell/AMAR-Connect` (`main`): `src/lib/staff.ts`, `src/server/clinical.ts`, `src/components/{ui,patient-directory,public-site,staff-admin}.tsx`, `tests/staff.test.ts`, `README.md` and `docs/{STAFF_ACCESS,PATIENT_HISTORY,development}.md`. Also this central log and the later dated access note in `docs/planning/AMAR_WEBSITE_ARCHITECTURE.md`.
- **What changed and why** The directory paged `patient_grants`, so a site populated by the receiver without grant documents listed nothing. The record context also rejected a patient with no `patient_scopes` document, which the receiver does not write. The website now pages the `patients` collection, accepts a missing scope and falls back to the registration site, and treats an active doctor as authorized to every registered patient; the super admin already reviews any record. An explicit grant for a doctor narrows that patient's sections and visits and controls PDF export. Device registration is not a clinical-access gate; `devices` only assigns operators and reports sync state. The grant form and empty-state copy were updated accordingly.
- **Why this decision** The owner directed that all patients be visible. Requiring a per-patient grant could not be satisfied from the receiver side and left real device-registered patients invisible. Default clinical read with an optional narrowing grant preserves export control and the consent record while making care data reachable.
- **Validation** On Windows with the website's bundled Node 26.13.1: `npm.cmd run typecheck`, `npm.cmd test` (28 tests, exit 0), `npm.cmd run lint` and `npm.cmd run build` (Next.js 16.4.6, all routes) passed. `git ls-remote` confirmed `main` at `90592719e889b77bca2d96ca70d7e7646246ee6d`. No production Firebase credential was available locally (`STAFF_RECORDS_CREDENTIALS` unset, Vercel CLI token invalid), so the live directory and device list were not read; no Firestore, Storage, grant, scope or patient document was changed.
- **Known gaps and risks** Default-open clinical read is a deliberate pilot decision and exposes every registered patient to every active doctor; revisit before multi-tenant or external-clinician use. A doctor holding an obsolete limited grant sees less for that patient than a doctor with no grant; revoke it or record a whole-history grant. Export still needs a complete grant. The live deployment was not verified.
- **Rollback and recovery** Revert website commit `9059271` and push; the previous website revision is `532aa1f`. No Firestore, Storage, grant, scope or patient document is migrated by this change.
- **Encoding repair** The central log's earlier 16:47 entry contained one cp1252 byte (`0x97`) in place of an en dash, which made `check_workspace.py` fail while reading the file. It was replaced with a UTF-8 en dash; no entry text changed. The check now runs and reports the same pre-existing `Immortals-dashboard`/`IMMORTALS_*` errors, none naming a path added here.

## Module 2 audible feedback and buzzer tone plan

- **Date, time and author** 2026-12-15 17:56:19 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to plan distinct, understandable buzzer sounds for taps, errors, successes, completed records, connection and disconnection on the Module 2 tab, with no application change yet and the plan kept local.
- **Changed paths** `docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md` (new) and this log.
- **What changed** A design-only plan defines the hardware constraints, a rhythm-first tone vocabulary, an event-to-cue catalogue with the exact current hook sites, priority and suppression rules, the proposed `tones.py`/`Buzzer.play` shape, test coverage, a bench acceptance procedure and a six-phase rollout. It proposes ten Tier 1 cues (tap, saved, encounter complete, error, warning, link up, link lost, measurement, record start, record stop), an explicit send-for-sync cue, two optional cues (removed, station link) and a list of states that stay silent. No source file, kiosk file, configuration, test or Pi deployment was modified.
- **Why needed** The `Buzzer` driver only plays equal beeps and is wired only to the Tab Hardware page, so an operator receives no audible confirmation of a tap, a save, a finalised encounter, a failed action or a lost main-unit link. The master plan requires explicit recording and synchronization feedback, and the UI workflow requires a sound preference. The owner asked for every such state to have a different, understandable tone.
- **Why this decision** The buzzer type is still unidentified and an active part cannot change pitch, so all meaning is encoded in pulse count, pulse length and gaps, with pitch as an optional passive-buzzer enhancement; this keeps the scheme working with either part. A small named registry in a new module keeps policy out of the already large `app.py` and makes uniqueness, priority and cooldown unit-testable. The recording guard is the central constraint: the I2S microphones sit beside the buzzer, so taps are muted while audio records and only the error cue is allowed, with the start and stop cues played outside the capture window. Off/Minimal/Full instead of a volume control reflects that an active buzzer cannot be attenuated reliably. Reusing the link cues for the BLE station was preferred over a near-identical extra pair.
- **Validation** `python -B tools/project/check_workspace.py` read 8 components, 42 documents and 348 local links and returned exit 1 with 33 pre-existing errors, every one an `Immortals-dashboard`/`IMMORTALS_*` rename link; none names the new document. No code test was run because no code changed. The cue durations, priority and distinctness tables were checked by hand: all Tier 1 signatures differ, and the longest cue is 750 ms against the existing 5 s watchdog.
- **Known gaps and risks** The plan is unbuilt and unverified. The buzzer's active/passive type, current, polarity, clamp requirement and acoustic output are unknown, and the low-pitch error contour may not reproduce on the fitted part. The lgpio PWM entry point and a software-PWM fallback must be proven on the Zero. Every cue needs a blind listening test and a microphone-bleed test before enablement. New settings labels have no translations yet. The wiring guide's sentence that the tab does not drive GPIO17 is already stale and is listed for correction in Phase 1. The default `Full` preference is a recommendation, not an owner decision.
- **Rollback and recovery** Delete `docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md` and remove this entry's follow-up references. No application, configuration, patient or synchronization state is affected because nothing was implemented or deployed.

## Faster patient directory with edit and delete

- **Date, time and author** 2026-12-15 18:03:52 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request: "where are the edit, delete options for all the paitanits; enable all those as well", "it s taking very long time to load the list make it fast and streamline flow like shows forst paintnt thent he second if it is taking so much time to load and use skeleton insted of circular loader", then "after complition push to github main".
- **Changed paths** `AMAR-Connect/` (standalone website checkout), committed as `96fc05d` and corrected by `65a6969`, pushed to `github.com/tirthankardgen-cell/AMAR-Connect` (`main`): `src/server/{clinical,patients}.ts` (`patients.ts` new), `src/app/api/staff/patients/[id]/route.ts`, `src/app/dashboard/patients/[patientId]/page.tsx`, `src/components/{patient-admin,patient-detail,patient-directory}.tsx`, `src/app/globals.css`, `src/lib/patient-profile.ts`, `tests/patient-profile.test.ts`, `README.md` and `docs/{PATIENT_HISTORY,STAFF_ACCESS,development}.md`. Also this central log.
- **What changed** The directory now pages ten patients, loads every grant that can bind the signed-in account in one query, reads that page's `monitoring/latest` documents in parallel, and reads scope and visits only for a patient an explicit grant restricts; the fallback `readings` rescan was removed from the list. The client keeps appending pages as they arrive and the circular spinner was replaced by eight skeleton rows with a reduced-motion fallback. Every directory row has a pencil action and every record header has **Edit** and **Delete**. Edit corrects name, age, sex or mobile through `profileEdits()`, which compares the values the editor saw with the stored profile so a concurrent change returns 409 instead of overwriting, and writes one `profile_changes` event plus a `patient.edit` audit entry. Delete requires typing the patient ID, writes `patient.delete` to `staff_audit` first, then removes the patient's subcollections, scope and verified visits, grants, stored images and profile document. New `PATCH` and `DELETE` handlers were added to `/api/staff/patients/{id}`.
- **Why needed** The owner could not find edit or delete anywhere in the website, and the directory blocked on per-patient grant, scope, visit and latest queries before returning a page, so a cold request took over five seconds and then failed entirely after the first push.
- **Why this decision** One grant query plus a parallel latest read removes the per-patient fan-out without weakening an explicit limited grant, and a ten-patient page lets the first rows paint sooner. A skeleton keeps the layout stable while the first page arrives. The editor compares against the values it displayed so a silent concurrent overwrite is impossible, and deletion is audited before the destructive write because a failed audit after deletion would leave no trace. Both actions follow the current open-clinical-read direction (active doctor or super admin).
- **Validation** On Windows with the website's bundled Node 26.13.1: `npm.cmd run typecheck` and `npm.cmd run lint` passed, `npm.cmd test` passed 29 tests including the new `profileEdits` cases, and `npm.cmd run build` completed the Next.js 16.4.6 optimized build. After the first push the deployment returned 503 on `/api/staff/patients`; the cause was a `where('target','in',…)` query combined with `orderBy(FieldPath.documentId())`, which needs a composite index this project does not define, plus a new batched `getAll()` that could not be exercised locally. Commit `65a6969` dropped the extra `orderBy` and reads the latest captures with parallel `get()` calls.
- **Live verification (2026-12-15, deployed `65a6969`)** Signed in as Tirthankar Dasgupta (Doctor, site TINT): the directory listed 12 registered patients with a pencil action on every row and no spinner, the first page returned in 2011 ms and the second in 1677 ms (against 5585 ms then 503 before the fix). Record `IMM-20261203-408DF0F0-00002` (Arindam) showed **Edit** and **Delete**; the edit dialog opened prefilled (`Arindam`, `45`, `Male`, empty mobile) and an unchanged save closed with no error and no write; the delete dialog opened with **Delete permanently** disabled until the patient ID is typed and was closed without deleting. An invalid age of 999 returned `400 invalid` and a stale original age returned `409 conflict`, confirming the route, session, origin and concurrent-edit guards. No patient field, visit, image or grant was modified and nothing was deleted.
- **Known gaps and risks** Deletion is permanent and available to any active doctor; there is no restore, retention hold or soft delete, and reverting the code cannot restore deleted data. The directory no longer rescans `readings` for a patient without `monitoring/latest`, so such a patient shows "No measurement" in the list while the record page still shows saved captures. The single grant lookup uses Firestore's `in` filter, which caps the combined staff and site targets at 30. `DELETE` clears subcollections in bounded batches and is not transactional across the whole record. Live timings are single warmed measurements, not a benchmark, and the first page still needs about two seconds on a cold function.
- **Rollback and recovery** Revert website commits `65a6969` and `96fc05d` and push; the previous website revision is `9059271`. Firestore documents deleted through the new action are not restored by a code rollback and would need a backup or gateway replay.

## Named buzzer cues, volume and per-function sound settings on the Module 2 tab

- **Date, time and author** 2026-12-15 18:45:43 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to apply the audible-feedback plan: every planned tone, minimal output for routine cues, full output for success and error, plus volume and per-function enable/disable settings.
- **Changed paths** `Module2_Tab/tones.py` (new), `Module2_Tab/tests/test_tones.py` (new), `Module2_Tab/instruments.py`, `Module2_Tab/app.py`, `Module2_Tab/encounters.py`, `Module2_Tab/tests/test_hardware.py`, `Module2_Tab/tests/test_aim.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/README.md`, `docs/planning/MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/hardware/MODULE2_TAB_WIRING.md` and this log.
- **What changed** `tones.py` defines 12 named cues (tap, record start/stop, saved, encounter complete, measurement, send, warning, error, link up/lost, removal), each with a pulse rhythm, optional pitch, priority, cooldown, function group and full/minimal level. `Player` applies the master switch, the ten per-function switches, the volume choice, a global gap, cooldowns, priority-based interruption and the recording guard; it is injected with the buzzer, preferences, clock and audio state so its rules are testable without GTK or a Pi. `Aim` gained `supports_pwm`, `pwm` and `pwm_off`, with the existing watchdog still releasing the pin; `Buzzer.play` plays a cue asynchronously, interrupts a lower-priority cue, chops an active buzzer at 3 kHz for minimal output, uses a steady high for full output, and falls back to a steady tone when PWM fails; a PWM failure is remembered so later cues do not retry it on every pulse. `Buzzer.beep` keeps its previous single-shot-refusal behaviour. `app.py` creates the player, adds `App.tone` and `App.feedback_tick` (recording stop after the file is flushed, debounced main-unit and station link edges, a once-per-boot storage warning), and routes failures in `act`, scale commands, hardware tests, camera and audio errors to the error or warning cue. `encounters.py` tones taps, saved notes and transcripts, review saves, the finalised encounter, releases, deletion, photo capture, flash failure, recording start and stop, and blocks the save button while a start cue is pending. **App Settings** now has a master **Sound feedback** switch, a **Volume** choice and ten function checkboxes; **Tab Hardware** lists every cue by mnemonic for auditioning. `device.json` accepts `"buzzer_type": "passive"`. The README, plan status, implementation status and the stale GPIO17 sentence in the wiring guide were updated.
- **Why needed** The buzzer driver only produced equal beeps on the hardware test page, so a tap, save, completed record, failure or lost link had no audible confirmation. The owner asked for every planned cue to be applied, routine cues to stay quiet, success and error to be full, and settings for volume and per-function control; this implements that request rather than adding new scope.
- **Why this decision** Rhythm carries the meaning because the fitted part may be an active buzzer that cannot change pitch; pitch is used only when a passive part and PWM are available. Saves, completed encounters, sync releases and errors are the four full-output cues because they mark committed or failed work; every other cue uses the minimal level. Volume is PWM duty rather than a code-level attenuation because the GPIO has no analogue output: an active buzzer is chopped above hearing for quiet cues and held steady for full cues, while a passive buzzer is driven at its cue frequency with duty at or below 50 percent. The recording guard keeps taps, saves, warnings and measurements out of the microphone capture and leaves only the error cue available; the start cue plays before `arecord` is spawned after a 250 ms delay and the stop cue waits for `flushing` to clear. Group switches were chosen over an Off/Minimal/Full selector so the owner can disable taps while keeping failures audible.
- **Validation** Local on Windows with Python 3.11: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/project/run_checks.ps1 -Only tab` reported `Module 2 offline tab workflows passed` with 84 tests and exit 0, including the 14 new tone tests, 18 hardware tests and 13 aiming tests; `python -B -m py_compile` passed for `app.py`, `encounters.py`, `instruments.py` and `tones.py`. An earlier full `unittest discover` run had one failure in `test_tab.ScaleStationTests` because another session's in-flight `measurement_text` change returned `-` where that test then expected an em dash; that test was corrected by the other work before the final run, which passed. `python -B tools/project/check_workspace.py` read 8 components, 42 documents and 350 local links and returned exit 1 with the same 33 pre-existing `Immortals-dashboard`/`IMMORTALS_*` rename errors, none naming a path changed here. The Pi was not reachable for this session. An earlier bench run on 15 December at 12:50 had already passed the one-beep GPIO17 test on release `f9a48c4`, so the pin, BC547 switch and fitted buzzer are known to sound; the new named cues, PWM volume, acoustic distinctness and microphone bleed were not tested.
- **Known gaps and risks** The implementation is **Implemented but not fully verified**. The bench run on 15 December proved that a steady GPIO17 beep sounds, but it did not identify the fitted part's active/passive type, polarity, current or clamp, and it did not audition the new cue table. lgpio's `tx_pwm` behaviour on GPIO17, the 3 kHz chopping of an active buzzer, the duty values and the passive-buzzer frequencies all need bench measurement, as do the cue rhythms and microphone bleed. The new settings and cue labels have no translations yet and fall back to English. Priority and cooldown tuning, the 250 ms start delay, and the storage warning threshold are local choices, not measured on the device. The alarm is not a substitute for any visual state, and no patient data, schema or synchronization path changed.
- **Rollback and recovery** Revert the named files and delete `Module2_Tab/tones.py` and `Module2_Tab/tests/test_tones.py`. Older code ignores the `sound`, `sound_volume` and `sound_functions` preference keys and the `buzzer_type` configuration key, so no stored record needs migration. `Aim` returns to on/off-only behaviour and `Buzzer.beep` is unchanged; no patient, session or cloud state is affected.

## 2026-12-15 - Stabilize the Module 1 access point and deploy the current tab release

- **Date, time and author** 2026-12-15 23:14:20 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, recording device work done earlier today after the owner reported that the tab kept disconnecting and rebooting and that the current tab update had to be deployed.
- **Changed paths** `Sender_v2/module1_ap.py` (access-point power save, client inactivity timeout and a DHCP reservation for the tab), this log, and device-side configuration with no repository file: the installed AP helper, the tab's NetworkManager profile and global Wi-Fi power-save setting, persistent journald on the tab, and the release tree `/home/pi/.local/share/amar-tab-releases/16722a4bd4ff6f8aea21`. The installed helper keeps its existing `/usr/local/libexec/immortals-module1-ap.py` name; the repository copy's AMAR path rename stays with the wider uncommitted rename work.
- **What changed** The AP helper now runs `iw dev imm-ap0 set power_save off` after the interface comes up, writes `ap_max_inactivity=3600` into the wpa_supplicant configuration, and gives `dnsmasq` a fixed `--dhcp-host=88:a2:9e:d1:47:f8,10.73.1.25,module2` reservation. The installed helper was replaced and the AP service restarted. On the tab, the `Immortals-Module1` Wi-Fi profile was set to `wifi.powersave 2` (disabled) with `autoconnect-priority 100` and `autoconnect-retries 0`, a global `wifi.powersave=2` was written to NetworkManager, and journald was made persistent. The tab release was built from the current tree with the `sync.py` file rules (76 files, 541,163 bytes, manifest SHA-256 `b951158ff9f7944481fddc8562957abcca70dac354d086b2ff83a4f73a1d5d43`), relayed through Module 1 because the tab is only reachable on the AP, and extracted into a new release directory. The cut-over stopped `lightdm`, copied the existing SQLite data and configuration to `~/.local/share/amar-tab` and `~/.config/amar-tab`, pointed `~/Desktop/AMAR_Tab` at the new release, installed `/usr/share/wayland-sessions/amar-tab.desktop`, set `user-session` and `autologin-session` to `amar-tab` while keeping the `pi` autologin user, and started `lightdm`.
- **Why needed** The tab associated, carried traffic and then dropped or rebooted at random, which interrupted the sync chain and prevented a reliable deployment. The access point shared one radio with the development station and left power save enabled, and the stock DHCP lease could move the tab's address.
- **Why this decision** Power save is disabled on both ends because the drop appeared as a silent radio sleep rather than a credential or range failure. The inactivity timeout and reservation keep the tab's documented address stable across restarts without static configuration on the tab. The release cut-over was scripted and ran the session/seat steps directly instead of running `install_kiosk.py` wholesale, because that installer also rewrites boot configuration and could duplicate entries; the old release, data and the `amar-tab-deploy-20261213T040504` backup of `lightdm.conf` and the session file were kept for rollback.
- **Validation** The tab's payload passed `sha256sum -c` for all 76 files, the kiosk started from the new release (`labwc -C /home/pi/Desktop/AMAR_Tab/kiosk`, `app.py`) and a 1024 × 600 screenshot showed the AMAR home screen with the Pi 5 link connected and cloud confirmed. Module 1 logged the tab reconnecting at 18:42:23 after a 53 s Wi-Fi drop, and the lease showed `10.73.1.25` for `module2`. A live probe registration sent to Module 1 reached the gateway at `dir_seq` 25 and Firestore (12 documents including the probe), and the Module 1 directory reached the tab, so the Module 1 → gateway and Module 1 → tab legs carried the new record. The first cut-over did not start the session because the release parent directory was root-owned with mode 700; `chown -R pi:pi /home/pi/.local/share/amar-tab-releases` corrected it and the session then started.
- **Known gaps and risks** The tab hard-reset once during the cut-over (its clock restarted around 04:05 tab time, about two days fourteen hours behind Module 1 because the Zero has no RTC), so under-voltage or a power-path fault cannot be excluded; a reset also clears the `throttled` flags that would identify it. Stability was not observed for more than about fifteen minutes, and the 53 s drop shows the link can still be interrupted. The release already carries the **Body temperature** label, Fahrenheit conversion and directory pruning; the automatic-capture change was written after the release and is not on the tab. No device screenshot or bench run confirms the Fahrenheit screen or the pruning on the tab. No camera original exists, so the image chain remains transport-only evidence.
- **Rollback and recovery** Point `~/Desktop/AMAR_Tab` back at the previous verified release and restart `lightdm`; restore `lightdm.conf` and the session file from `/var/backups/amar-tab-deploy-20261213T040504/` if the session itself fails. The AP changes are additive lines in the helper and can be removed by reinstalling the previous helper and restarting the AP unit; the DHCP reservation only pins a previously observed address. No patient, session or cloud record was changed by the deployment.

## 2026-12-15 - Show body temperature in Fahrenheit and record stable readings automatically

- **Date, time and author** 2026-12-15 23:14:20 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request: "it name chnage to body temperature and add auto record to all the sensors when the value gets stable then record it automatically still keep the manual record button as well", following the earlier request that the tab show body temperature in Fahrenheit instead of infrared temperature.
- **Changed paths** `Module2_Tab/instruments.py`, `Module2_Tab/encounters.py`, `Module2_Tab/store.py`, `Module2_Tab/link.py`, `Module2_Tab/tests/test_tab.py`, all 23 `Module2_Tab/locales/*.json`, `Module2_Tab/README.md`, `Receiver_v2/dashboard.html`, `Sender_v2/README.md`, `docs/hardware/MODULE2_TAB_WIRING.md`, `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. The AMAR Connect checkout carries its own matching change and log entry.
- **What changed** The MLX90614 test and its card are now titled **Body temperature**; the tab guide, the Module 0 dashboard card and the recorded-values table, and AMAR Connect's sensor, field, capture and vitals labels all show `object_c` in Fahrenheit. `instruments.celsius_to_fahrenheit`, `display_unit` and `measurement_text` convert only for display. Each guided measurement page now calls `unrecorded_reading` on every refresh and stores the first stable reading automatically with a confirmation and the saved cue, then keeps the guide open: **Save Reading** finishes the measurement, **Retake** re-arms capture, and one latch prevents a second store on later refreshes. Separately, `Store.prune()` and `Workers.sweep` remove cached patients that are absent from Module 1's complete `patients` page, keeping `draft-*` rows and patients still referenced by a session.
- **Why needed** The owner wants the operator-facing name to be body temperature, and wants vitals recorded without a tap when a reading stabilises while keeping manual control. The pruning closes the last gap in the deletion path: a patient deleted upstream had stayed in the tab's cached directory.
- **Why this decision** Celsius stays on the wire, in SQLite, in the gateway database, in Firestore and in `object_c`; only display strings convert, so no migration or protocol version changes and no stored value is reinterpreted. Automatic capture uses a per-page latch because `Guide.latest` changes on every refresh once stable: without the latch the page would store a new event continuously. The guide stays open so the operator sees the value and can still finish with Save Reading or Retake, and Retake clears the latch to allow one new automatic capture. The sweep prunes only after a complete page pass, so a partial page cannot delete a cached patient.
- **Validation** In `Module2_Tab`: `python -B -m unittest discover -s tests -p "test_*.py"` passed 85 tests, including the new `test_each_stable_reading_is_recorded_once` and `test_directory_sweep_drops_patients_removed_on_the_main_unit`, and `python -B -m py_compile` passed for `app.py`, `encounters.py` and `instruments.py`. In `AMAR-Connect` with Node 26.13.0 fetched through `npm exec --package node@26`: `npm run typecheck` and `npm run lint` passed, and `node --test "tests/*.test.ts"` passed 30 tests, including the new `body temperature is shown in Fahrenheit while captures keep Celsius` test. `python -B tools/project/check_workspace.py` read 8 components and 42 documents and returned exit 1 with the same 33 pre-existing `Immortals-dashboard`/`IMMORTALS_*` rename-link errors; none names a path newly changed here.
- **Known gaps and risks** The automatic-capture change and the Module 0 dashboard and website changes are not deployed. The tab release already carries the Body temperature label, Fahrenheit conversion and directory pruning (built at 18:38, payload SHA-256 `b951158f…`), but no device screenshot or bench run confirms the Fahrenheit screen or the pruning; the tab needs a new release for automatic capture and the `Body-temperature sensor unavailable` wording. No browser or production data check was made for the website change. The title change is a dated owner display decision recorded in the master plan and the UI workflow specification; the measurement is still an infrared surface reading and no clinical validation supports a core-temperature claim. The Master's earlier "infrared surface temperature" label requirement remains the default interpretation requirement, with the dated display exception appended. The first local build attempts failed while compiling Tailwind CSS with `require() of ES Module node_modules/magic-string/dist/index.mjs is not supported` under the default Node 20.16.0 and under `npm exec --package node@26`; the cause was the `node` resolved from `PATH` for the CSS child process, which was still 20.16.0. Prepending the Node 26.13.0 binary directory to `PATH` and then running `node node_modules/next/dist/bin/next build` completed the optimized Next.js 16.4.6 build.
- **Rollback and recovery** Revert the named files. The wire format, database schema and stored `object_c` values are unchanged, so no data migration or replay is needed; the previous display strings return with the code. Removing the sweep restores the previous cache behaviour, where a patient deleted upstream could remain visible on the tab until its cache was cleared.

## 2026-12-15 - Correct the local build check

- **Date, time and author** 2026-12-15 23:14:20 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, correcting the build statement above after resolving the failure.
- **Changed paths** This log only; no code or configuration changed for this correction.
- **Correction** The previous entry said the AMAR Connect build could not be re-run because of `require() of ES Module node_modules/magic-string/dist/index.mjs is not supported`. That diagnosis was wrong. The default `node` on this laptop is 20.16.0, and Next passes CSS work to a child process that resolves `node` from `PATH`; `npm exec --package node@26` changes the parent process but not that lookup. Prepending the Node 26.13.0 binary directory to `PATH` before `node node_modules/next/dist/bin/next build` produced the complete optimized Next.js 16.4.6 build. This is an environment selection issue, not a dependency or application fault, and the earlier statement that the dependency state changed is withdrawn.

## Module 2 English screen capture set for every kiosk page

- **Date, time and author** 2026-12-15 23:10:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request: "create a folder save ss of all the screens of the kiosko the app of module 2 in english all the screens from home to settings paiatnt list record all the pages".
- **Changed paths** `tools/project/capture_module2_screens.py` (new), `tools/project/README.md`, `.gitignore` (dated exception for the new set), `artifacts/screenshots/module2/2026-12-15/` (new: 51 PNGs and `README.md`) and this log.
- **What changed** A new tool drives the real GTK client through the whole Module 2 workflow with an isolated temporary database and one fictional patient, asserts the window is 1024 x 600 before each save, and writes one PNG per screen plus a `-scrolled` PNG for every page that continues below the fold. It supports `--capture grim` (the tab's own compositor), `--capture import` (ImageMagick) and `--capture pixbuf` (X11 root window, the default). The capture set covers startup, home, patient directory, registration, photo step, both keyboards, consent, checklist, the delete, leave, record-again and aim-light dialogs, the ECG gate and every measurement guide, notes, media, camera, conversation, transcript correction, AI review, recovery, review, saved, queue, patient records, profile, edit, encounter history, device status, the weight and height station offline and live, tab hardware, app settings and the interface language picker, all in English. The folder README indexes every file and states the method and its limits.
- **Why needed** The owner asked for a folder containing screenshots of all screens of the Module 2 kiosk app in English. The existing sets were incomplete and older: 2026-12-11 predates the AMAR rename and the sound settings, and 2026-12-12 holds only one home screen.
- **Why this decision** `module2.local` did not resolve, `192.168.137.192` did not answer on the laptop hotspot and the laptop is on a different LAN (192.168.0.217), so `grim` on the live panel was impossible. Rendering the current source under Xvfb in the Ubuntu 24.04 WSL distribution keeps the real GTK widgets, CSS, bundled Manrope and Lucide assets and the panel's exact 1024 x 600 geometry while remaining honest about the difference, which the folder README records. A committed tool rather than a throwaway one-off script lets the same set be regenerated later, including on the tab itself with `--capture grim`. The temporary database keeps site data and patient identity out of the captures.
- **Validation** In WSL2 as root: `apt-get install python3-gi gir1.2-gtk-3.0 gir1.2-gdkpixbuf-2.0 python3-gi-cairo python3-cairo librsvg2-common xvfb x11-utils imagemagick fonts-noto-core`; `Xvfb :99 -screen 0 1024x600x24`; `DISPLAY=:99 GDK_BACKEND=x11 python3 -B tools/project/capture_module2_screens.py --out artifacts/screenshots/module2/2026-12-15` captured all 51 screens and exited 0. The run asserts `app.window.get_size() == (1024, 600)` for every capture and asserts the expected screen after each major step. The first run failed the measurement-guide placement diagrams with `TypeError: Couldn't find foreign struct converter for 'cairo.Context'`; installing `python3-gi-cairo` fixed it and the guides were re-captured. The PNGs were inspected: home, startup, checklist dialog, settings, device status, tab hardware, language picker, review, saved, weight station live and the patient pages render in the AMAR palette with the expected copy. `python -B -m py_compile tools/project/capture_module2_screens.py` passed. `python -B tools/project/check_workspace.py` reported the same pre-existing `Immortals-dashboard`/`IMMORTALS_*` rename errors, none naming a path added here.
- **Known gaps and risks** The set is a laptop render, not a capture of the physical panel: it does not verify touch, the display rotation, the Pi 5 link, audio capture, the camera, the sensors or the buzzer, and hardware rows read unavailable because the host has none. Font hinting and the Xvfb scrollbar-less drawing may differ slightly from labwc. No Pi, gateway, cloud or site database was touched, so the tab's own screen set should be re-captured with `--capture grim` the next time the panel is powered. The tool is not part of `run_checks.ps1` and needs GTK, so it is not a Windows check.
- **Rollback and recovery** Delete `artifacts/screenshots/module2/2026-12-15/`, `tools/project/capture_module2_screens.py`, the new row and paragraph in `tools/project/README.md`, the four `2026-12-15` exception lines in `.gitignore` and this entry. No application source, configuration, database, patient record or deployment state is affected.

## 2026-12-16 - Redesign the Module 2 home screen and startup splash

- **Date, time and author** 2026-12-16 00:38:51 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to rebuild the tab home screen to match `AMAR Screening Kiosk Dashboard.png` and the startup screen to match `AMAR⁺ Medical Loading Screen.png`, with a minimum five-second splash.
- **Changed paths** `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/tests/kiosk_flow.py`, `tools/project/capture_module2_screens.py`, new `Module2_Tab/icons/{globe,monitor,map-pin,cloud,calendar,clock,chevron-down,gear,folder-user}.svg`, `Module2_Tab/README.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `.gitignore`, `artifacts/screenshots/module2/2026-12-16/` (new: 49 PNGs and `README.md`) and this log.
- **What changed** The taskbar keeps the existing AMAR logo and name and now carries a globe language popover listing all 23 languages, live **Main unit**, **GPS** and **Cloud** items and a far-right gear that opens the existing **Device & Settings** screen. The separate BLE/Zigbee/Tab/Main technical strip was removed; those readings stay on Device Status. Home now shows `AMAR · SCREENING KIOSK`, a time-of-day greeting, "Ready to begin a patient screening." and the device-local date and time on the right, then exactly two large cards: a teal **Start Screening** (clipboard icon, resumes an open encounter rather than starting a parallel one) and a white **Patient Records** (folder-person icon). The footer is a **Saved locally** button that opens the existing queue and shows the live pending count, and never claims cloud delivery. The splash reuses `icons/amar-logo.png` (which already contains the wordmark, tagline and ECG line) at 520 px wide with translated "Connecting to the main unit…" and "Preparing local records" lines; the taskbar, context bar, keyboard and action bar are hidden for its whole duration. `STARTUP_MIN_SECONDS = 5.0`, `App._startup_began` is a monotonic stamp, `after_start` marks initialization ready at 1.6 s, and a 100 ms `startup_gate` leaves only when initialization is ready **and** five seconds have elapsed, so a timer expiry cannot advance past unfinished startup. `App.apply_language` re-renders the current screen, and `refresh_header_status` derives GPS as Available/Waiting/Unavailable from the main unit's `gps.status` and Cloud as Online only when the main unit is connected and the radio reports a healthy, non-connecting state.
- **Why needed** The owner supplied both reference images and asked for the actual kiosk source to match them, with a real minimum splash rather than a decorative delay; the old home had three tiles, a text-only language list in App Settings, a technical strip and a header clock.
- **Why this decision** The official logo asset already contains the tagline and ECG line, so the splash reuses it instead of recreating branding. The splash is part of the existing `page_startup` and lifecycle rather than a second window, which keeps one GTK loop, the existing error and recovery routing and the existing tone/link bookkeeping. Initialization readiness is tracked separately from the timer so the five seconds are a floor, not a deadline. Device & Settings moved to the gear because the reference has two primary actions and the existing screen already covers health, preferences and language. The footer shows local persistence and the queue count because the tab is offline-first and must not imply cloud sync.
- **Validation** `python -B -m py_compile Module2_Tab/app.py Module2_Tab/widgets.py` passed. Under WSL2 Ubuntu 24.04 with `Xvfb :99 -screen 0 1024x600x24` and `GDK_BACKEND=x11`, `Module2_Tab/tests/kiosk_flow.py` passed end to end: the splash was still on screen at 1.9 s, a forced incomplete initialization stayed on the splash past five seconds, and the app reached home only after readiness was restored; the full workflow, 23 languages, native keyboards, glyphs and the persistent theme still passed, with the header statuses replacing the removed `app.strip` assertions. `tools/project/capture_module2_screens.py --capture pixbuf` wrote 49 PNGs to `artifacts/screenshots/module2/2026-12-16/`; `startup.png` and `home.png` were inspected against both references. `python -B tools/project/check_workspace.py` returned the same 33 pre-existing `Immortals-dashboard`/`IMMORTALS_*` rename-link errors, none naming a path changed here.
- **Known gaps and risks** The redesign is **Implemented but not fully verified**: it is an offscreen 1024 × 600 render, not the physical panel, so touch, the 180° rotation, the Pi 5 link, GPS hardware and cloud state were not exercised. The new labels ("Saved locally", "Nothing pending sync", the greeting, the card captions, "Check Again" and the hardware page copy) have no translations yet and fall back to English, like the earlier cue labels. The header ellipsizes its status labels if a language ever exceeds the bar. No patient data, schema, sync path or stored preference was changed.
- **Rollback and recovery** Revert `Module2_Tab/app.py`, `widgets.py`, the test and capture-tool changes and delete the nine new icons, the `2026-12-16` capture folder and its `.gitignore` exception lines. Stored preferences and records are unchanged; the previous home and splash return with the code.

## 2026-12-16 - Redesign the Module 2 Tab Hardware page as a diagnostics dashboard

- **Date, time and author** 2026-12-16 00:38:51 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to rebuild the Tab Hardware page to match `Tab Hardware Diagnostics Dashboard.png` without replacing working hardware integration.
- **Changed paths** `Module2_Tab/app.py` (`page_hardware`), `Module2_Tab/instruments.py` (`Hardware.probe`, `probe_signal`, `probed_at`), `Module2_Tab/encounters.py` (camera consent label wrap), `Module2_Tab/widgets.py` (dashboard classes), new `Module2_Tab/icons/{volume-2,volume-x,play,layers,flask,target}.svg`, `Module2_Tab/tests/kiosk_flow.py`, `tools/project/capture_module2_screens.py`, `Module2_Tab/README.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed** The plain status list became five cards — Camera, Microphone, Buzzer, Aiming Light, Body Temperature — each with a Lucide outline icon, name and a readable status pill (teal for detected/ready, pale red for a confirmed missing device, pale amber for unavailable or still checking), so status never depends on colour alone. **Check Again** sets a new `Hardware.probe_signal` that makes the existing poll thread run the same detection it runs every fifteen cycles, and records `probed_at`; the chip shows "Checking…" then "Last checked: HH:MM". `page_hardware` still reads `camera_present()`, `hw.local['mic']`, `buzzer.ready`, `aim.ready/is_on` and the MLX90614 reading, so nothing is simulated. Two Quick Test panels keep the existing handlers: **Microphone Test** with **Run Test** (two-second `media.mic_test()` sample, peak/RMS per channel and the resolved ALSA device) and **Body Temperature Test** with **Measure** (aim light on, five-second wait, MLX90614 reading, beam released). **Test Camera** and **Aim Light 3 Seconds** moved into the page header with their confirmations, the full cue list stays under a collapsed **Feedback tones** expander, and the action bar keeps **Back** left with **Silence Buzzer**, **Beep Once** and **Beep Twice** right. Buttons disable while a test runs.
- **Why needed** The page listed raw strings, hid the aim-light and camera tests in the content flow and gave an installer no grouped view of which peripherals were actually present; the owner asked for the reference's cards, quick tests and action bar while keeping every existing control.
- **Why this decision** Detection stays in `Hardware`, so the cards and the periodic monitor read one source and cannot disagree; `probe()` was extracted from `poll()` rather than duplicated so Check Again runs exactly the documented detection. The status pill carries text as well as colour for readability and colour-vision safety, and unavailable states stay amber instead of red because an unverified device is not a failed one. The layout was measured at the real 1024 × 600 kiosk size and trimmed until it fits without scrolling in the default theme; the tone audition list is collapsed because it is an installer-only extra that the reference does not show.
- **Validation** `python -B -m py_compile` passed for `app.py`, `widgets.py`, `instruments.py`, `encounters.py` and `tools/project/capture_module2_screens.py`. `run_checks.ps1 -Only tab` passed all 85 tests including the hardware, aim and tone suites. Under WSL2 `Xvfb` at 1024 × 600, `Module2_Tab/tests/kiosk_flow.py` passed end to end with the new selectors: it opens Tab Hardware, clicks **Run Test**, **Measure**, **Check Again**, **Beep Once**, **Beep Twice** and **Silence Buzzer**, opens the aim-light confirmation and then leaves through **Back** to Device & Settings. `capture_module2_screens.py --capture pixbuf` wrote `tab-hardware.png`; the page now fits the 473 px content viewport exactly (`upper == page_size`), so it no longer needs a `-scrolled` companion, and the PNG was compared against the reference. The mic test reported its real `arecord` failure on this host and the sensor/GPIO rows read "Unavailable", which is the honest state.
- **Known gaps and risks** **Implemented but not fully verified**: no camera, microphone card, GPIO buzzer, aiming laser or MLX90614 exists on the render host, so the tests exercised error and unavailable paths only. The new copy has no translations yet. `Hardware.probe()` still runs `arecord -l` and `rpicam-hello` from the poll thread, so Check Again reports the link state rather than opening the camera. The two header utilities and the collapsed tone list are additions beyond the reference image.
- **Rollback and recovery** Revert the named files and delete the six new icons; `probe()` can stay unused if `poll()` is restored, and `probe_signal`/`probed_at` are additive attributes. No hardware driver, stored record, schema or sync path changed.

## 2026-12-16 - Fit the kiosk shell at larger text and long translations

- **Date, time and author** 2026-12-16 00:38:51 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, found while validating the redesigned pages at 1024 × 600.
- **Changed paths** `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/encounters.py`, `Module2_Tab/tests/kiosk_flow.py`.
- **What changed** The header uses 10 px spacing and 14 px side padding, and its status labels ellipsize, so the natural taskbar width stays at 1018 px with the "Larger" text setting instead of forcing the window to 1074 px. The footer measures itself after the page is built: with the "Larger" setting, or when its minimum width exceeds the screen, it gains a `compact-footer` class (17 px labels at larger text, 15 px otherwise, 6 px button padding, 4 px spacing) instead of pushing the window wider. `fit_window()` returns the fullscreen window to the display size once the layout allows it. The camera consent checkbox label wraps so long Malayalam/Tamil strings cannot widen the window, and the footer no longer bolds its button labels, which had added roughly 6 percent to their width.
- **Why needed** `kiosk_flow` failed at the camera consent screen with the window at 1048-1150 px in Malayalam and Tamil at the "Larger" setting: GTK grows a fullscreen window past the screen when a child's minimum width exceeds it, which would clip the right-hand action bar on the physical panel.
- **Why this decision** Ellipsizing header labels and compacting footer type only when needed keeps the normal Light/Standard layout identical to the reference while guaranteeing that 1024 × 600 remains the minimum at the accessibility size and in the widest scripts. Wrapping the consent label is the correct treatment for a sentence that long, and dropping the bold weight restores the earlier footer width.
- **Validation** Under WSL2 `Xvfb` at 1024 × 600, `Module2_Tab/tests/kiosk_flow.py` passed all 23 languages at "Larger" and Dark, with `app.window.get_size() == (1024, 600)` asserted before every capture; the earlier failures at 1056, 1048, 1150, 1039 and 1035 px were each traced to a specific minimum width and are gone. `run_checks.ps1 -Only tab` passed 85 tests.
- **Known gaps and risks** Compaction is decided from the text-size preference plus one width measurement, not from a full text-metrics pass, so an unusual translation could still ellipsize a header label; the footer type is smaller at "Larger" (17 px) than the rest of the page. Nothing was verified on the panel.
- **Rollback and recovery** Revert the four files; no stored data or preference is affected.

## 2026-12-16 - Capture every Module 2 screen after the redesign

- **Date, time and author** 2026-12-16 00:38:51 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, following the two redesigns above.
- **Changed paths** `artifacts/screenshots/module2/2026-12-16/` (new: 49 PNGs and `README.md`), `.gitignore` (dated exception for the new set) and this log.
- **What changed** Re-ran `tools/project/capture_module2_screens.py --capture pixbuf` against the redesigned source and wrote a fresh 49-screen English set alongside the 15 December one, covering the splash, home before and after a visit, the full patient workflow, Tab Hardware, Device & Settings and the language picker, with `-scrolled` captures where a page still continues below the fold.
- **Why needed** The 15 December set predates the home, splash, taskbar and Tab Hardware changes, so it no longer represents the app.
- **Why this decision** The capture driver already asserts 1024 × 600 and drives the real GTK widgets with an isolated fictional database, so re-running it gives comparable shots without touching site data. The folder README records that this is an offscreen render.
- **Validation** The run asserted 1024 × 600 before every save and exited 0 after writing 49 PNGs; `startup.png`, `home.png`, `home-after-visit.png`, `tab-hardware.png`, `device-status.png` and `settings.png` were inspected.
- **Known gaps and risks** Offscreen only; hardware rows read unavailable because the host has none, and touch, rotation, the Pi 5 link and the sensors remain unverified. The set must be re-captured with `--capture grim` on the tab before it can be shown as device evidence.
- **Rollback and recovery** Delete the `2026-12-16` folder and its four `.gitignore` exception lines. No application state is affected.

## 2026-12-16 - Follow-up: put the splash on a white ground

- **Date, time and author** 2026-12-16 01:04:22 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, found while comparing the rendered splash with `AMAR⁺ Medical Loading Screen.png`.
- **Changed paths** `Module2_Tab/widgets.py` (`.splash-window` background and the `.splash-status`/`.splash-detail` sizes), `artifacts/screenshots/module2/2026-12-16/startup.png` and this entry.
- **What changed** The splash ground is now `#ffffff` instead of `#f7fbfb`, and the two status lines grew to 1.5 em bold and 1.15 em. Follow-up to "Redesign the Module 2 home screen and startup splash" above.
- **Why needed** `icons/amar-logo.png` carries an opaque near-white rectangle, so on the light teal ground it showed as a visible box around the logo, which the reference does not have. The reference status lines are also noticeably larger than the first cut.
- **Why this decision** Changing the splash ground removes the box without editing the supplied brand asset or introducing a new dependency; matching the ground to the logo keeps one asset in use and the splash reversible. Only the splash window takes the white ground, so the rest of the app keeps its existing surface colour.
- **Validation** `python -B -m py_compile Module2_Tab/app.py Module2_Tab/widgets.py Module2_Tab/instruments.py` passed. Re-rendered only the splash under WSL2 `Xvfb :99 -screen 0 1024x600x24` with `GDK_BACKEND=x11` and replaced `startup.png`; the logo box is gone and the type matches the reference proportions. `Module2_Tab/tests/kiosk_flow.py` passed end to end again after the change, including the five-second splash floor and the delayed-initialization hold.
- **Known gaps and risks** Offscreen render only; the panel was not powered. The logo remains an opaque PNG, so it is correct on the white splash but must keep a white ground if it is ever reused elsewhere.
- **Rollback and recovery** Revert the two CSS rules in `Module2_Tab/widgets.py` and re-run the capture tool; no stored data or preference is affected.

## 2026-12-16 - Organize AMAR workspace files, finish canonical links and publish both repositories

- **Date, time and author** 2026-12-16 20:48:46 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to organize the complete workspace and publish both the AMAR and AMAR-Connect `main` branches.
- **Changed paths** Moved root files into `docs/`: `AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md` -> `docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md`; `MAIN CASE.stl`, `RING.stl` and `case3.gcode` -> `docs/hardware/cad/`; the supplied UI reference renders `AMAR Screening Kiosk Dashboard.png`, `AMAR⁺ Medical Loading Screen.png` and `Tab Hardware Diagnostics Dashboard.png` -> `docs/planning/ui/`. Added `docs/development/organization/2026-12-16-moves.json`; removed the superseded root STL exports `MAIN CASE(LOAD CELL).stl` and `CASE RING(LOAD CELL).stl`. Updated `.gitmodules` (`Website` path `AMAR-Connect`, URL `https://github.com/tirthankardgen-cell/AMAR-Connect.git`), removed the stale `Immortals-dashboard` gitlink and registered `AMAR-Connect` at `e8e7d2957a3dacb33ed776142cc9f1d4491a6123`. Updated active navigation and checks: `AGENTS.md`, `README.md`, `docs/README.md`, `docs/architecture/README.md`, `docs/development/PROJECT_STRUCTURE.md`, `docs/hardware/{README.md,MODULE1_MAIN_WIRING.md,bom/Inventory.md}`, `docs/planning/{AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md,AMAR_MASTER_PROJECT_DOCUMENT_v2.md,AMAR_WEBSITE_ARCHITECTURE.md,IMPLEMENTATION_STATUS.md}`, `docs/research/patents/README.md`, `Receiver_v2/README.md`, `archive/references/legacy-project-report-2025/README.md`, `tools/project/{README.md,build_wiring_pdf.py,check_workspace.py,run_checks.ps1}` and repaired six historical link targets in `docs/development/development.md` from `../../Immortals-dashboard/docs/development.md` to `../../AMAR-Connect/docs/development.md`. This commit also publishes the previously uncommitted 15-16 December work and its log entries: `Module2_Tab/{app.py,widgets.py,instruments.py,encounters.py,README.md,tests/kiosk_flow.py}`, 18 new `Module2_Tab/icons/*.svg`, `tools/project/capture_module2_screens.py`, `.gitignore`, `artifacts/screenshots/module2/2026-12-15/` and `2026-12-16/`, the UI workflow/status updates, `Sender_v2/{main.py,module1_ap.py,amar-module1.service,amar-module1-ap.service}` (body-temperature dashboard, AMAR lock name and source unit/config path renames), `Module3_Scale/firmware/AMARScale/{AMARScale.ino,ScaleNet.cpp,ScaleNet.h,ScaleSensors.h}`, `Module3_Scale/{README.md,tests/check_station.py}` (stored static fallback IP after a 15 s DHCP grace period, `IP <a.b.c.d>` command, AMAR HX711 macro and tab path updates), `Module2_Camera/README.md` (AMAR tab config/backup paths), `Receiver_v2/tests/test_gateway_sync.py` (relative future staff-edit timestamp), and `docs/hardware/MODULE1_MAIN_WIRING.md` archive target names. The standalone website commit `e8e7d29` (`AMAR-Connect/README.md`, `AGENTS.md`, `docs/PROJECT_UPGRADE_PLAN.md`, `src/components/public-site.tsx`, `docs/development.md`) was pushed to `https://github.com/tirthankardgen-cell/AMAR-Connect.git` `main`; its remote now uses the canonical URL.
- **What changed** Loose root implementation, CAD/print and UI reference files now live with the relevant documentation, and the move record stores each file's source, target, category, byte count and SHA-256; the two older load-cell STL exports are recorded as replaced (their bytes differ and remain recoverable from Git history). The submodule mapping, active links, tool paths and check runner now use `AMAR`/`AMAR-Connect` names. The generated screenshot sets and icons are tracked under the existing dated allowlist. The Module 3 firmware adds a persisted `net-ip` fallback address (`10.73.1.31`, outside the AP DHCP pool) with `netSetIp`, retries with static addressing only after 15 s without a DHCP lease, and reports `mac=` and `net=dhcp|static` in `netDescribe`; the repository Module 1 unit/config renames remain source changes only.
- **Why needed** Files supplied by the owner were sitting loose at the repository root, root navigation and links still referenced renamed repository/paths, the website checkout was untracked as a submodule while the old gitlink remained, and the full check runner still pointed at `Immortals-dashboard`. The owner asked for the complete workspace to be organized and both `main` branches pushed. The Module 3 fallback addresses the documented failure mode where the station associates but never receives a DHCP lease; choosing an address outside dnsmasq's pool avoids colliding with the tab's reservation.
- **Why this decision** Shared specifications, hardware references and UI renders belong under `docs/planning` and `docs/hardware/cad` per `PROJECT_STRUCTURE.md`; old tracked STLs were not renamed because their bytes differ from the new exports. Keeping the submodule logical name `Website` while changing its path to `AMAR-Connect` matches the established submodule layout, and canonical URLs avoid relying on GitHub redirects. Module 3 detection stays bounded and runtime-configurable rather than hard-coding a fixed address immediately; the existing `TARE`/`CAL`/`WIFI` interfaces are retained. Repository path renames in `Sender_v2` and `Module2_Camera` were committed as written but not deployed or represented as installed-device changes.
- **Validation** `python -B tools/project/check_workspace.py` and `python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-16-moves.json` passed for 8 components, 43 documents, 352 local links and all 7 moved files. `python -B -m py_compile` passed for the changed Python tools and scripts. `powershell -NoProfile -ExecutionPolicy Bypass -File tools/project/run_checks.ps1 -Report artifacts/validation/organization-2026-12-16-checks.json` passed all runnable targets after the fix below: Receiver 22, Patient v2 53 (4 platform skips), Module 0 gateway 17, Module 2 tab 85, Speech 21, and Website lint/typecheck/30 tests/production build; Sender baseline was skipped on Windows (Linux `fcntl`). The website commit's own `npm.cmd run check` also passed. The move-record check and `git diff --check` passed. The first full runner invocation failed one of 17 gateway tests, `test_cloud_staff_correction_wins_and_reaches_the_device_directory`: it compared a device copy stamped with `utc_now()` against a hard-coded cloud edit at `2026-12-16T05:00:00+00:00`, which had become older than the test clock after 05:00 UTC. The test now computes `datetime.now(timezone.utc) + timedelta(minutes=1)` for the staff edit and the full run passed. An initial `check_workspace.py --record` run caught a mistyped `../development.md` link in `PROJECT_STRUCTURE.md`; it was corrected to `development.md` before the final pass.
- **Known gaps and risks** No Pi, gateway, ESP32, Firebase or Vercel deployment was performed for this commit. The new tab UI, 15-16 December screenshot sets, Module 1 source unit/path renames and Module 3 static-IP fallback are local source changes only; the ESP32 sketch was not compiled or flashed here and the Pi keeps its recorded installed service/helper names until a deliberate redeployment. Website production was not re-probed after the canonical-link push. The two new STL exports are distinct bytes from the older tracked exports and neither has new physical fit evidence in this entry. A fresh clone must use `--recurse-submodules` or `git submodule update --init --recursive` to materialize `AMAR-Connect`.
- **Rollback and recovery** Revert this commit on the parent repository and restore the previous submodule gitlink; move the seven relocated files back to their recorded root source paths (or delete the copies) and restore the two older STL exports from the parent commit. Revert website `e8e7d29` and push to return the website to the preceding `fa3fb66` remote state if needed. The Module 3 fallback is additive: remove `net-ip`/`netSetIp` and the fallback branch to restore previous DHCP-only behaviour; stored patient data, schema, rules and records are untouched.

### Follow-up: verify publication and canonical root remote

- **Date, time and author** 2026-12-16 20:50:42 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, immediately after publishing the organization commit.
- **Changed paths** `docs/development/development.md` only; the local parent `origin` remote was set to `https://github.com/tirthankardgen-cell/AMAR.git` (previously the redirecting `Immortals.git` URL).
- **What changed and why** The root repository now points at the canonical GitHub repository name, matching `.gitmodules` and the standalone website checkout. This log records the local remote change and the publication check separately so the preceding entry's validation remains accurate.
- **Validation** `git push origin main` updated `main` to `f3f2d3f5251d929e80aad8f3f5be0719b1ee2870`; `git ls-remote https://github.com/tirthankardgen-cell/AMAR.git refs/heads/main` returned the same hash and `git ls-remote https://github.com/tirthankardgen-cell/AMAR-Connect.git refs/heads/main` returned `e8e7d2957a3dacb33ed776142cc9f1d4491a6123`. A fresh `git clone --recurse-submodules --depth 1` of the canonical AMAR URL registered submodule `Website` at `AMAR-Connect` and checked out `e8e7d29`; `python -B tools/project/check_workspace.py` in that fresh clone passed for 8 components, 43 documents and 352 local links. Both local working trees were clean after the commit and the temporary clone was removed.
- **Known gaps and risks** The live Vercel site and Pi devices remain as recorded in the preceding entry; no deployment was performed by this publication check.
- **Rollback and recovery** Restore the previous root `origin` URL with `git remote set-url origin https://github.com/tirthankardgen-cell/Immortals.git` only if the old name is intentionally needed; no source file, data or remote branch content is changed by this follow-up.

## 2026-12-16 - Add repository map and organize UI/brand reference images by module

- **Date, time and author** 2026-12-16 22:23:50 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request for one reference file describing every file and its purpose so agents do not search the whole repository, and for moving the remaining reference images out of the root into module-named folders.
- **Changed paths** New `docs/development/REPOSITORY_MAP.md`, `tools/project/build_repo_map.py`, `docs/planning/ui/README.md` and `docs/development/organization/2026-12-16-ui-brand-moves.json`. Renamed/moved with unchanged bytes: `docs/planning/ui/{AMAR Screening Kiosk Dashboard.png,AMAR⁺ Medical Loading Screen.png,Tab Hardware Diagnostics Dashboard.png}` → `docs/planning/ui/module2-tab/{kiosk-dashboard.png,loading-screen.png,hardware-diagnostics.png}`; root `AMAR+ Medical Technology Logo.png`, `AMAR Medical Logo with ECG Accent.png`, `amar-favicon.png` → `docs/planning/ui/brand/{amar-wordmark.png,amar-lockup-ecg.png,amar-app-icon.png}`. Updated `AGENTS.md`, `README.md` (logo path and map link), `docs/README.md`, `docs/development/PROJECT_STRUCTURE.md`, `tools/project/{README.md,check_workspace.py}` and the three UI-render targets in `docs/development/organization/2026-12-16-moves.json`. Website commit `3eb7296` (`AMAR-Connect/README.md`, `scripts/generate-brand-assets.mjs`, `docs/development.md`) was pushed to `AMAR-Connect` `main` and the submodule gitlink is updated to it.
- **What changed** `docs/development/REPOSITORY_MAP.md` lists every tracked file in the parent repository and the `AMAR-Connect` submodule (696 tracked files at generation time) grouped by module/role — root, Sender_v2, Receiver_v2, Module2_Tab, Module2_Camera, Module3_Scale, Speech_Test_Phase3, legacy Sender/Receiver, docs, tools, artifacts, archive, AMAR-Connect and local-only ignored material — with each path and a one-line purpose, plus reading order and the documented deployment table. `tools/project/build_repo_map.py` generates it from `git ls-files` and curated purpose entries; it fails on an undocumented tracked file, and `--check` fails when the document is stale. `tools/project/check_workspace.py` now verifies every tracked parent and submodule path appears as a map row. The three supplied Module 2 UI renders are nested in a module-named folder, the three source brand PNGs left the repository root, `docs/planning/ui/README.md` maps original names to final paths, the root README logo points at the moved wordmark, and the website brand generator/window now defaults to `../docs/planning/ui/brand` with the new filenames. The in-progress Module 1 speech work left in the working tree by a parallel session was intentionally not staged or committed; its two new files (`Sender_v2/module1_speech.py`, `Sender_v2/tests/test_module1_speech.py`) are already described in the map.
- **Why needed** Agents and contributors had to search the entire repository to find code, docs, evidence and website files, and the supplied UI/brand reference images were still loose at the root while the UI reference folder was not named by module.
- **Why this decision** Generating the map from the Git index with explicit curated purposes and enforcing full coverage in the workspace checker keeps the inventory complete and prevents silent drift; module-named folders (`module2-tab/`, `brand/`) keep the current renders and generator source artwork discoverable without mixing modules; source PNG bytes stay unchanged, the move manifest records SHA-256 hashes, and the website generator was updated instead of copying artwork back to the root. Local-only material is documented in the map as ignored rather than tracked.
- **Validation** `python -B -m py_compile tools/project/build_repo_map.py tools/project/check_workspace.py` passed. `python -B tools/project/check_workspace.py` passed: 8 components, 45 documents, 369 local links, 696 repository-map files, 0 errors. `python -B tools/project/build_repo_map.py --check` reported the map current. Both `python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-16-moves.json` (7 moves) and the new `--record docs/development/organization/2026-12-16-ui-brand-moves.json` (6 moves) passed after a first run exposed a mangled superscript-plus character in the loading-screen path in both records, which was corrected. `git diff --check` reported no whitespace errors. In `AMAR-Connect` with bundled Node 26.13.1, `node scripts/generate-brand-assets.mjs` exited 0 with no changes to the generated public icons, and `npm.cmd run check` passed ESLint, TypeScript, 30 unit tests and the Next.js 16.4.6 production build.
- **Known gaps and risks** This entry covers only the map and image organization; the uncommitted Module 1 speech work and its own log entry remain in the working tree for a separate commit. The repository map must be regenerated (`python -B tools/project/build_repo_map.py`) whenever files are added, renamed or removed or `check_workspace.py` will report missing entries. No Pi, ESP32, Firebase, Vercel or browser deployment/check was performed; the live site is unchanged until its normal rollout.
- **Rollback and recovery** Revert this commit and restore the submodule gitlink to `e8e7d29` (revert website `3eb7296` and push if needed). Move the six PNGs back to their previous root/`docs/planning/ui/` names using `docs/development/organization/2026-12-16-ui-brand-moves.json`, then restore the README image path and website generator defaults. Reverting `check_workspace.py` removes the map-coverage check; deleting the map/builder requires that revert too. No data, rules or cloud configuration changed.

## 2026-12-16 - Record two additional Module 2 UI reference renders

- **Date, time and author** 2026-12-16 22:28:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, after two more supplied Module 2 camera reference PNGs arrived in `docs/planning/ui/module2-tab/` following repository-map commit `b925a3b`.
- **Changed paths** Renamed `docs/planning/ui/module2-tab/AMAR Camera Permission Screen.png` -> `docs/planning/ui/module2-tab/camera-permission.png` and `docs/planning/ui/module2-tab/AMAR Registration Camera Interface.png` -> `docs/planning/ui/module2-tab/registration-camera-interface.png` (bytes unchanged). Added `docs/development/organization/2026-12-16-module2-ui-additional-moves.json`; updated `docs/planning/ui/README.md`, `docs/development/PROJECT_STRUCTURE.md`, `tools/project/build_repo_map.py`, regenerated `docs/development/REPOSITORY_MAP.md`, and appended this log entry.
- **What changed** The two additional renders now use role-based names alongside the three earlier Module 2 references, with SHA-256/size entries in the new move record and rows in the UI reference index. The repository map now covers 699 tracked parent/submodule paths (including the two PNGs and the new record). No website, source code, generated asset, runtime or cloud data changed.
- **Why needed** The two additional supplied references were not present during the earlier move pass; once tracked, `check_workspace.py` and `build_repo_map.py --check` require map entries, and the placement guide needs to record the same-day rename.
- **Why this decision** Renaming in place in the module-named `docs/planning/ui/module2-tab/` folder keeps all Module 2 UI references together without an extra nesting level; keeping original bytes and recording hashes preserves the unmodified source artwork; adding a separate move record instead of rewriting the committed 22:20 move record keeps dated move history append-only.
- **Validation** `python -B tools/project/build_repo_map.py` wrote the updated map and `--check` reported current. `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 370 local links, 699 repository-map files). `check_workspace.py --record` passed for the new 2-move record, the earlier 7-move `2026-12-16-moves.json` and the 6-move `2026-12-16-ui-brand-moves.json`. `powershell -NoProfile -ExecutionPolicy Bypass -File tools/project/run_checks.ps1 -ReportPath .work/cache/module2-ui-additional-checks.json` passed every runnable target: workspace navigation, Receiver baseline (22 tests), Patient v2 cross-role (73 tests, 4 skipped), Module 0 gateway sync (17), Module 2 tab workflows (85), Speech model-free (21) and website lint/typecheck/30 tests/production build; Sender baseline remained skipped on Windows.
- **Known gaps and risks** No Pi, ESP32, Firebase, Vercel or browser check was performed; only local documentation, image placement and workspace validation changed. The unrelated uncommitted Module 1 speech work and its log entry remain in the working tree for a separate commit.
- **Rollback and recovery** Revert this commit only: delete the new move record, restore the two images to their original supplied filenames in `docs/planning/ui/module2-tab/`, revert the README/STRUCTURE edits, rerun `python -B tools/project/build_repo_map.py`, and revert the log entry. No source, runtime, patient or cloud data is involved.

## 2026-12-16 - Integrate offline speech transcription and diarization into Module 1

- **Date, time and author** 2026-12-16 21:11:56 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to connect the existing Speech_Test_Phase3 offline ASR/diarization stack to Module 1 patient sessions.
- **Changed paths** New `Sender_v2/module1_speech.py`; modified `Sender_v2/module1.py`, `Sender_v2/module1_config.json`, new `Sender_v2/tests/test_module1_speech.py`, `Sender_v2/MODULE1.md`, `Sender_v2/README.md`, `Sender_v2/VALIDATION.md`, `Speech_Test_Phase3/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. No `source-sha256.json` manifest was edited because no Pi source synchronization occurred.
- **What changed** Module 1 now attaches a persistent offline speech job to each captured Module 2 audio chunk without changing the original capture, its v3 audio event or its media file. New `m1_speech` and `m1_speech_events` tables hold the job state, attempts, result metadata and source-audio-to-transcript links. `SpeechManager` runs one bounded background worker that verifies the original media size/SHA-256, converts mono/stereo 16 kHz 16-bit PCM WAV up to 120 seconds into a temporary mono WAV (rejecting other formats), and invokes the existing `Speech_Test_Phase3/speech_test.py _serve` process in its configured Python environment/models path. It waits for `model_ready.json` and each job's `processed.json`, enforces startup and inference deadlines, kills/restarts the isolated process on failure or timeout, retries to `max_attempts`, marks queue overflow `skipped` while retaining the original, and resets interrupted `running` jobs on restart. The job passes `session`, `speakers`, `threshold`, `threads`, `language` and a session-scoped `speaker_registry`; `auto`/`hi`/`bn` remain the only model modes, so a requested `en` or other language runs as `auto` and adds an unsupported-language note to transcript quality. `build_transcript_batches` validates the tester report, clamps/clips offsets to the chunk and session end, splits pathological text and results under the 128-segment/12 KiB capture limits, restricts speaker labels to `Speaker N`/`Unknown`/`Ambiguous`, and derives deterministic UUIDv5 transcript event IDs per source audio chunk. Transcript events enter `m1_captures` and the v3 outbox transactionally as drafts (or pending if the source audio was already released), carry source audio/stream/chunk/language/model metadata and are visible via history polling; `send` on the source audio releases linked transcripts and `sync` releases all drafts. `discard` and gateway patient deletion cancel active work, delete job/link rows and remove the session registry; `close` prunes registries after pending jobs finish; private work directories are cleaned per job and on recovery. `Controller` exposes `speech` summary counts/jobs and includes the summary in `live`. `module1_config.json` adds the `speech` object with enabled/root/python/threads/timeout/startup timeout/attempts/queue limits, and `main()` starts/stops the speech thread with the service. Documentation/tests were added for the queue, conservative labels, draft/release path, unsupported language behavior, retries/timeouts/cancel/restart cleanup and disabled mode.
- **Why needed** The standalone tester proved Hindi/Bengali IndicConformer transcription and Sherpa-ONNX diarization on the Pi, but Module 1 had no producer connecting tab microphone chunks to that inference or saving patient/session-linked transcripts. The master plan requires local inference, conservative speaker labels, bounded work, persistent recovery and normal v3 delivery without cloud speech APIs or raw audio over Zigbee.
- **Why this decision** Reusing the already-installed speech tester's private `_serve` protocol in its own `.venv` and subprocess avoids importing model runtimes or installing packages into Module 1 and keeps inference failures/timing isolated from acquisition, tab links and Zigbee delivery. Keeping the original audio capture/media untouched and writing derived transcript events through the existing `enqueue`/outbox path preserves patient/session identity, original capture times, nulls/quality, draft/send semantics and idempotent retries; deterministic UUIDv5 IDs prevent duplicates across replay/restart. A single persisted SQLite queue with one worker, bounded retries/timeouts/queue size and session-scoped registries keeps CPU/storage impact bounded and avoids claiming speaker names, roles or patient identity. Mistake control kept all files in established component roots and did not change Speech_Test_Phase3 code or deployment manifests.
- **Validation** `python -B -m py_compile Sender_v2/module1.py Sender_v2/module1_speech.py Sender_v2/tests/test_module1_speech.py` passed. `python -B tools/project/check_workspace.py` passed for 8 components, 43 documents and 359 local links. `tools/project/run_checks.ps1 -Only workspace,patient,speech -Report artifacts/validation/speech-module1-2026-12-16-checks.json` passed: workspace navigation; Patient v2 cross-role tests `Ran 73 tests ... OK (skipped=4)` with the new WAV, transcript-batch and fake-worker integration tests (4 platform-dependent skips: two SFTP, OpenSSL TLS fixture and Firestore emulator); Speech model-free tests `Ran 21 tests ... OK`. The tests use a fake `_serve` subprocess and do not import or exercise ONNX Runtime/Sherpa models; no real model inference, Pi, tab, gateway or cloud check was run. `git diff --check` reported no whitespace errors.
- **Known gaps and risks** Status is **Implemented but not fully verified**: the source has not been synced/deployed to the Pi, `module1_speech.py` assumes the speech tester is present at the configured root with its existing `.venv`/models, and no real IndicConformer/Sherpa job has run through Module 1 or from physical tab microphone audio. End-to-end Zigbee/gateway/Firestore/website delivery of these derived transcripts, latency/thermal/CPU impact while sensors run, and field Hindi/Bengali quality remain unverified. English and other master-target languages are not implemented; the tab's existing default/selectable `en` request falls back to `auto` with a quality note. No new tab UI was added for `speech` job status (transcripts appear through existing Conversation/history and review screens). Source manifests remain at their prior synchronized hashes.
- **Rollback and recovery** Revert the named source/config/docs edits and delete `Sender_v2/module1_speech.py` and `Sender_v2/tests/test_module1_speech.py`; the additive `m1_speech`/`m1_speech_events` tables can be left unused or dropped on the device, and private `speech/` work/registry directories under the Module 1 config directory can be removed. Original audio captures, media files, outbox rows and patient/session data are untouched, so rollback returns Module 1 to audio capture without derived transcription. Setting the `speech` config object to `enabled: false` disables the feature without reverting code.

## 2026-12-16 - Replace role labels with module terminology across active project material

- **Date, time and author** 2026-12-16 23:27:46 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's direction to use module names and versions instead of sender/receiver role labels, with Module 0 as the gateway and Modules 1-3 together as one AMAR Field Unit.
- **Changed paths** Active documentation and navigation: `AGENTS.md`, `README.md`, `docs/README.md`, `docs/architecture/HARDWARE_INTERFACES.md`, `docs/development/PROJECT_STRUCTURE.md`, `docs/development/REPOSITORY_MAP.md`, `docs/planning/{AMAR_MASTER_PROJECT_DOCUMENT_v2.md,AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md,AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md,AMAR_WEBSITE_ARCHITECTURE.md,IMPLEMENTATION_STATUS.md,MODULE2_TAB_AUDIBLE_FEEDBACK_PLAN.md}`, `docs/hardware/{README.md,MODULE1_MAIN_WIRING.md,MODULE2_TAB_WIRING.md,bom/Inventory.md}`, `Sender_v2/{README.md,MODULE1.md,ZIGBEE_PROTOCOL.md}`, `Receiver_v2/{README.md,ZIGBEE_PROTOCOL.md}`, `Speech_Test_Phase3/README.md`, `Module3_Scale/README.md`, `artifacts/README.md`, `tools/project/{README.md,build_repo_map.py,run_checks.ps1}`; active source UI/comments and test prose: `Receiver_v2/{dashboard.html,main.py,patient_gateway.py,patient_images.py,sync.py,tests/test_gateway_sync.py}`, `Sender_v2/{main.py,module1_sensors.py,patient_sender.py,patient_ui.py,touch_theme.py,tests/test_ecg_processing.py,tests/test_patient_flow.py}`; regenerated wiring PDFs: `docs/hardware/{MODULE-1_WIRING_GUIDE.pdf,MODULE-2_WIRING_GUIDE.pdf,MODULE_WIRING_GUIDE.pdf}`. Website commit `3f9df06` changed `AMAR-Connect/{docs/PATIENT_HISTORY.md,docs/STAFF_ACCESS.md,src/components/public-site.tsx,src/lib/patient-profile.ts,src/lib/preview.ts,src/lib/staff.ts,tests/model.test.ts,tests/patient-profile.test.ts,docs/development.md}` and the submodule gitlink is updated. This central log entry is included. Existing unrelated work in `Module2_Tab/{app.py,encounters.py,media.py,widgets.py}` and untracked `Module2_Tab/icons/*.svg` was not staged or modified.
- **What changed** Active project documentation, repository-map descriptions, user-facing strings/comments and test prose now use module names (`Module 0 gateway`, `Module 1`, `Module 1 v2`, `Module 2`, `Module 3`, `AMAR Field Unit`). The master project document's section 3.4 now states that Modules 1, 2 and 3 together make one AMAR Field Unit and that Module 0 is the gateway. The website public copy uses Module 0 gateway terminology and describes the AMAR Field Unit; its fictional preview device IDs now use `DEMO-MODULE1-*`. `tools/project/build_repo_map.py` descriptions and `docs/development/REPOSITORY_MAP.md` were updated, and all three hardware wiring PDFs were rebuilt with `tools/project/build_wiring_pdf.py`. Component folder roots (`Sender`, `Receiver`, `Sender_v2`, `Receiver_v2` and others), service/file names, compatibility schema keys (`sender_address`, `sender_id`, `receiver_address`, `station_bind`, etc.), manifests, historical validation files, `archive/`, prior development-log entries and the dated website upgrade snapshot remain unchanged.
- **Why needed** Old sender/receiver role prose was still spread across active documentation, map descriptions, source comments/UI text, tests and website copy even after the modules had been renamed. The owner also required the project document to distinguish Module 0 as the gateway from the single AMAR Field Unit formed by Modules 1, 2 and 3 and to use module names with versions at most.
- **Why this decision** Limiting edits to active prose, display labels, comments and test descriptions removes stale role names without breaking deployed paths, identifiers, stored records, historical evidence or legacy compatibility launchers. Keeping folder roots and schema keys intact avoids source-sync assumptions and preserves the existing deployment manifests; regenerating the repository map and wiring PDFs from their generators keeps derived documents consistent with the edited sources. The standalone website was updated and committed in its own repository, with its own development log entry, as required by the workspace rules.
- **Validation** `python -B tools/project/build_repo_map.py --check` reported the map current. `python -B tools/project/check_workspace.py` passed for 8 components, 45 documents, 370 local links and 701 repository-map files. `python -B tools/project/build_wiring_pdf.py`, `--module 1` and `--module 2` regenerated all three wiring PDFs without errors. `tools/project/run_checks.ps1 -Only workspace,receiver,patient,gateway,speech,website -ReportPath .work/cache/module-terminology-2026-12-16-checks.json` passed every selected target: Workspace navigation, Module 0 baseline 22 tests, Patient v2 cross-module 73 tests (4 platform skips), Module 0 gateway 17 tests, Speech model-free 21 tests and Website lint/typecheck/30 unit tests/production build. After final test-prose/log-message cleanup, `run_checks.ps1 -Only patient,gateway` passed again: Patient v2 73 tests (4 skips) and Module 0 gateway 17 tests. `git diff --check` on the intended parent paths and in `AMAR-Connect` passed; the full parent diff still reports pre-existing trailing whitespace in unrelated uncommitted `Module2_Tab/widgets.py:260`, which was not touched. No Pi, cloud, browser or deployment check was run.
- **Known gaps and risks** No source synchronization to any Pi, firmware, Firebase or Vercel deployment was performed; source manifests remain at their prior synchronized hashes. The website was committed locally in `AMAR-Connect` but not pushed, so the live site keeps the previous wording until its normal deployment. Wiring PDFs were regenerated locally with the available reportlab environment, not visually re-verified page by page. Some intentionally preserved compatibility names, service names, log/lock paths and historical references still contain the old spelling where they are technical identifiers rather than role labels.
- **Rollback and recovery** Revert this parent commit and restore the submodule gitlink to `3eb7296`; revert website commit `3f9df06` and push if needed. Restore the prior generated wiring PDFs and regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py`. No stored patient data, Firestore rules, deployment manifests or Pi runtime state changed.

## 2026-12-16 - Rename component roots to module names

- **Date, time and author** 2026-12-16 23:56:19 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's direction to remove visible sender/receiver folder names and use module names and versions only.
- **Changed paths** Renamed the four component roots with `git mv`: `Sender/` -> `Module1/`, `Receiver/` -> `Module0/`, `Sender_v2/` -> `Module1_v2/` and `Receiver_v2/` -> `Module0_v2/` (102 tracked files). Updated active path references in `AGENTS.md`, `README.md`, `docs/README.md`, `docs/architecture/HARDWARE_INTERFACES.md`, `docs/development/PROJECT_STRUCTURE.md`, `docs/development/REPOSITORY_MAP.md`, `docs/hardware/MODULE1_MAIN_WIRING.md`, regenerated `docs/hardware/MODULE-1_WIRING_GUIDE.pdf` and `docs/hardware/MODULE_WIRING_GUIDE.pdf`, `docs/planning/{AMAR_MASTER_PROJECT_DOCUMENT_v2.md,AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md,AMAR_WEBSITE_ARCHITECTURE.md,IMPLEMENTATION_STATUS.md}`, `Module0/{UPGRADE_NOTES.md,project.md,sync.py,versions/01_live_zigbee/*}`, `Module0_v2/{README.md,sync.py,tests/test_gateway_sync.py}`, `Module1/{UI_UPDATE_NOTES.md,UPGRADE_NOTES.md,project.md,sync.py,versions/02_latest_zigbee/*}`, `Module1_v2/{MODULE1.md,README.md,VALIDATION.md,sync.py,tests/test_module1.py,tests/test_patient_flow.py}`, `Module2_Tab/README.md`, `Module3_Scale/README.md`, `Speech_Test_Phase3/README.md`, `tools/project/{build_repo_map.py,check_workspace.py,run_checks.ps1}`, and added move record `docs/development/organization/2026-12-16-module-root-renames.json`. Website commit `defdb0b` updated eight dated snapshot links in `AMAR-Connect/docs/PROJECT_UPGRADE_PLAN.md` and appended the website log entry; the submodule gitlink is updated.
- **What changed** All four visible component roots now use module names, and active documentation, sync tables, tests, tooling and repository-map headings/generated paths point to the new roots. The move record lists all 102 moved files with source, target, category, final SHA-256 and byte size. Existing compatibility filenames and service/identifier names (`receiver.py`, `immortals-receiver-v2.service`, `sender_address`, deployed Pi directories such as `/home/pi/Desktop/Immortals_Monitor` and `/home/module0/Desktop/Immortals_Receiver_v2`) remain unchanged so deployed units and stored data continue to work. Historical log entries, archive material and preserved-version prose retain their original wording.
- **Why needed** The prior terminology pass left the visible top-level folders named `Sender`, `Receiver`, `Sender_v2` and `Receiver_v2`; the owner rejected that preservation choice and required the visible root names themselves to use module names and versions.
- **Why this decision** Renaming the Git-tracked roots directly gives the repository a consistent module-based structure while the move record preserves an auditable old-path-to-new-path mapping with final hashes. Updating path references and generators rather than leaving stale aliases avoids broken local links and keeps `check_workspace.py`, `build_repo_map.py` and the check runner working against the renamed roots; deployed Pi paths stay untouched because no source synchronization was performed.
- **Validation** Before commit, `python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-16-module-root-renames.json` passed for 8 components, 45 documents, 370 local links, 702 repository-map files and all 102 moved files. `python -B tools/project/build_repo_map.py --check` reported the map current. `python -B -m py_compile` passed for the edited tool, sync and test modules. `tools/project/run_checks.ps1 -Only workspace,receiver,patient,gateway,speech` passed workspace navigation, Module 0 baseline 22 tests, Patient v2 cross-module 73 tests (4 platform-dependent skips), Module 0 gateway 17 tests and Speech model-free 21 tests; the report is `.work/cache/module-root-rename-2026-12-16-checks.json`. `tools/project/run_checks.ps1 -Only website` passed ESLint, TypeScript, 30 unit tests and the Next.js 16.4.6 production build (`.work/cache/module-root-rename-website-2026-12-16-checks.json`). `git diff --check` on intended parent paths passed; the full parent diff still has pre-existing trailing whitespace in unrelated uncommitted `Module2_Tab/widgets.py:260`.
- **Known gaps and risks** No Pi source synchronization, deployment, firmware flash, cloud/Firebase or Vercel action was performed; deployed Pi directory names and service files remain as previously installed, and source manifests keep their existing hashes. Module 1 baseline tests require Linux and were not run on Windows. Unrelated concurrent `Module2_Tab` code/docs/icon edits and an untracked Module 2 UI image in the working tree were intentionally left unstaged. The website link-repair commit `defdb0b` is local and not pushed.
- **Rollback and recovery** Revert this parent commit and restore the submodule gitlink to `3f9df06`; revert or reset website commit `defdb0b` if needed. Restore the four directory names using the source/target mapping in `docs/development/organization/2026-12-16-module-root-renames.json`, revert the active path references and regenerated map/PDFs, and re-run `python -B tools/project/check_workspace.py`. No patient data, Pi runtime state, Firebase rules or deployment was changed.
## 2026-12-17 - Module 2 camera and Device & System Settings redesign

- **Date, time and author** 2026-12-17 00:35:03 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to redesign Module 2 patient/document camera capture and the Device & Settings page against the supplied UI references while preserving the offline-first tab workflow.
- **Changed paths** Modified `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/encounters.py`, `Module2_Tab/media.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/tests/test_camera.py`, `Module2_Tab/README.md`, `tools/project/capture_module2_screens.py`, `tools/project/build_repo_map.py`, `docs/planning/ui/README.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `artifacts/screenshots/module2/2026-12-16/README.md`, `docs/development/REPOSITORY_MAP.md` and this log. Added icons `Module2_Tab/icons/{database,file-text,grid,minus,shield-check,zap}.svg`; added untracked reference `docs/planning/ui/module2-tab/AMAR Field Unit System Settings.png`. No source manifest was edited because no Pi synchronization occurred.
- **What changed** **Device & Settings** is now **Device & System Settings**: a custom `AMAR FIELD UNIT` / `Device & System Settings` heading with the new subtitle, two responsive panels that stack when narrower, a pale-teal **AMAR Field Unit** panel with a bundled vector Cairo illustration and three integrated module rows (Main Control (Tab) Module 2 — Operator Display, Core Unit Module 1 — Data & Peripherals, Weight & Height Station Module 3 — Measurements) reporting only real availability, and a white **System Information** card with Display Unit (`AMAR Tab v1.0`), real local free storage from `Hardware.local["storage"]` formatted as decimal `NNN.N GB available`, the ticking device-local date and time, and Application Version from `VERSION = "1.0"`. The page footer now has Back on the left and Refresh Status, Run Diagnostics and the primary teal System Settings on the right, wired to the existing worker refresh/hardware probe, Tab Hardware and App Settings pages; App Settings gained a Weight & Height Station button so that workflow stays reachable. The shared taskbar keeps the AMAR logo, language selector, real Main unit/GPS/Cloud state and settings gear, and the redundant battery, thermal, camera/microphone, BLE/Zigbee and fake-status rows are gone. Patient photo and Images & Documents now share a permission -> subject/document consent -> live preview -> review flow: persisted app camera-access permission (`camera_permission`) is separate from per-subject consent, hardware absence and errors are explicit, one rear camera is used with no source-flip/document/gallery placeholders, supported framing controls (Flash when the backend has a lamp, Grid, real Ratio set) sit on the right, shutter bottom-right and Back bottom-left, review offers only Retake and Use This Photo, accepted originals use existing persistence, rejected files are deleted and the camera is released on exit. New test fixtures stay in `kiosk_flow.py` only; the shipped app has no simulated feed. The screenshot driver and repository map were updated for the new screens, icons and reference.
- **Why needed** The previous settings page mixed a technical dashboard with speculative or duplicated readings and did not present the Field Unit as one product; the previous camera flow lacked an explicit app-permission step and the requested full-bleed framing/review experience. The supplied reference `AMAR Field Unit System Settings.png` was designated as the visual target.
- **Why this decision** Reusing existing `Hardware`, `Worker`, persistence, routing and diagnostics sources keeps the redesign offline-first with no new dependencies, APIs or processes; unavailable statuses show neutral badges instead of decorative green; storage, clock and version remain dynamic rather than hardcoded. Keeping the new camera simulation fixture in tests preserves honest hardware states in the shipped app.
- **Validation** `python -B -m py_compile` passed for `Module2_Tab/app.py`, `widgets.py`, `encounters.py`, `media.py`, `link.py`, `instruments.py`, `tests/kiosk_flow.py`, `tests/test_camera.py`, `tools/project/capture_module2_screens.py` and `tools/project/build_repo_map.py`; AST parse passed for the edited modules. `python -B -m unittest discover -s tests -p "test_*.py"` in `Module2_Tab` ran 88 tests: OK. `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,tab"` passed workspace navigation (8 components, 45 documents, 371 local links, 702 map files) and the Module 2 offline tab workflow suite. `python -B tools/project/check_workspace.py` and `python -B tools/project/build_repo_map.py --check` passed after regenerating the map. `git diff --check` on intended paths passed after removing trailing whitespace in `Module2_Tab/widgets.py`. Failed checks and resolution: direct `./tools/project/run_checks.ps1` execution was blocked by the Windows execution policy and `-Only workspace,tab` was rejected by the parameter ValidateSet; rerunning with `powershell.exe -ExecutionPolicy Bypass -Command` and `-Only workspace,tab` succeeded. `build_repo_map.py --check` initially reported stale output and was resolved by rerunning the generator.
- **Known gaps and risks** GTK/PyGObject (`gi`) is not installed on this Windows host and WSL has no installed distribution, so the GTK `kiosk_flow` flow test, `capture_module2_screens.py` and an offscreen/rendered 1024 x 600 screenshot comparison were not run. No physical Module 2 camera was available, so capture hardware behavior and rendered spacing/illustration comparison remain unverified; the 16 December screenshot gallery predates these screens and is marked historical. New UI strings are not yet in the 22 non-English locale catalogues and currently fall back to English. Nothing was synchronized to the Pi or deployed; no health/clinical/field acceptance is claimed. These screens stay **Implemented but not fully verified**.
- **Rollback and recovery** Revert the intended paths to their previous commit state, delete the six new untracked icons and the untracked settings reference if no longer wanted, remove `camera_permission` keys only if explicitly discarding operator responses, and regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py`; rerun `check_workspace.py` and Module 2 compile/unit checks afterward. No patient data, Pi runtime state, Firebase rules or deployment manifests were changed.
## 2026-12-17 - Module 2 GTK flow and 1024 x 600 render verification under WSL

- **Date, time and author** 2026-12-17 01:45:37 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, follow-up after the owner noted Ubuntu WSL was available for GTK testing and screenshots.
- **Changed paths** Modified `Module2_Tab/app.py`, `Module2_Tab/encounters.py`, `tools/project/build_repo_map.py`, `.gitignore`, `Module2_Tab/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `artifacts/screenshots/module2/2026-12-16/README.md` and this log. Added `artifacts/screenshots/module2/2026-12-17/README.md` and 52 PNG captures in that folder (untracked until committed). No source manifest or Pi deployment was changed.
- **What changed** Fixed the camera permission route-name mismatch: the screen key is now `camera-permission` (hyphen) throughout routing, tick/context visibility and `page_camera_permission` dispatch (`show()` maps hyphens to underscore method names), matching the tests, screenshot driver and repository map instead of the earlier `camera_permission` screen state that failed the GTK flow. Tuned the Field Unit vector illustration to 204 x 204 with 6 px spacing between illustration and text so the larger graphic fits the equal-width 1024 x 600 panels without wrapping module rows or clipping the System Information card (232 x 232 overflowed the row and was rejected after inspection). Rendered and inspected the complete 17 December screen set, including `device-settings.png`, `camera-permission.png`, `camera-consent.png`, `camera-live.png` and `camera-review.png`. Updated the gallery notes/status wording from "GTK/render unavailable" to the actual WSL verification and kept hardware as unverified.
- **Why needed** The first GTK execution on the real Ubuntu WSL environment exposed the route mismatch and showed the illustration proportion issue that could not be seen without a rendered frame; the previous status note said the GTK flow and render had not run.
- **Why this decision** Making the screen key match the already-written tests and capture/reference map fixes the actual failure with one dispatch compatibility line; keeping the illustration at 204 px preserves balanced equal-width cards at 1024 x 600. The WSL host lacks system GTK typelibs, Xvfb and Noto fonts and sudo is password-protected, so the verification environment used user-local downloaded/extracted GTK typelibs, Xvfb with an XKBCOMP redirect preload and Noto fonts from the distribution packages; none of that tooling was added to the repository.
- **Validation** Under Ubuntu WSL2 (Python 3.14.4, GTK 3.24.52, PyGObject 3.56.2, Xvfb 1024 x 600, `GDK_BACKEND=x11`), `python3 -B Module2_Tab/tests/kiosk_flow.py` passed: `PASS: 1024x600 fullscreen, primary touch targets, keyboard/input visibility, offline registration, gated measurements, consent, notes, review, queue, history, recovery, 23 interface languages, native keyboards, glyphs and persistent theme.` `python3 -B tools/project/capture_module2_screens.py --out artifacts/screenshots/module2/2026-12-17 --capture pixbuf` completed and wrote 52 PNGs; all saved windows were asserted 1024 x 600. Visual inspection of `device-settings.png` confirmed the two panels fit, storage/clock/version are live and all four footer actions are visible; camera screens rendered with the test-only `FixtureCamera`. `python -B -m py_compile` passed on edited modules; `Module2_Tab` unit tests ran 88 tests OK; `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 373 local links, 702 map files); `python -B tools/project/build_repo_map.py --check` current; `git diff --check` clean (only CRLF conversion warnings). The earlier entry's statement that GTK flow/offscreen render could not run on the Windows host is superseded by this WSL verification.
- **Known gaps and risks** GTK/rendered checks ran on WSL Xvfb, not the physical panel or compositor; physical touch, 180-degree rotation, Pi link, real camera capture, MLX90614, laser and buzzer remain unverified on this build. The camera captures use the test-only fixture frame and are not hardware evidence. Nothing was synchronized to the Pi or deployed. New UI strings still rely on English fallback in the 22 non-English locale catalogues. The 17 December screenshots are untracked in this working tree and are not yet listed in the generated repository map until staged/tracked; `build_repo_map.py` was updated with the 17 December date label for that commit.
- **Rollback and recovery** Revert the intended paths, remove `artifacts/screenshots/module2/2026-12-17` and revert the `.gitignore` exceptions if this gallery is not wanted; regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py` and rerun `check_workspace.py`, Module 2 unit tests and the WSL GTK flow. No patient data, Pi runtime state, Firebase rules or deployment manifests changed.

## 2026-12-17 - Deploy current Module 0, Module 1 and Module 2 sources to the three Pis

- **Date, time and author** 2026-12-17 14:10:16 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, deploying the current local sources to Module 0, Module 1 and Module 2 after the owner confirmed the Pis were available.
- **Changed paths** `Module0_v2/source-sha256.json` and `Module1_v2/source-sha256.json` refreshed by the verified source pushes; `docs/planning/IMPLEMENTATION_STATUS.md` and this log. Device-only changes with no repository file: the deployed Module 0 and Module 1 source trees, the Module 1 NetworkManager profile `DESKTOP-HNF641U 1214` DNS setting, the already-installed legacy-named Module 1 AP unit (left unchanged), and Module 2 release `/home/pi/.local/share/amar-tab-releases/5d9f03575b36acb08a76` with backup `/var/backups/amar-tab/20261217T135924`.
- **What changed** Pushed and restarted Module 0 (`immortals-receiver-v2.service`, 13:25:32 IST; 14 source files matched) and Module 1 (`immortals-module1.service`, 13:30:18 IST; 25 source files matched), including Module 1's new speech module. Module 1's clock was stepped from 2026-12-15 to 2026-12-17 13:26:05 IST, and its hotspot connection was given static DNS `8.8.8.8`/`1.1.1.1` because the hotspot-advertised resolver `192.168.137.1` did not answer (that had also blocked NTP). Module 2 was switched from release `16722a4bd4ff6f8aea21` to `5d9f03575b36acb08a76` (97 source files plus `SHA256SUMS`, manifest SHA-256 `9fddf24e...`, tarball SHA-256 `d9904b73...`, verified with `sha256sum -c`): lightdm stopped, private data/config backed up, release extracted with matching executable modes, `/home/pi/Desktop/AMAR_Tab` switched atomically, the existing `amar-tab.desktop` entry reinstalled, the tab clock set from 2026-12-13 04:53 to 2026-12-17 13:59:24 IST (the timesync clock file mtime was updated), and lightdm started. On the laptop, Windows mobile tethering was stopped and restarted after ICS stopped forwarding traffic while the laptop itself still had internet.
- **Why needed** Module 0 and Module 1 were running older source snapshots, and Module 2 was still on the 13 December release without the body-temperature Fahrenheit wording, stable-reading auto-record, directory pruning and redesigned settings/camera screens. The gateway could no longer reach Firebase and the tab was offline; restoring the hotspot forwarding, Module 1 DNS and clock were prerequisites for end-to-end synchronization.
- **Why this decision** Using each component's own verified source push keeps source hashes and deployment state explicit, while relaying the tab tarball through Module 1 and using a scripted cut-over keeps the tab's existing private data/config, lightdm session and rollback backup intact instead of running the kiosk installer wholesale. Keeping Module 1's existing legacy AP unit avoids breaking the working AP configuration. Giving Module 1 static public DNS on its single hotspot profile fixes name resolution without changing the tab's isolated LAN.
- **Validation** Module 0: push reported 14 source files matching, service active, dashboard HTTP 200, `/api/readings` reported `Connected to Firebase`, `directory_seq` 26, 12 patients, 12 `cloud_known`, one deletion tombstone and zero unsaved records. Module 1: push reported 25 source files matching, service active, API `live` at 14:07 IST returned 12 synced patients at cursor 26, one history entry and speech enabled; DNS resolution and TCP to public DNS worked. Module 2: release checksums passed; `labwc` and `app.py` restarted from the new symlink target; `wlr-randr` reported `1024x600` at `59.852 Hz`; `grim` screenshots inspected before and after showed the new Tab Hardware screen with the `Body Temperature` label; the deployed release contains the `auto_record` and `celsius_to_fahrenheit` symbols; Wi-Fi power save was off and the tab was associated with Module 1. Before it dropped, a test `live` call from the tab succeeded and Module 1 reported a live session for `IMM-20261203-408DF0F0-00002`. `git diff --check` is clean (only a CRLF conversion warning for the Module 1 manifest). `python -B tools/project/check_workspace.py` failed with 60 pre-existing map omissions for tracked files added by earlier commit `76cecbe` (six icons and the 17 December screenshots/document image) and 0 broken links; `python -B tools/project/build_repo_map.py` also stopped on the missing purpose entry for `artifacts/screenshots/module2/2026-12-17/review-scrolled.png`, so that pre-existing map drift was not changed here.
- **Known gaps and risks** The tab opened an encounter and showed `Starting camera...` at 14:01 IST, then stopped responding to ping/ARP; Module 1 logged the station disconnect at 14:05:22 IST. It re-associated at 14:10:45 IST, was briefly pingable, then stopped passing traffic again before SSH or a diagnostic script could run. Its cause is unproven (power/under-voltage, camera or Wi-Fi hang), and it needs a physical power-cycle before the encounter Fahrenheit display, stable-reading auto-record, deletion sweep and a fresh end-to-end cloud round trip can be verified on hardware. The tab has no RTC, so a hard power loss can still reset its clock despite the touched timesync clock file; the new Module 1 DNS setting is device-local rather than managed by repository scripts. The Module 0/Module 1 cloud verification above confirms connection state and existing records, not a new post-deployment registration/upload probe.
- **Rollback and recovery** For Module 2, stop lightdm, restore the previous release by pointing `/home/pi/Desktop/AMAR_Tab` back to the path in `/var/backups/amar-tab/20261217T135924/previous-release.txt`, restore `amar-tab/`, `config/`, `amar-tab.desktop` and `lightdm.conf` from that backup, and restart lightdm; the old release directory is retained. For Module 0 and Module 1, revert the two source manifests and redeploy the previous commit's source trees, or revert the intended documentation changes; remove the temporary deployment helpers from `/tmp` when the tab is reachable again.

## 2026-12-17 - Module 2 kiosk exit, header state icons, language dropdown, 12-hour clocks

- **Date, time and author** 2026-12-17 14:43:28 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to add a developer kiosk exit, fix header status colours/strike-through, fix the header language dropdown, show 12-hour AM/PM times and make System Date & Time update automatically.
- **Changed paths** Modified `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/encounters.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/README.md`, `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. Added `Module2_Tab/icons/monitor-off.svg`. No source manifest was edited because no Pi source synchronization occurred.
- **What changed** The taskbar no longer creates the main-unit white status dot; the Main unit, GPS and Cloud outline icons are recoloured from the same green/amber/red state palette (`#46cf8b` connected/available/online, `#e2b45a` connecting/waiting, `#ff6b63` disconnected/unavailable), and the main-unit icon switches to the new struck-through `monitor-off.svg` when disconnected. The header language `Gtk.Popover` now explicitly shows its panel/children, so all 23 language rows map and render with readable popover CSS; selecting a row still persists and applies the language through the existing preference path. A shared `clock12()` helper formats visible timestamps as 12-hour AM/PM: home time (`9:09 AM`), settings System Date & Time with seconds, `date_text`, encounter `local_time` and hardware `Last checked`. The settings clock continues to refresh on the existing app tick, now with visible seconds so automatic updates are observable. App Settings gained a collapsed **Developer options** expander with a confirmation-gated **Exit kiosk mode** action that unfullscreens, enables decorated window controls and resizes the window, plus **Return to kiosk mode**; the window delete event remains blocked only while kiosk mode is active, and the next launch starts in kiosk mode. Tests now cover the no-dot/coloured/struck header states, the mapped 23-row language popover and language persistence, 12-hour clock format and automatic ticking, and the kiosk exit/return confirmation flow. The repository map gained purposes for `monitor-off.svg`, `exit-kiosk-confirm` and the previously missing `review-scrolled.png` entry that had blocked map generation.
- **Why needed** The language dropdown opened but showed no rows because the popover content was never shown; status colour was previously limited to a dot marker rather than the requested icons; timestamps were 24-hour; the settings clock only changed by the minute; and there was no in-app way for a developer to leave full-screen kiosk mode without breaking the operator kiosk.
- **Why this decision** Showing the popover children fixes the actual GTK mapping fault without changing language persistence. Recolouring icon pixbufs in the shared `set_status` path keeps the three header links consistent and adds a real struck icon without new dependencies. A single 12-hour formatter keeps all visible times consistent while seconds make the existing 550 ms settings refresh visibly live. Putting the exit control behind a collapsed expander and confirmation in App Settings preserves the protected maintenance route and keeps accidental desktop exit out of the operator taskbar; returning to kiosk mode on next launch preserves the kiosk contract.
- **Validation** `python -B -m py_compile` passed for the edited modules and tools. `tools/project/run_checks.ps1 -Only tab` passed all 88 Module 2 offline unit tests. Under WSL2 Ubuntu (Python 3.14.4, GTK 3.24.52, PyGObject 3.56.2, Xvfb 1024 x 600), `kiosk_flow.py` passed the full flow including the new header, language popover, clock auto-tick and kiosk exit/return assertions. A WSL probe confirmed the popover mapped all 23 rows and selecting Hindi applied it, and the kiosk probe reported `kiosk False decorated True size 944 x 520` after confirmation. Offscreen renders were regenerated to a temporary directory and inspected: `home.png` shows red struck main-unit/GPS/Cloud icons with `9:09 AM`, `device-settings.png` shows `9:10:16 AM`, and `settings-scrolled.png` shows the collapsed Developer options panel; probe captures confirmed the expanded panel, confirmation dialog and windowed state. `python -B tools/project/build_repo_map.py --check` passed after regenerating the map; `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 373 local links, 763 repository-map files). `git diff --check` was clean. Failed check and resolution: `build_repo_map.py` initially stopped on a pre-existing missing purpose for `artifacts/screenshots/module2/2026-12-17/review-scrolled.png`; adding that purpose (and `exit-kiosk-confirm`) resolved it.
- **Known gaps and risks** The Module 2 tab was unreachable on 17 December at 14:32 and 14:42 IST (`module2.local` did not resolve and `192.168.137.192:22` timed out), so this update was not synchronized or deployed and no source manifest changed; physical panel, touch, camera, sensor and labwc window-decoration/minimize checks remain unverified. New English strings still fall back to English in the 22 non-English locale catalogues. The tracked 17 December screenshot gallery was not regenerated for these later header/clock tweaks; the temporary WSL renders were inspected only as local evidence.
- **Rollback and recovery** Revert the named source, test, documentation and map edits and delete `Module2_Tab/icons/monitor-off.svg`; regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py` and rerun the Module 2 compile, unit and WSL GTK flow checks. No patient data, Pi runtime state, Firebase rules, deployment manifests or Pi releases were changed.

## 2026-12-17 - Deploy Module 2 kiosk/header/clock update to the Zero 2 W tab

- **Date, time and author** 2026-12-17 15:18:15 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, after the owner reported that the Pi Zero 2 W tab was reachable and asked to push the updates to it.
- **Changed paths** Modified `Module2_Tab/widgets.py`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. Device-only changes: Module 2 release `/home/pi/.local/share/amar-tab-releases/60ad4532625a276b32b4` (intermediate release `e8ca815d31c65c792697` also uploaded, then superseded) and `/home/pi/Desktop/AMAR_Tab` switched to it; kiosk `app.py` process restarted. No source manifest was edited.
- **What changed** Normalized `clock12()` output to uppercase `AM`/`PM` after the first tab render showed the Pi locale emitted lowercase `pm`. Synchronized the current `Module2_Tab` source to the tab over SSH through Module 1 (`192.168.137.88` → `10.73.1.25:22`) using the existing `sync.py` source/hash verification and atomic release-symlink switch (98 source files verified on each upload), then restarted only `app.py` so `kiosk/start-app.sh` relaunched it from the new release. Captured and inspected a 1024 × 600 `grim` screenshot from the physical tab after the restart.
- **Why needed** The tab is attached to Module 1's access point at `10.73.1.25` rather than the laptop hotspot, so the direct `module2.local` route in the previous entry did not resolve from the laptop; the Module 1 jump path made the requested deployment possible. The AM/PM casing fix keeps the 12-hour format consistent across the tab's locale.
- **Why this decision** Reusing `Module2_Tab/sync.py` preserves its per-file SHA-256 upload checks and atomic release switching while leaving private SQLite data, media and configuration under `~/.local/share/amar-tab` and `~/.config/amar-tab` untouched; restarting `app.py` alone reloads the new source without tearing down LightDM/labwc or the kiosk display configuration. Uppercasing in the shared formatter is deterministic across locale implementations.
- **Validation** `python -B -m py_compile Module2_Tab/widgets.py Module2_Tab/app.py Module2_Tab/encounters.py` passed. `tools/project/run_checks.ps1 -Only tab` passed 90 Module 2 tests. WSL GTK `kiosk_flow.py` passed the full flow including the new header, language, clock and kiosk assertions. The Module 2 push reported `98 source files match /home/pi/Desktop/AMAR_Tab; release 60ad4532625a276b32b4`, the active symlink resolves to that release, and `app.py` was running as pid 1819 after restart while `labwc` remained active. The tab screenshot showed the green connected Main unit icon, red unavailable GPS icon, green online Cloud icon and `3:08 PM` on the home screen, with local data present (`3 items pending sync`); `~/.config/amar-tab` and `~/.local/share/amar-tab` remained intact. `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 373 local links, 763 repository-map files), `build_repo_map.py --check` reported current, and `git diff --check` was clean apart from the existing CRLF warning.
- **Known gaps and risks** Deployment and screenshot verification covered the physical tab's render and kiosk restart; physical touch input, the header language popover tap, the new developer kiosk-exit route on labwc, camera capture and sensors were not re-exercised on the hardware in this deployment. The tab's locale still renders dates through existing English formatting and new English strings fall back to English in non-English catalogues. Earlier releases `e8ca815d31c65c792697`, `5d9f03575b36acb08a76` and `16722a4bd4ff6f8aea21` remain available for rollback.
- **Rollback and recovery** Repoint `/home/pi/Desktop/AMAR_Tab` to `/home/pi/.local/share/amar-tab-releases/5d9f03575b36acb08a76` and restart the `app.py` process via the `start-app.sh` loop, or revert the `Module2_Tab/widgets.py` uppercase fix and redeploy; revert the implementation-status and log edits locally and rerun `check_workspace.py`. No private patient data, configuration, Firebase rules or source manifests were changed by this deployment.

## 2026-12-17 - Fix gateway, station link, auto-record, temperature and tab edge-case bugs

- **Date, time and author** 2026-12-17 14:53:05 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, fixing the runtime bugs reported against the weight-station TCP link, Firestore patient checks, tab temperature display, automatic recording, scale DHCP fallback, directory pruning, cloud sync scheduling, audio resume, AP shutdown and the obsolete tab battery probe.
- **Changed paths** Modified `Module1_v2/module1_sensors.py`, `Module1_v2/module1.py`, `Module1_v2/module1_ap.py`, `Module1_v2/tests/test_module1.py`, `Module0_v2/patient_gateway.py`, `Module0_v2/tests/test_gateway_sync.py`, `Module2_Tab/encounters.py`, `Module2_Tab/media.py`, `Module2_Tab/link.py`, `Module2_Tab/instruments.py`, `Module2_Tab/tests/test_tab.py`, `Module3_Scale/firmware/AMARScale/ScaleNet.cpp`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. No source manifest was edited and no Pi synchronization or firmware flash was performed.
- **What changed** `ScaleWifi.serve` now applies a 6 s client read timeout and keepalive so a dead or reset ESP32 TCP link releases the accept loop instead of blocking forever. `FirestoreBackend.upload` now rejects only a mismatched immutable `patient_uuid` instead of comparing mutable name/age/sex fields, so staff profile edits do not reject later submissions; `cloud_worker` checks the scheduled `sync_cloud` deadline even while pending submissions exist instead of starving cloud sync behind a `continue`. The encounter checklist formats body temperature with `measurement_text`, matching the Fahrenheit display used elsewhere while storing Celsius unchanged. Automatic recording catches unexpected exceptions with logging and a bounded retry wait so the worker stays alive. The station firmware refreshes `bootAt` while the Wi-Fi link is up, measuring the 15 s DHCP fallback grace from the last disconnect rather than only boot. The tab prunes cached patients only after two consecutive complete sweeps produce the same directory set; Resume joins a flushing audio chunk for up to 5 s and raises a clear message if it is still saving; the audio start action now runs through `self.act`; the AP supervisor catches `subprocess.TimeoutExpired`, kills the helper and waits; and the tab's obsolete I²C `0x40` battery probe was removed because that address belongs to the Module 1 pack monitor. Regression tests cover half-open `ScaleWifi` clients, AP shutdown timeout, auto-record exception survival, Firestore UUID mismatch/acceptance, cloud sync during pending uploads, two-sweep pruning, audio Resume while flushing, and Fahrenheit formatting.
- **Why needed** A half-open station socket blocked new scale connections; mutable profile comparisons rejected uploads after legitimate edits; the checklist showed Celsius while guide/review screens showed Fahrenheit; one unexpected exception killed auto-record; DHCP fallback only ever ran shortly after boot; pruning could drop a patient missed during a shifting paged sweep; a continuous pending queue delayed staff sync; pressing Resume during a flush was a silent no-op; AP shutdown could raise on a stuck process; and probing `0x40` on the tab could contend with the Module 1 pack monitor.
- **Why this decision** Timeout/keepalive and UUID-only comparison fix the actual failure paths with minimal behavior change. Reusing `measurement_text` keeps conversion display-only and preserves stored Celsius. Scheduling cloud sync before the pending-continue and requiring two matching sweeps preserve durability without deleting data on one ambiguous page. Graceful join/kill and explicit user errors avoid losing audio/process state, and removing `0x40` avoids unsafe I²C ownership without changing tab battery reporting (the tab has no battery monitor).
- **Validation** `python -B -m py_compile` passed for all edited Python modules and tests; `ScaleNet.cpp` was inspected against the Arduino core API but not compiled because no `arduino-cli`, `platformio` or `pio` tool is installed on this host. `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,gateway,patient,tab -ReportPath '.work/cache/bugfix-checks-2026-12-17.json'"` passed: Workspace navigation (8 components, 45 documents, 373 local links, 763 repository-map files); Patient v2 cross-module tests 76 tests OK (4 platform/emulator skips); Module 0 gateway sync tests 20 tests OK; Module 2 offline tab workflows 90 tests OK. `git diff --check` was clean apart from CRLF conversion warnings on edited files.
- **Known gaps and risks** No Pi source synchronization or deployment was performed, and no physical ESP32/scale/Pi/audio/display/GNSS/cloud acceptance was run. The Firestore upload regression uses an in-memory fake Firestore transaction rather than a live project/emulator; the TCP timeout test uses loopback sockets rather than the physical station; tab audio/flush tests mock the capture process and thread. The firmware DHCP change is not compiled or flashed, and the two-sweep pruning/Resume behavior still needs field confirmation. Existing patient data was not altered or deleted.
- **Rollback and recovery** Revert this commit's files to their prior revision; remove `.work/cache/bugfix-checks-2026-12-17.json` if local evidence is no longer wanted, and rerun `python -B tools/project/check_workspace.py` plus the Module 0 gateway and Module 2 tab/Module 1 tests. No patient data, Pi runtime state, Firebase project data, source manifests, deployment state or firmware was changed.

## 2026-12-17 - Deploy bug fixes to ESP32 COM7, Module 0 and Module 1

- **Date, time and author** 2026-12-17 16:02:12 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to push the 17 December bug fixes to the connected ESP32 scale station and the reachable Pis.
- **Changed paths** Modified `Module0_v2/source-sha256.json`, `Module1_v2/source-sha256.json`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. Device-only changes: ESP32 `COM7` firmware flash; Module 0 deployed source tree and service restart; Module 1 deployed source tree, installed helper `/usr/local/libexec/immortals-module1-ap.py` (SHA-256 `2d4ef89c85a10261abfc8d57b9495b8ec870d53480e452e95f0ad4e08c95b0c2`, original saved to `.work/cache/installed-m1-ap.orig.py`) and service restarts. Module 2 was verified only; no Module 2 manifest was edited.
- **What changed** Compiled `Module3_Scale/firmware/AMARScale` with the cached Arduino CLI 1.6.0 (`esp32:esp32:esp32:PartitionScheme=huge_app`, `-DAMAR_HX711_INPUT_B=1`) and flashed the resulting binary to ESP32 `COM7` (captured in `.work/cache/module3-compile-20261217.txt` and `.work/cache/module3-upload-20261217.txt`, then re-flashed after serial probing in `.work/cache/module3-upload-20261217-2.txt`). Pushed the current source trees with each component's verified `sync.py --push`: Module 1 reported 25 source files matching `192.168.137.88` and Module 0 reported 14 source files matching `module0.local`, refreshing the two source manifests. Patched the root-owned installed Module 1 AP helper with the `stop_process` timeout/kill fix while preserving its existing legacy `/run/immortals-module1-ap` and `/etc/immortals-module1` paths instead of replacing it with the newer-path repository helper, and restarted `immortals-module1.service`, `immortals-module1-ap.service` and `immortals-receiver-v2.service`. Confirmed through Module 1's existing relay that Module 2 still matched release `60ad4532625a276b32b4` (98 source files), which already carries the 17 December tab fixes; after the AP restart it re-associated at `10.73.1.25:22`.
- **Why needed** The bug-fix commit `314cc83` had only local test evidence; the ESP32 needed the refreshed DHCP fallback grace period and the Pis needed the station-link timeout, Firestore identity check, cloud scheduling, auto-record survival and Module 2 edge-case fixes running on hardware. The installed Module 1 AP helper was the legacy-path copy still lacking the shutdown fix, so it needed a targeted device patch.
- **Why this decision** Reusing the existing component sync scripts preserves their per-file SHA-256 checks and leaves runtime databases, media, virtual environments, credentials and Firebase configuration on the Pis. Keeping the installed helper's legacy runtime/configuration paths avoids renaming a working AP service while still applying the timeout/kill fix; the repository copy retains its newer path names. Re-flashing the verified build after serial observation restored a clean reboot after the COM7 port toggled the board's reset lines.
- **Validation** `arduino-cli compile` reported `Sketch uses 763681 bytes (24%) of program space` and `Global variables use 45432 bytes (13%) of dynamic memory`. The ESP32 boot banner reported `HX711 input=B gain=32`, live telemetry streamed weight counts and height status, and the second upload completed with `Hash of data verified` and `Hard resetting via RTS pin`. Module 1: sync reported 25 source files matching; `module1.py`, `module1_sensors.py`, `module1_ap.py` and `tests/test_module1.py` remote SHA-256 values matched local; the installed AP helper passed `python -B -m py_compile`; after the final restart both `immortals-module1.service` and `immortals-module1-ap.service` were active, ports 8741 and 8890 were listening, and after the AP supervisor restart at 15:59:21 IST the station re-associated at 15:59:31, Module 1 logged `Weight station joined over Wi-Fi` at 15:59:36, and `ss` showed `ESTABLISHED 10.73.1.1:8890 <-> 10.73.1.31:49944` at 16:00:43 IST; a link close at 16:01:07 IST was immediately followed by another `Weight station joined over Wi-Fi` at 16:01:08 IST, with the TCP link still `ESTABLISHED` at 16:03:40 IST. During serial probing the reset station was released by the new 6 s server timeout (`Weight station Wi-Fi link closed` logged at 15:51:25 IST). Module 0: sync reported 14 source files matching; remote `patient_gateway.py` and `tests/test_gateway_sync.py` SHA-256 values matched local; the remote manifest matched the local manifest after newline normalization; `immortals-receiver-v2.service` restarted at 15:50:03 IST and was active with dashboard port 8080 listening, XBee port open, and `/api/readings` reporting `Connected to Firebase`, `directory_seq` 26, 12 patients, 0 pending patients/images, 0 unsaved records. Module 2 verification reported 98 source files matching `/home/pi/Desktop/AMAR_Tab` at release `60ad4532625a276b32b4`.
- **Known gaps and risks** Physical ESP32 load-cell calibration (weight still reports `needs_calibration`), LiDAR mount calibration, dock/battery runtime, Pi/tab audio capture, camera, display touch and end-to-end cloud upload after deployment were not exercised. Serial probing on COM7 reset the board and left the AP station entry stale; re-flashing plus an AP supervisor restart restored the link, but the exact stale-association behavior needs hardware follow-up. The installed Module 1 AP helper still carries the legacy `immortals-module1` path names while the repository helper and unit use `amar-module1`; any future helper deployment must reconcile that naming first. Concurrent uncommitted edits in `Module2_Tab/app.py`, `Module2_Tab/widgets.py` and `Module2_Tab/tests/kiosk_flow.py` appeared during this work, were not part of the verified release, and were left untouched and uncommitted. No patient data, credentials, Firebase rules or existing Pi runtime data were changed.
- **Rollback and recovery** For the ESP32, revert `Module3_Scale/firmware/AMARScale/ScaleNet.cpp` to the previous revision, rebuild with the same FQBN and `-DAMAR_HX711_INPUT_B=1` and flash `COM7`. For Module 1, restore `/usr/local/libexec/immortals-module1-ap.py` from `.work/cache/installed-m1-ap.orig.py`, revert the two manifest changes, redeploy the previous commit's source trees with the component sync scripts and restart the affected services. For Module 0, redeploy the previous source tree and restart `immortals-receiver-v2.service`. Module 2 rollback remains the prior release directory noted in the 15:18 entry.

## 2026-12-17 - Module 2 touch disclosures, Pi CSI camera replaces ESP32-CAM, 180° camera rotation

- **Date, time and author** 2026-12-17 18:13:30 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to remove the ESP32-CAM, test and use the newly connected Raspberry Pi Camera Module, make the camera ready in the tab, rotate the camera 180° and keep the developer touch disclosures usable. This entry also records the earlier uncommitted touch/decoration release.
- **Changed paths** Modified `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/encounters.py`, `Module2_Tab/media.py`, `Module2_Tab/instruments.py`, `Module2_Tab/install_kiosk.py`, `Module2_Tab/README.md`, `Module2_Tab/tests/{kiosk_flow.py,bench_hardware.py,test_camera.py,test_hardware.py,test_kiosk_config.py}`, `docs/hardware/MODULE2_TAB_WIRING.md`, `docs/planning/{IMPLEMENTATION_STATUS.md,AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md}`, `docs/development/{PROJECT_STRUCTURE.md,REPOSITORY_MAP.md}`, `archive/README.md` and `tools/project/build_repo_map.py`. Added `docs/development/organization/2026-12-17-esp32-camera-archive.json`; moved `Module2_Camera/README.md` -> `archive/source-snapshots/module2-esp32-camera/README.md` and `Module2_Camera/firmware/AmarCam/AmarCam.ino` -> `archive/source-snapshots/module2-esp32-camera/firmware/AmarCam/AmarCam.ino` without byte changes. Device-only changes: Module 2 releases `3b5b6eb0e5177e32b093` (touch/decoration), `f5b202db3f7d0da84e52` (Pi camera only) and `009964d760137e1d56ba` (with 180° rotation); tab config backup `/var/backups/amar-tab/20261217T175949+0530` and cleaned `/boot/firmware/config.txt` and `/home/pi/.config/amar-tab/device.json`.
- **What changed** The ESP32-CAM backend (`Esp32Camera`, CRC protocol, `ESP32_SOURCES` and `camera_source`/`camera_device`/`camera_baud` selection) was removed; the tab always uses the Raspberry Pi CSI `Camera` backend through `rpicam-hello --list-cameras`, `rpicam-vid` and `rpicam-still`. The Flash control is no longer added when the backend has no lamp, the bench camera check exercises detection plus a real `rpicam-still` JPEG, and `install_kiosk.py` drops retired camera keys and removes the ESP32-CAM `enable_uart=1`/`miniuart-bt` boot additions with a versioned backup. Both preview and still capture pass `--rotation 180` for the inverted physical mounting. Earlier touch/decoration changes replaced `Gtk.Expander` headers for **Developer options** and **Feedback tones** with touch-sized `Gtk.ToggleButton` disclosure headers that scroll opened content into view, restored server-side Wayland decorations on kiosk exit and changed startup to `show_all()` then `fullscreen()`. The ESP32-CAM firmware and guide were preserved in the archive with a verified move record rather than deleted. Documentation, active wiring/status references and the generated repository map now describe the Pi camera and archive.
- **Why needed** The owner connected a new OV5647 Pi Camera Module after the earlier CSI failure; after a reboot the tab detected it and produced real stills and MJPEG preview frames. The obsolete ESP32-CAM path, its serial boot configuration and its flash control were no longer needed, and the physical camera mounting is inverted, so the owner requested a 180° rotation. The pointer-only expander rows were unreliable on the touch panel and kiosk exit left the window without controls.
- **Why this decision** Removing the alternate backend and its config keys makes the Pi camera the single supported camera path and keeps hardware detection honest through libcamera. Preserving the ESP32 source files unchanged in the archive keeps rollback evidence without keeping dead code in the active component. Applying `--rotation 180` inside the camera backend rotates both live preview and saved originals consistently. Reusing the tab sync script preserves per-file SHA-256 verification and atomic release switching while leaving private tab data intact; using `install_kiosk.py` for the device cleanup creates its own restore script instead of hand-editing boot configuration.
- **Validation** On the Pi, `rpicam-hello --list-cameras` reported `0 : ov5647 [2592x1944 10-bit GBRG] (/base/soc/i2c0mux/i2c@1/ov5647@36)`; `rpicam-still -n -t 600 --width 1600 --height 1200 --quality 90 -o /tmp/cam.jpg` produced a 408,841-byte 1600 × 1200 JPEG, and a Python `Popen` capture of `rpicam-vid -n -t 0 --codec mjpeg --width 480 --height 320 --framerate 4 -o -` yielded 73,728 bytes with 8 JPEG SOI and 7 EOI markers over about 5 seconds. `rpicam-still` and `rpicam-vid` help confirmed `--rotation` accepts 0 or 180. `python -B -m py_compile` passed on edited modules; `Module2_Tab` unit tests ran 87 tests OK; WSL2 GTK `kiosk_flow.py` passed under Xvfb 1024 × 600 including the camera flow with no Flash control; `python -B tools/project/build_repo_map.py --check` reported current; `python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-17-esp32-camera-archive.json` passed with 8 components, 45 documents and both archived files verified. The earlier touch release `3b5b6eb0e5177e32b093` passed injected physical touch checks for disclosure expansion/scrolling, kiosk exit confirmation/return and decorated window controls. Module 2 syncs reported 98 source files matching `/home/pi/Desktop/AMAR_Tab` at releases `f5b202db3f7d0da84e52` and then `009964d760137e1d56ba`; the final restart left `app.py` running as pid 1828. The install script reported recovery `/var/backups/amar-tab/20261217T175949+0530/restore.sh`; afterward `device.json` retained only `approved.height`, `config.txt` had no ESP32-CAM UART lines and `rpicam-hello --list-cameras` still detected the OV5647. A `grim` capture after restart showed the tab on the camera permission/consent screen with valid header states.
- **Known gaps and risks** The owner is testing the physical touchscreen camera flow; true finger-on-glass capture, saved JPEG orientation in the preview/review screens and the full app-level review/use-photo path were not completed by the agent before handoff. The cleaned Bluetooth UART setting takes effect after the next reboot. Camera/sensor, clock, cloud and field acceptance are not claimed by the local or command-line checks.
- **Rollback and recovery** Restore Module 2 config from `/var/backups/amar-tab/20261217T175949+0530/restore.sh` and point `/home/pi/Desktop/AMAR_Tab` back to `/home/pi/.local/share/amar-tab-releases/f5b202db3f7d0da84e52` or `3b5b6eb0e5177e32b093` and restart `app.py`; revert the repository changes and restore `Module2_Camera/` from `archive/source-snapshots/module2-esp32-camera/` if the ESP32 path is ever needed; regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py`. No patient data, Firebase rules, credentials or source manifests were modified.

## 2026-12-17 - Module 2 live camera preview smoothing at 10 fps

- **Date, time and author** 2026-12-17 18:25:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to make the tab's live camera preview smoother without reducing saved-image quality.
- **Changed paths** Modified `Module2_Tab/media.py`, `Module2_Tab/encounters.py`, `Module2_Tab/tests/test_camera.py`, `Module2_Tab/README.md` and `docs/hardware/MODULE2_TAB_WIRING.md`; deployed Module 2 release `/home/pi/.local/share/amar-tab-releases/207c45cd19cbb6b6dedf` with 98 verified source files. This entry also records the restored implementation-status note and the timestamped entries appended in the same commit.
- **What changed** `Camera` now requests the live `rpicam-vid` MJPEG stream at 10 fps instead of 4 fps and at `--quality 75` instead of the default 50, while keeping the preview at 480 × 320 and both preview and still capture at `--rotation 180`. The camera screen heartbeat now refreshes every 80 ms instead of 140 ms so frames are displayed as they arrive. Still capture remains a separate `rpicam-still` at 1600 × 1200 using the operator-selected quality (92 High or 80 otherwise), so saved-photo resolution and quality are unchanged.
- **Why needed** The owner reported the live preview was choppy during physical tab testing; the old 4 fps stream and 140 ms screen refresh could only show a few distinct frames per second.
- **Why this decision** Raising the stream and refresh rate smooths motion while keeping the preview resolution modest for the Pi Zero 2 W. Increasing MJPEG preview quality improves visible preview clarity rather than lowering it, and leaving the still command untouched preserves the original-image output quality.
- **Validation** `python -B -m py_compile` passed for the edited modules and tests; `Module2_Tab` unit tests ran 87 tests OK, including assertions that preview requests 10 fps, quality 75, 480 × 320 and rotation 180 while still requests 1600 × 1200 and quality 92 with rotation 180. Module 2 sync reported 98 source files matching `/home/pi/Desktop/AMAR_Tab` at release `207c45cd19cbb6b6dedf`; restart left `app.py` running as pid 2146. The earlier WSL GTK `kiosk_flow.py` passed on the same camera-flow code before the preview-rate tweak.
- **Known gaps and risks** Physical smoothness and low-light exposure at 10 fps have not been measured by the agent after the restart; the owner is testing the tab directly. Saved-photo quality and true finger-on-glass capture remain to be confirmed on the device.
- **Rollback and recovery** Revert the listed files and redeploy the previous release `009964d760137e1d56ba` (or `f5b202db3f7d0da84e52` without rotation) by repointing `/home/pi/Desktop/AMAR_Tab` and restarting `app.py`; regenerate the repository map if file paths change. No patient data, Firebase rules, credentials or source manifests were modified.

## Add the supplied Module 2 General Settings reference render

- **Date, time and author** 2026-12-17 22:57:30 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to commit and push all pending workspace changes except security material and secret keys.
- **Changed paths** `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png` (new), `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md` and this log.
- **What changed** The supplied General Settings reference render was added beside the other Module 2 UI renders in `docs/planning/ui/module2-tab/`. It shows the proposed Settings layout with a section sidebar (General, Notifications & Alerts, Media, Data & Records, Users & Access, About) and a General Settings card carrying weight and height station, display theme, interface language, text size and sound feedback controls. `build_repo_map.py` gained its purpose entry and `REPOSITORY_MAP.md` was regenerated.
- **Why needed** The owner asked for all pending work to be committed and pushed. The render was the only uncommitted project file and was sitting untracked in the UI reference folder.
- **Why this decision** The image is a design reference supplied by the owner, not patient data, a credential or an application source file, so it belongs with the other Module 2 reference renders under `docs/planning/ui/module2-tab/`. No application code was changed: the render is documentation of a proposed layout, not an implemented screen. Ignored private files (`.work/`, the root Firebase service-account JSON, caches and local logs) were deliberately excluded from the commit.
- **Validation** `python -B tools/project/build_repo_map.py` regenerated the map and `python -B tools/project/build_repo_map.py --check` passed. `python -B tools/project/check_workspace.py` returned the same pre-existing rename errors, none naming the new image. `git status --short` confirmed only the image, the map, the generator and this log were staged; the root Firebase key and `.work/` remained ignored.
- **Known gaps and risks** The render is a planning reference only. The current `Module2_Tab` App Settings page does not yet use the sidebar layout shown here, so the image must not be read as a screenshot of implemented behaviour. It is a binary asset of about 1.05 MB; it is not referenced from a Markdown document yet.
- **Rollback and recovery** Delete `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png`, revert the `build_repo_map.py` entry and the regenerated `REPOSITORY_MAP.md`, and remove this entry. No application source, configuration, database, patient record or deployment state is affected.

## 2026-12-18 - Module 2 App Settings sidebar redesign and local WSLg launch

- **Date, time and author** 2026-12-18 01:08:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, implementing the owner's supplied **Modern AMAR General Settings Interface** redesign and launching the kiosk UI locally under WSLg for review.
- **Changed paths** Modified `.gitignore`, `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/README.md`, `tools/project/capture_module2_screens.py`, `tools/project/build_repo_map.py`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/REPOSITORY_MAP.md` and this log. Added `Module2_Tab/icons/{bell,info,moon,sun,users}.svg` and the focused `artifacts/screenshots/module2/2026-12-18/` gallery (seven PNGs and `README.md`). No Pi release, source manifest, website, gateway or cloud deployment was changed.
- **What changed** `page_preferences` now matches the supplied General Settings reference: a **Settings** heading and subtitle, a pale fixed six-category sidebar (**General**, **Notifications & Alerts**, **Media**, **Data & Records**, **Users & Access**, **About**) with outline icons, subtle dividers, clear active teal highlight and **Back** anchored at its bottom, beside a white rounded right card that owns the only vertical scrollbar. The shared taskbar and footer behavior on other pages are unchanged. There is no `1 of 3` / `Next` control. The existing preference state, handlers and persistence are preserved and mapped honestly: **General** has **Weight & Height Station** / **Configure**, the System / Light / Dark theme segments, interface language, text size and the master **Sound Feedback** switch; **Notifications & Alerts** has volume and the ten function switches; **Media** has camera quality and audio language; **Data & Records** has **Open Patient Records** and the local-records note; **Users & Access** keeps the consent/accounts note; **About** shows the real `VERSION` and the **Developer options** disclosure. All six pages are built once in a `Gtk.Stack` with a 200 ms cross-fade, the outer page scroll is disabled only on App Settings, and the active category is retained across theme/language rebuilds. CSS transitions (160-240 ms) cover buttons, dropdowns, switches, segmented controls and cards, and are omitted together with the stack transition when `gtk-enable-animations` is false. `kiosk_flow.py` now asserts the sidebar/Back, no outer scroll, all six categories, persistent Sound Feedback switch, category switching, About/Developer options reveal, and the segmented Dark theme button. The capture driver records each category and the expanded About state and parks the pointer/hides tooltip popups for a clean expanded capture. WSLg validation launched the real App in a 1024 x 600 decorated window with isolated demo data under `~/.amar-ui-demo` and auto-opened App Settings after the splash.
- **Why needed** The owner supplied `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png` and requested the App Settings page match its fixed sidebar, independently scrollable content card, bottom Back button, removal of pagination, restrained reduced-motion-aware animation and preserved global header/settings behavior, then asked to see the UI locally in WSL for testing.
- **Why this decision** Prebuilding all categories avoids destroying controls and handlers when switching categories; keeping the existing handlers and `store.put("preferences", ...)` preserves every persisted value. Reusing one right-card `ScrolledWindow` with outer scrolling disabled gives a single vertical scroll owner while keeping the sidebar and Back fixed. `Gtk.Stack.show_all()` is called before selecting the restored category because GTK3 ignores `set_visible_child_name()` before the stack pages are shown; this was caught by the dark-theme probe showing General content under an About highlight and fixed. System theme remains alongside Light/Dark as a three-segment control because it is an existing setting. CSS transitions reuse GTK3's native transition support and are gated by the existing GTK animation setting instead of adding a framework. Data & Records uses only real existing actions/notes rather than fabricated mockup fields. The WSLg demo is an isolated local test harness that seeds no patient data, does not touch the real `~/.local/share/amar-tab` database, and is not part of the shipped source.
- **Validation** `python -B -m py_compile Module2_Tab/app.py Module2_Tab/widgets.py Module2_Tab/tests/kiosk_flow.py tools/project/capture_module2_screens.py tools/project/build_repo_map.py` passed. `powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/project/run_checks.ps1 -Only tab` ran Module 2 offline tab workflows: 87 tests OK. Under WSL2 Ubuntu 26.04 (Python 3.14.4, GTK 3.24.52, PyGObject 3.56.2, Xvfb 1024 x 600), `kiosk_flow.py` passed: `PASS: 1024x600 fullscreen, primary touch targets, keyboard/input visibility, offline registration, gated measurements, consent, notes, review, queue, history, recovery, 23 interface languages, native keyboards, glyphs and persistent theme.` The modified capture driver asserted 1024 x 600 for all 58 PNGs in a temporary WSL run; the seven App Settings captures were inspected and retained in `artifacts/screenshots/module2/2026-12-18/` (`settings.png` matches the reference layout, all six categories render, expanded About shows the real Exit kiosk mode action without a tooltip overlay). WSL probes rendered dark, Larger-text and reduced-motion states: `palette(..., animations=False)` has no transitions, `app.animations` was False and the stack transition type was `NONE`; resizing to 1024 x 560 made the Alerts card scroll (`upper 416 > page 406`) while outer upper equalled page (`494`), and the restored About category stayed selected after a Dark-theme rebuild. The WSLg window (`~/.amar-ui-demo`) was verified with `xwininfo` as 1024 x 600 and an X11 capture showed App Settings General rendered live. `python -B tools/project/build_repo_map.py --check` was current and `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 374 local links, 778 repository-map files). `git diff --check` was clean apart from existing CRLF conversion warnings.
- **Known gaps and risks** No Pi synchronization, deployment or hardware acceptance was performed. Physical touch, panel rendering, camera, audio and buzzer checks remain open. New English copy falls back to English in the 22 non-English locale catalogues, matching existing missing-key behavior. Reduced motion was verified with animations disabled at launch; toggling the GTK setting while the app runs does not reload the CSS provider. The 1024 x 600 default fits General without scrolling and the right card scrolls when content overflows at smaller heights; the fixed 48 px touch targets and sidebar impose a practical minimum height around 555 px, so shorter-than-560 windows were not claimed. Dark/Larger renders and the 560 px scroll probe are temporary local evidence, not retained gallery PNGs. The WSLg demo window uses local harness overrides to stay at 1024 x 600 and allow closing; the shipped kiosk fullscreen behavior is unchanged.
- **Rollback and recovery** Revert the listed files, delete the five new SVG icons and the `artifacts/screenshots/module2/2026-12-18/` folder, remove the `.gitignore` exception and regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py`; rerun `py_compile`, `run_checks.ps1 -Only tab` and the WSL GTK `kiosk_flow.py`. Stop the local WSLg demo with `kill $(cat ~/.amar-ui-demo/launcher.pid)` and remove `~/.amar-ui-demo` if no longer wanted. No patient data, Pi runtime state, Firebase rules, deployment manifests or releases were changed.

## 2026-12-18 - App Settings heading hierarchy follow-up

- **Date, time and author** 2026-12-18 01:14:45 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to differentiate the right-card heading from its row sub-headings.
- **Changed paths** `Module2_Tab/widgets.py`, `artifacts/screenshots/module2/2026-12-18/settings*.png` (seven refreshed captures) and this log.
- **What changed** `.prefs-section-title` is now `1.72em`/`1.86em` (large) weight 800, the section subtitle is `0.94em`/`1.0em`, and `.prefs-row-title` is `0.96em`/`1.0em` weight 700 with the existing muted row subtitle. This raises the card heading to roughly 27.5 px at default size against roughly 15 px row titles, matching the reference proportions while keeping all controls and rows unchanged.
- **Why needed** The card heading and row sub-headings were too close in visual weight and size in the 1024 x 600 render.
- **Why this decision** Typography scale alone separates the heading hierarchy without adding new copy, colors, widgets or settings; the existing divider still groups the header and rows.
- **Validation** WSL2 Xvfb probe at 1024 x 600 rendered General and Notifications & Alerts and reported every category card `upper 446 / page 446` with no outer scroll; refreshed captures were regenerated by the full 58-image capture driver and the seven `settings*.png` files copied to the gallery. `kiosk_flow.py` passed with `PASS: 1024x600 fullscreen, primary touch targets, keyboard/input visibility, offline registration, gated measurements, consent, notes, review, queue, history, recovery, 23 interface languages, native keyboards, glyphs and persistent theme.` The WSLg demo was restarted at 1024 x 600 for live review.
- **Known gaps / risks** Same as the prior entry; no Pi, physical touch, audio, camera or buzzer verification was performed.
- **Rollback / recovery** Revert the `.prefs-section-title`, `.prefs-section-sub` and `.prefs-row-title` values in `Module2_Tab/widgets.py`, regenerate the gallery captures with `tools/project/capture_module2_screens.py`, and revert this entry. No state or persisted data changed.


## 2026-12-18 - General Settings cards, Add New Patient form and touch keyboard redesign

- **Date, time and author** 2026-12-18 08:55:11 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, implementing the owner's supplied General Settings card render and Add New Patient keyboard reference while preserving all existing settings, patient, validation, draft and routing behavior.
- **Changed paths** Modified `Module2_Tab/app.py`, `Module2_Tab/widgets.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/README.md`, `tools/project/capture_module2_screens.py`, `tools/project/build_repo_map.py`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/planning/ui/README.md`, `docs/planning/ui/module2-tab/Modern AMAR General Settings Interface.png` (refreshed supplied card-layout reference), `docs/development/REPOSITORY_MAP.md` and this log. Added `Module2_Tab/icons/{chevron-right,circle,enter,female,phone,smile,user}.svg`, `docs/planning/ui/module2-tab/AMAR Add New Patient Keyboard Screen.png`, and the refreshed/added 18 December gallery captures (`settings*.png`, `registration.png`, `letter-keyboard.png`, `keyboard.png`, `edit-patient.png`) with updated `artifacts/screenshots/module2/2026-12-18/README.md`. An untracked duplicate `docs/planning/ui/module2-tab/AMAR General Settings Interface.png` was byte-identical (SHA-256 `fb1ed216...ad1c9`) to the canonical `Modern AMAR General Settings Interface.png` and was discarded. No Pi release, source manifest, website, gateway or cloud deployment was changed.
- **What changed** **General** in App Settings now uses a compact full-width teal banner with a pale-teal icon container, white title/description and a clipped tonal Cairo wave accent over the inner card, followed by five individually separated white preference cards with pale-teal icon containers, teal outline icons, title/description and right-aligned controls: **Weight & Height Station** with **Configure** + gear + chevron, **Display Theme** System/Light/Dark segments, **Interface Language**, **Text Size** and **Sound Feedback**. CSS padding/gaps were tightened so General fits without right-card clipping at 1024 x 600; existing preference state, handlers, persistence, notifications, all six categories, theme system and reduced-motion handling are preserved. **Add New Patient** and **Edit patient** now render a top-left chevron **Back** beside the heading, **Full name** (`Enter patient name`), side-by-side **Age in years** (`Enter age`) and **Phone (optional)** (`Enter phone number`) with leading user/calendar/phone outline icons, three 48 px **Male**/**Female**/**Other** sex option cards with outline icons and a pale-teal selected state, and the existing optional **Patient photo** and portrait preview flow. The duplicate footer **Back** is hidden only for `register`/`edit`; **Save patient** / **Save changes** stays in the footer. Field labels remain accessible names, placeholders carry the reference hints, the store still accepts every `SEXES` value, and draft persistence, validation, camera return and Save/Back routing are unchanged. A reveal helper scrolls the focused field clear of the keyboard while keeping the footer save action visible. The `Keyboard` class was rewritten with Gboard-style separated rounded rows for Latin (`qwertyuiop` + Backspace, indented `asdfghjkl` + teal Enter, Shift + `zxcvbnm` + `.` + Hide keyboard, `?123`, comma, wide Space labelled with the active language, smiley punctuation key and teal Done), numeric layouts for Age/Phone (digits 1-0, `+`, Backspace, Enter, Done), symbols/punctuation modes, native-script rows for the other 22 languages, accessible names for icon keys, `set_focus_on_click(False)`, working Shift/`?123`/`ABC`/punctuation/Backspace/Space/Enter advance/Done/Hide keyboard and dark-theme styling. `kiosk_flow.py` and the capture driver now find fields by accessible name or placeholder, click the **Male** sex card and assert field order/placeholders, side-by-side age/phone, sex card heights, top Back, Shift/Space/Backspace/symbol/Enter-advance/numeric/Done-hide behavior and persisted sex selection.
- **Why needed** The owner supplied the card-based General Settings render and the Add New Patient keyboard reference and requested working implementations that match those layouts while preserving the global header, sidebar, navigation and all existing settings and patient workflows.
- **Why this decision** Reusing existing GTK controls, handlers and the preference/registration stores avoids changing persistence or access rules; keeping accessible names on entries and Sex cards preserves automation and screen-reader clarity while visible hints match the reference. Hiding the duplicate footer Back only on the patient form gives the reference top Back without disturbing other screens, and keeping the real footer **Save patient** accessible while the keyboard is open preserves the required workflow even though the reference artwork omits the footer. The keyboard's right-hand row-three key is **Hide keyboard** (using the bundled chevron) instead of the reference's blank space so every functional key requirement is met, and native-script rows retain all 23 languages. The duplicate General Settings PNG was removed because its bytes were identical to the already-tracked canonical file. No new framework or mockup-only setting was added, and existing 160-240 ms CSS transitions remain gated by `gtk-enable-animations=false`.
- **Validation** `python -B -m py_compile Module2_Tab/app.py Module2_Tab/widgets.py Module2_Tab/tests/kiosk_flow.py tools/project/capture_module2_screens.py tools/project/build_repo_map.py` passed. `tools/project/run_checks.ps1 -Only tab` passed all 87 Module 2 unit tests. Under WSL2 Ubuntu 26.04 (Python 3.14.4, GTK 3.24.52, PyGObject 3.56.2, Xvfb 1024 x 600), `Module2_Tab/tests/kiosk_flow.py` passed: `PASS: 1024x600 fullscreen, primary touch targets, keyboard/input visibility, offline registration, gated measurements, consent, notes, review, queue, history, recovery, 23 interface languages, native keyboards, glyphs and persistent theme.` The capture driver completed 58 PNGs at 1024 x 600; the refreshed 11-capture gallery was inspected against both supplied references. The earlier WSL probe reported General content `upper=446/page=446` with no right-card scrollbar; a dark/Larger probe rendered the patient form, numeric keyboard and General category at 1024 x 600 with active field and footer save visible. `python -B tools/project/build_repo_map.py --check` reported current; `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 375 local links, 790 repository-map files); `git diff --check` was clean apart from existing CRLF line-ending warnings. Temporary WSL probe PNGs and the `AMAR General Settings Interface.png` duplicate are not retained.
- **Known gaps and risks** No Pi synchronization, deployment or hardware acceptance was performed; physical touch glass, panel rendering, camera, audio, buzzer and Pi link checks remain open. The 18 December probes and captures are offscreen WSL evidence, not physical tab validation. New English copy falls back to English in the 22 non-English locale catalogues, matching existing behavior. Reduced motion was verified through CSS generation/earlier `gtk-enable-animations=false` probe; toggling the GTK setting while running still requires relaunch. The compact Sex cards expose **Male/Female/Other** per the supplied reference while stored legacy records may still contain `Prefer not to say`; no existing data was migrated or deleted. The gallery's four patient captures use fictional driver data.
- **Rollback and recovery** Revert the listed source, test, documentation, reference-image and map changes, delete the seven new SVG icons and the four new 18 December patient captures, restore `artifacts/screenshots/module2/2026-12-18/README.md` to its prior settings-only version and regenerate `docs/development/REPOSITORY_MAP.md` with `python -B tools/project/build_repo_map.py`; rerun `py_compile`, `run_checks.ps1 -Only tab`, the WSL GTK `kiosk_flow.py` and `check_workspace.py`. Restore the pre-update `Modern AMAR General Settings Interface.png` from the prior commit if the older sidebar-only reference is needed. No patient records, runtime databases, credentials, source manifests or Pi release state were modified.


## 2026-12-18 - Deploy Module 2 App Settings, Add New Patient and keyboard update to the zero 2 w tab

- **Date, time and author** 2026-12-18 12:59:05 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to push the redesigned Module 2 source to the now-available Raspberry Pi Zero 2 W tab.
- **Changed paths** Modified `docs/planning/IMPLEMENTATION_STATUS.md` and this log only in the repository. Device-only changes: Module 2 release `/home/pi/.local/share/amar-tab-releases/712f00bc8656c55593a2` (110 source files), `/home/pi/Desktop/AMAR_Tab` switched from release `207c45cd19cbb6b6dedf`, and the kiosk `app.py` process restarted; no source manifest, runtime database, configuration, website, gateway or cloud file was edited.
- **What changed** The current `Module2_Tab` source tree was synchronized through Module 1 at `192.168.137.88` to the tab at `10.73.1.25:22` using the same source file rules and per-file SHA-256 verification as `Module2_Tab/sync.py`; the release reported `110 source files match /home/pi/Desktop/AMAR_Tab; release 712f00bc8656c55593a2`. The release symlink was switched atomically, the old `app.py` pid 1045 was terminated, and `kiosk/start-app.sh` relaunched the new app as pid 1937 with `lightdm` active. A 1024 x 600 physical-tab `grim` capture after restart showed the real home screen with the new release, then virtual touch injection navigated through **Device & System Settings** and **System Settings** to the new **General Settings** card layout and opened **Add New Patient** where the new Gtk keyboard rendered. Temporary verification helpers and screenshots on the tab and laptop were removed after inspection.
- **Why needed** The owner reported the Pi Zero 2 W was available and asked for the pending App Settings card redesign and Add New Patient/keyboard changes to be pushed to it.
- **Why this decision** Reusing the existing Module 2 sync file rules, SHA-256 verification and atomic release-symlink switch keeps prior releases available under `~/.local/share/amar-tab-releases/` for rollback and avoids touching private SQLite data or `~/.config/amar-tab`. Restarting only `app.py` lets the kiosk launcher reload the python source without stopping LightDM/labwc/display configuration. Direct `module2.local` did not resolve from the laptop because the tab remains on Module 1's access point, so the established Module 1 jump path was used.
- **Validation** Push reported `110 source files match /home/pi/Desktop/AMAR_Tab; release 712f00bc8656c55593a2`; after restart, `pgrep` showed `/usr/bin/python3 /home/pi/Desktop/AMAR_Tab/app.py` as pid 1937, `readlink -f /home/pi/Desktop/AMAR_Tab` returned `/home/pi/.local/share/amar-tab-releases/712f00bc8656c55593a2`, `systemctl is-active lightdm` returned `active`, and physical-tab 1024 x 600 `grim` captures showed the home screen, the new General Settings layout, and the Add New Patient form with the new keyboard. Repository-side checks from the preceding entry remain current; this deployment changed no source files.
- **Known gaps and risks** Verification used virtual injected touch events and offscreen compositor captures, not a complete true finger-on-glass, camera, audio, buzzer or field acceptance session; remaining physical checks stay open. The tab's local clock read 17 December 2026 18:5x IST during the restart (the host timezone is Asia/Calcutta), so its RTC/clock state was not altered by this deployment. Because the tab was live, an active session may have existed during verification; no patient record was deliberately created, edited, saved, deleted or synced by the deployment. Earlier releases including `207c45cd19cbb6b6dedf` remain available on the tab.
- **Rollback and recovery** Repoint `/home/pi/Desktop/AMAR_Tab` to `/home/pi/.local/share/amar-tab-releases/207c45cd19cbb6b6dedf` (or another previous release) and restart the `app.py` process so `start-app.sh` relaunches it; revert the implementation-status update and this log entry locally and rerun `python -B tools/project/check_workspace.py`. No private patient data, configuration, manifest, Firebase rule or other component release was changed by the deployment.

## 2026-12-18 - Diagnose Module 3 link and bench-test the fitted platform weight

- **Date, time and author** 2026-12-18 14:27:00 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to find why the USB-connected Module 3 station was not connecting to Module 1 and to test weight with the newly fitted platform.
- **Changed paths** Modified `Module3_Scale/tests/BENCH.md` and this log. Device-only changes: one ESP32 hardware reset for diagnostics, tare/calibration cycles on `COM7`/station flash, a `CLEAR` ending with `needs_tare`, and a restart of `immortals-module1` to check automatic station reconnect. Added a temporary laptop config directory under `C:\Users\HP\AppData\Local\Temp\opencode\amar-tab-config` for `check_station.py`; no repository credentials or manifests changed.
- **What changed** The station was inspected over `COM7` at 115200 and through Module 1's authenticated `live` and `scale` operations. Initially the station reported `wifi=down mode=1 ip=- host=10.73.1.1:8890 link=none status=4`, while Module 1's AP (`Immortals-Module1`, `imm-ap0` 10.73.1.1/24) and port 8890 listener were healthy. A hardware reset restored Wi-Fi association (DHCP 10.73.1.15, RSSI about -78 dBm), TCP link, and `Weight station joined over Wi-Fi`; `Module3_Scale/tests/check_station.py` passed online, height and INFO checks. A deliberate Module 1 service restart reconnected the station in about 3 seconds. During the weight test, an empty-platform `TARE` saved and the 193 g reference gave about +49,500 counts; `CAL 0.193` saved `cpk=256849.734` counts/kg and reported 0.193 kg. Repeat unloading and reloading was not repeatable: raw drifted by hundreds of thousands of counts, repeated 193 g placement showed negative and jumping readings (-0.24 to +0.09 kg, later -1.065 kg), and even empty raw drifted about 15,000 counts/s after removal. `CLEAR` was issued to prevent false `ready` weight values; final state is station online, weight `needs_tare` (`kg=null`, `ws=3`), height `ready` around 91–94 mm with `mount=0`. Detailed measurements are in `Module3_Scale/tests/BENCH.md`.
- **Why needed** The owner reported the station was not connecting to Module 1 and placed a platform over the load cells for a weight test. The link failure and the platform/load-cell repeatability needed actual hardware evidence rather than source-only tests.
- **Why this decision** Resetting the ESP32 and verifying through Module 1's own authenticated station path checked the real deployed transport instead of modifying firmware speculatively. Clearing calibration after observing non-repeatable and negative readings keeps the station in `needs_tare` so Module 2/Module 1 cannot accept a false calibrated weight; the previous calibration was already incomplete (`cpk=0`). No source change was made to the working Wi-Fi/Module 1 path, avoiding a firmware redeploy while the mechanical fixture is still unstable.
- **Validation** Serial COM7 telemetry at 115200 showed `HX711 input=B gain=32`, live `w/d` lines and `Wi-Fi up 10.73.1.15` plus `Station link to 10.73.1.1:8890`. Module 1 journal recorded `Weight station joined over Wi-Fi` after reset and again after `sudo systemctl restart immortals-module1`. `python Module3_Scale/tests/check_station.py --app-dir Module2_Tab --config <temporary config>` passed `station online`, `weight`, `height`, `height value` and `INFO command` checks, and a final run after `CLEAR` passed with `weight: needs_tare`, `height: ready 92 mm` and `ws=3, hs=6, kg=null`. Serialized `INFO` showed `ws=6`/`kg=0.193` right after calibration, then instability; final `INFO` shows `ws=3`, `hs=6`, `kg=null`, `tare=0`, `cpk=0`. `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 375 local links, 790 repository-map files, 0 errors); `git diff --check -- docs/development/development.md Module3_Scale/tests/BENCH.md` reported no whitespace errors (only existing LF/CRLF conversion warnings).
- **Known gaps and risks** Weight is **not verified and currently unusable**: the fitted platform/mount or bridge wiring is mechanically/electrically unstable under load, and the platform may be preloading or binding the cells. Calibration was cleared and the 193 g reference must be removed if still present; re-tare/calibrate only after the fixture and wiring are repaired, with centre/corner checks and a second known mass. Height is `ready` as a raw distance (`mount=0`) and has not been verified against a ruler target. The Wi-Fi link is at weak RSSI (~-78 dBm); the firmware's stale/disconnected Wi-Fi state may require a reset until root cause is confirmed. No code fix, Pi source sync or persistent staffing/patient data change was made.
- **Rollback and recovery** Revert the `Module3_Scale/tests/BENCH.md` section and this log entry locally and rerun `python -B tools/project/check_workspace.py`; delete the temporary `amar-tab-config` directory if desired. Device state is already safely cleared (`CLEAR`) with weight `needs_tare`; if an older calibration record is needed, restore it only from the recorded pre-test values or rerun tare/calibration after mechanical repair. No patient records, secrets, source manifests or deployment sources were changed.

## 2026-12-18 - Diagnose tab speech queue and add automatic Module 1 clock alignment

- **Date, time and author** 2026-12-18 15:24:04 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, investigating why Module 2 tab speech stayed "Queued for offline processing" and implementing the owner's requested automatic clock check/correction when the tab reconnects to Module 1.
- **Changed paths** Modified `Module1_v2/module1.py`, `Module1_v2/tests/test_module1.py`, `Module1_v2/MODULE1.md`, `Module2_Tab/store.py`, `Module2_Tab/link.py`, `Module2_Tab/media.py`, `Module2_Tab/instruments.py`, `Module2_Tab/encounters.py`, `Module2_Tab/app.py`, `Module2_Tab/tests/test_tab.py`, `Module2_Tab/README.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log. The `Module2_Tab/app.py` edit is limited to passing the store clock helpers into `Hardware`; the other pre-existing uncommitted UI edits in `app.py`, `widgets.py`, `README.md`, planning docs and screenshots were left untouched. No commit, push, Pi source sync or deployment was performed.
- **What changed** Root-cause investigation on the live field unit found the tab clock about 18 hours behind Module 1: the Zero 2 W has no RTC and NTP was not syncing. Tab captures were timestamped before Module 1's session `started_at`, so `Store._event` created no capture jobs and audio remained local without speech work; manually setting the tab clock to Module 1 UTC immediately restored upload and speech processing. Module 1 `live` now returns its current UTC time in `time` (timezone-aware ISO 8601). Module 2 estimates its clock offset from the midpoint of the `live` request/response round trip and persists it as `clock_sync` in `kv`; `Store.now()` and `Store.clock_ms()` provide aligned timestamps for new sessions, events, audio chunks, camera stills and IR temperature readings. On each successful `live`, `Store.sync_clock` compares the measured offset with the stored offset and, when it changes by at least one second, shifts timestamps on unreleased local sessions, tab-authored local events, pending capture requests and the active audio journal before requeueing captures that now fall inside the Module 1 session. Already acknowledged captures, released records and Module 1 sensor-authored measurement timestamps are preserved; legacy input measurements with Module 1 sensor timestamps are marked with a sentinel so they are not shifted. In-flight capture jobs are deferred to the next sync rather than changing their idempotent request digest mid-flight, and local capture jobs rejected with "outside session" are requeued with corrected timestamps and their original event IDs. `Hardware` and `Guide` now use the aligned store clock for freshness checks, and camera/audio/measurement event paths carry their capture clock offset so later corrections apply to the correct fields. Docs describe the `live.time` contract and automatic correction behavior.
- **Why needed** The owner reported that tab speech stayed queued, and requested that if the tab clock is behind and records are captured, reconnecting to Module 1 should automatically check the delay and fix recorded timestamps where possible. The manual clock fix proved the speech path itself worked, but without automatic correction a tab boot without RTC/NTP leaves captures unusable and audio without speech jobs.
- **Why this decision** Adding `time` to the existing `live` reply is backward-compatible and uses the already-polled connection rather than a new protocol operation or credentials. Measuring with a round-trip midpoint gives a bounded offset estimate without requiring NTP or internet access. Storing the applied offset per session/event row makes reconciliation idempotent across polls and restarts, while limiting shifts to unreleased/local tab-authored data and preserving acknowledged or Module 1-authored timestamps follows the offline-first and immutable-record requirements. Deferring in-flight jobs avoids breaking Module 1's event-ID/digest idempotency contract, and reusing existing event IDs keeps retries safe.
- **Validation** Earlier live diagnosis against Module 1 (`192.168.137.88`, deployed `/home/pi/Desktop/Immortals_Monitor_v2`, `immortals-module1.service` active, TLS API `127.0.0.1:8741` working) confirmed Module 1 `speech_test.py doctor` passed, real Hindi and old Bengali WAV validation produced transcripts, and after manually setting the tab clock to Module 1 UTC a fresh Bengali recording (`IMM-20261203-408DF0F0-00002`, session `a7a59ef8-4113-41f6-8083-230d2b6f1e18`) uploaded two audio chunks, completed both speech jobs (`bn`), created transcript captures and reached `uploaded` on the tab; the live transcript did not match the suggested phrase, and temporary test sessions/files were removed. Local validation after the safeguard edits: `python -m py_compile Module2_Tab/store.py Module2_Tab/link.py Module2_Tab/media.py Module2_Tab/instruments.py Module2_Tab/encounters.py Module2_Tab/app.py Module1_v2/module1.py` passed; `python -m unittest discover -s Module1_v2/tests -p "test_module1.py"` ran 32 tests OK (3 skipped), including a new assertion that `live` includes parseable UTC `time`; `python -m unittest discover -s Module2_Tab/tests` ran 93 tests OK, including new tests for clock-behind correction and requeue, clock-ahead rejected-capture recovery, restart with persisted offset, in-flight deferral until next sync, legacy sensor measurement preservation, audio journal correction and `Workers.poll` applying `live.time`; `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& 'tools/project/run_checks.ps1' -Only workspace,patient,tab"` reported Workspace navigation passed, Patient v2 cross-module tests passed and Module 2 offline tab workflows passed (93 tests OK); `python -B tools/project/build_repo_map.py --check` reported "Repository map is current."; `git diff --check` reported no whitespace errors, only existing LF/CRLF conversion warnings. A WSL `kiosk_flow.py` attempt did not run because the available display `:0` is 1920 x 1080 and the test asserts a 1024 x 600 viewport; no 1024 x 600 Xvfb was available, so the full GTK flow was not rerun in this pass.
- **Known gaps and risks** The safeguard is implemented and unit-tested locally but is not synchronized to or verified on the physical tab/Module 1 yet. Automatic correction on a real skewed tab boot, live speech transcription after automatic correction, and the behavior of the tab's persisted offset across power loss/manual clock changes still need a device deployment and field test. The older pre-fix tab recordings that remain local-only were not altered on the device; their recovery depends on deploying this source and reconnecting. `kiosk_flow.py` was not rerun in this pass because of the WSL viewport mismatch. No clinical, cloud, gateway or field acceptance is claimed.
- **Rollback and recovery** Revert the listed source, test, documentation and log changes locally (preserving unrelated uncommitted UI edits), rerun `python -B -m py_compile` on edited modules and `tools/project/run_checks.ps1 -Only workspace,patient,tab`, and regenerate `docs/development/REPOSITORY_MAP.md` if paths change. On a device, point the Module 2 release symlink back to the previous release and restart the kiosk, and restore the previous Module 1 source if the additive `live.time` field must be removed; the new `sessions.clock_ms` and `events.clock_ms` SQLite columns are additive and old code ignores them, while `clock_sync` can be removed from `kv` if a clean clock state is needed. No patient data, credentials, source manifests, Firebase rules or releases were changed by this work.

## 2026-12-18 - Deploy clock alignment and cloud-time source to Module 0, Module 1 and Module 2

- **Date, time and author** 2026-12-18 16:43:08 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to update all available Pis with the pending source changes.
- **Changed paths** Modified `Module0_v2/source-sha256.json`, `Module1_v2/source-sha256.json` and this log in the repository. Device-only changes: Module 0 `/home/module0/Desktop/Immortals_Receiver_v2` synchronized (14 source files) and `immortals-receiver-v2` restarted; Module 1 `/home/pi/Desktop/Immortals_Monitor_v2` synchronized (25 source files) and `immortals-module1` restarted; Module 2 release `/home/pi/.local/share/amar-tab-releases/4d6d099c896ee7217a53` (110 source files) and `/home/pi/Desktop/AMAR_Tab` switched to it with `app.py` running. The deployment included the concurrent uncommitted cloud-time, Module 2 UI/settings and documentation changes already present in the working tree together with the clock-alignment safeguard. No commit or push was performed.
- **What changed** The working tree was pushed with the existing component sync rules and per-file SHA-256 verification. Module 0 was synchronized and restarted at 16:33:08 IST; Module 1 was synchronized and restarted at 16:33:52 IST. A concurrent workspace sync then updated the documentation and restarted both services again at 16:35:00 IST; final processes were active on both. Module 2 was switched to release `4d6d099c896ee7217a53` through the Module 1 jump path and the kiosk `app.py` process was running as pid 7367 with `lightdm` active. Module 0 persisted `cloud_time` at `2026-12-18T11:05:00+00:00`; Module 1 persisted `cloud_time` with `time` `2026-12-18T11:05:00.019911+00:00`, `offset_s` `-1.512147` and `cloud_synced` `true`. On the physical tab, the new app measured and persisted `clock_sync` with `offset_s` `234.943` at `11:08:30` UTC (the tab's local clock was about 3 minutes 55 seconds behind Module 1). Three recent local audio captures from `08:49` UTC became `uploaded` (`Saved to Firebase`, `clock_ms` `234943`, capture job `done=1`, no attempts/error) after the automatic correction, and no pending jobs remained; 18 older local audio captures from 12-17 December stayed local. A live request from the tab returned Module 1 time `2026-12-18T11:11:15.593586+00:00` with `time_cloud_synced` `true` while the tab's local clock read `11:07:20` UTC.
- **Why needed** The owner reported that all Pis were available and asked for them to be updated; the preceding entry recorded the clock safeguard as uncommitted and undeployed. This also tested the automatic correction on the real skewed tab clock and verified cloud-time propagation from Module 0 through Module 1 to the tab.
- **Why this decision** Using the existing `sync.py` source rules, manifests, per-file SHA-256 checks and atomic release symlink switch keeps previous releases and private runtime data/config untouched. Deploying Module 0 first, then Module 1, then Module 2 allowed cloud time to propagate before the tab aligned. Restarting only `app.py` lets the kiosk loop reload the new release without stopping LightDM/labwc or display configuration.
- **Validation** `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& 'tools/project/run_checks.ps1' -Only patient,gateway,tab"` passed: Patient v2 cross-module tests (17.65 s), Module 0 gateway sync tests (2.24 s) and Module 2 offline tab workflows (99 tests OK, 4.2 s). Read-only `sync.py` verification reported `Module0_v2: 14 source files match module0.local`, `Module1_v2: 25 source files match 192.168.137.88` and `110 source files match /home/pi/Desktop/AMAR_Tab; release 4d6d099c896ee7217a53`. `systemctl is-active` returned `active` for `immortals-receiver-v2`, `immortals-module1` and `lightdm`; `pgrep` showed `/usr/bin/python3 /home/pi/Desktop/AMAR_Tab/app.py` as pid 7367. The tab live check returned `time` and `time_cloud_synced` as above; tab SQLite showed `clock_sync` offset `234.943` and three previously local audio events now `uploaded` with `clock_ms=234943` and `Saved to Firebase`, with zero pending jobs. `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 375 local links, 790 repository-map files, 0 errors), `python -B tools/project/build_repo_map.py --check` reported the map current, and `git diff --check` on the changed manifests/log reported no whitespace errors (only existing LF/CRLF conversion warnings). An initial Module 0 restart through `pi_admin.run(..., sudo=True)` failed with `sudo: no password was provided`; it was retried successfully with a stdin-fed base64 password helper and verified active.
- **Known gaps and risks** The real tab applied the measured offset and requeued three recent audio captures, but a fresh spoken phrase transcription after automatic correction was not run in this deployment because no new operator speech was recorded; the earlier manual-clock live Bengali test remains the speech-path evidence. Eighteen older local audio captures from closed 12-17 December sessions remain local and were not recovered. The tab's OS clock still reads about 235 seconds behind; alignment is applied inside the tab store rather than by changing the system clock. Concurrent workspace work was active during the deployment, so the final synchronized source includes those concurrent cloud-time, UI and documentation changes. No commit, push, Firebase rule change or clinical/field acceptance is claimed.
- **Rollback and recovery** Repoint `/home/pi/Desktop/AMAR_Tab` to the previous release `/home/pi/.local/share/amar-tab-releases/712f00bc8656c55593a2` and terminate the `app.py` process so the kiosk loop relaunches it. For Module 0/1, revert the source files to their previous versions and restart `immortals-receiver-v2`/`immortals-module1`; the additive `clock_ms` tab columns and `cloud_time`/`clock_sync` settings are backward-compatible, and `git diff`/`git show HEAD` retain the previous source and manifests. Rerun `python -B tools/project/check_workspace.py` after any repository rollback. No patient records, credentials, configuration files or Firebase rules were edited by this deployment.

## 2026-12-18 - Fix cloud image originals and finalize cloud-time, history and deleted-patient sync

- **Date, time and author** 2026-12-18 16:55:19 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's report that images were not reaching the cloud, completing the cloud-time and cloud-to-tab propagation work.
- **Changed paths** `Module0_v2/{README.md,main.py,patient_common.py,patient_gateway.py,source-sha256.json,tests/test_gateway_sync.py}`, `Module1_v2/{MODULE1.md,module1.py,module1_links.py,patient_common.py,patient_sender.py,source-sha256.json,tests/test_module1.py,tests/test_patient_flow.py}`, `Module2_Tab/{README.md,app.py,encounters.py,instruments.py,link.py,media.py,store.py,tests/test_tab.py}` and this log. For `Module2_Tab/app.py` and `Module2_Tab/README.md` only the clock-alignment edits are included; unrelated concurrent UI, icon, screenshot, planning-document and tool changes remain uncommitted. Device changes: Module 0 and Module 1 source synchronization (14 and 25 files) and service restarts; existing gateway inbox originals changed from mode `0600` to `0640`; queued image retries cleared; Module 2 release `4d6d099c896ee7217a53` remains deployed and was verified.
- **What changed** Root cause of the missing cloud images: Module 1 uploaded originals over SFTP into `/home/immortals-media/originals`, where the restricted `sftp-server` account created files mode `0600` owned by `immortals-media`; the gateway service runs as `module0`, which is only a member of the `immortals-media` group, so `patient_images.original()` raised `PermissionError` and the original stayed queued while Firestore metadata had already uploaded. `Media.send_original` now runs `chmod 0640` on the staged remote part before the atomic rename, and `PatientGateway.publish_media` sets cloud-published inbox files to `0640`. The image worker warning now includes the exception detail, and the Module 1 SFTP test asserts the final group-read permission. This change set also includes the cloud-time chain (Module 0 HTTPS `Date` fetch and persisted `cloud_time`, `time_request`/`time_response` with `cloud_synced`, Module 1 authenticated `time` op and `live.time`/`time_cloud_synced`), Module 2 once-per-boot/connection clock alignment with persisted fallback and fallback-to-cloud resync, idempotent discard for forgotten patients, termination of permanent deleted-patient jobs, history-preserving directory pruning, and background cloud-history polling for directory patients. Patient identities, session IDs, original capture times, nulls, quality labels, waveform gaps and idempotent retry contracts were preserved.
- **Why needed** The owner reported images were not sent to cloud even though the tab showed the image as uploaded. The metadata reached Firestore but the Storage original never uploaded because of the file permission mismatch. Earlier work also needed cloud-derived time on the tab and cloud history/deleted-patient reconciliation across Module 0, Module 1 and Module 2.
- **Why this decision** Reusing the existing SFTP inbox and adding a minimal group-read mode (`0640`) fixes the real gateway read failure without moving credentials, changing cloud storage paths or weakening the inbox directory's group-only access. Keeping the original file name, SHA-256 readback and atomic rename preserves the existing idempotent delivery contract. Keeping cloud credentials on Module 0 and serving time over the existing Zigbee and TLS links preserves the offline-first architecture. Existing patient timestamps and released records were not rewritten to recover historical local-only captures.
- **Validation** Local: `python -m unittest discover -s Module0_v2/tests -p "test_*.py"` passed 23 tests; `python -m unittest discover -s Module1_v2/tests -p "test_*.py"` passed 80 tests with 4 platform skips; `python -B -m unittest discover -s Module2_Tab/tests -p "test_*.py"` passed 99 tests; `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 375 local links, 790 repository-map files, 0 errors). On Module 1, `python3 -m unittest tests.test_module1.HubTests.test_bulk_gateway_original_and_repeated_transfer -v` passed against the real OpenSSH SFTP subsystem, and a production `Media.send_original` re-upload changed the remote file from `0600` to `0640` with a matching SHA-256 readback. On the devices: `run_sync.py m0` reported 14 source files match and `run_sync.py m1` reported 25 source files match; both services were active. Module 0 `sync_state` held a persisted `cloud_time` and `/api/readings` reported the cloud connected; Module 1 persisted `cloud_time` with `cloud_synced=true` and answered authenticated `time` and `live` with `cloud_synced`/`time_cloud_synced=true`; its outbox had 43 uploaded rows including one image capture. Module 0 had zero pending `image_uploads` and zero `media_publish` rows. The captured injury image reading exists in Firestore, and Firebase Storage bucket `immortals-3.firebasestorage.app` contains `patients/.../images/device-<event>` with 377,040 bytes, `image/jpeg`, and metadata `kind=injury`, `session_id`, `captured_at`, `operator`, `caption` and `sha256` matching the manifest. Module 2 on release `4d6d099c896ee7217a53` persisted `clock_sync` offset `234.943`, had no unresolved jobs, had the stale deleted-patient open job terminated with `done=-2`, hid the deleted patient while preserving encounter history, and populated `remote_history` for directory patients.
- **Known gaps and risks** One older local-only image from a closed, already-released 12 December session remains local on the tab because its capture time preceded that session's clock-skewed Module 1 start; released records were not rewritten, and that historical image was not recovered. A fresh physical camera capture was not repeated during this deployment; the existing captured image was used for the upload verification, while the production SFTP permission path was verified by re-upload. Module 2 displays the latest cloud history entry on the patient profile but does not download or display cloud image originals directly. The tab's OS clock is still not stepped; timestamps use the persisted application-level aligned clock. Concurrent Module 2 UI, icon, screenshot, planning-document and tool changes remain uncommitted and are not part of this fix.
- **Rollback and recovery** Revert the listed source and log paths (or this commit) and re-sync Module 0 and Module 1 with the previous source, then restart `immortals-receiver-v2` and `immortals-module1`; manifests must only be reverted together with an actual source sync. The previous Module 2 release is `/home/pi/.local/share/amar-tab-releases/712f00bc8656c55593a2`; repoint `/home/pi/Desktop/AMAR_Tab` and restart `app.py` to roll back the tab. The new `clock_ms` columns and `cloud_time`/`clock_sync` settings are additive and ignored by older code. Existing inbox files can remain `0640`; do not restore `0600` unless intentionally disabling gateway image uploads. No patient data, credentials, Firebase configuration or cloud records were deleted or rewritten by the recovery.

## 2026-12-19 - Update Module 1 power distribution with single AC inlet and 4S BMS pinout

- **Date, time and author** 2026-12-19 23:51:22 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode, at the owner's request to update the Module 1 power distribution schematic for the supplied 4S 40 A balance BMS board.
- **Changed paths** `docs/hardware/MODULE1_MAIN_WIRING.md`, `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`, `docs/hardware/MODULE_WIRING_GUIDE.pdf` and this log.
- **What changed** Added a proposed single-AC-inlet power path for Module 1: 16.8 V CC/CV charger branch and 24 V / 5 A SMPS branch from one fused/switched/earthed AC inlet; 4S 40 A balance BMS pad connections (B−, B1, B2, B3, B+, common P+/P−); 4S 14.8 V, 5,200 mAh owner-confirmed pack; MBR4045PT common-cathode diode-OR feeding the four converter branches; charger reverse-current test with series Schottky or 24 V relay fallback; updated the missing-parts table, pick lists, battery-only, recharging, INA219 and bench bring-up sections; regenerated both Module 1 and combined wiring PDFs.
- **Why needed** The owner confirmed the pack, charger and BMS and provided the BMS board pin image, then asked for the power distribution schematic to be updated. The prior guide assumed an external charger and battery-only converter feed and did not show BMS balance/common-port wiring or automatic AC loss transfer.
- **Why this decision** A diode-OR using the existing MBR4045PT avoids sourcing a changeover relay, switches from SMPS to battery without a coil, and prevents source cross-feed. Wiring the charger and load to common-port P+/P− follows the 4S 40 A board; putting the charger ahead of the INA219 shunt keeps charging current out of the 3.2 A-rated board. All new power-path content is marked proposed and untested because no hardware was assembled or measured.
- **Validation** `python -B tools/project/build_wiring_pdf.py --module 1` and `python -B tools/project/build_wiring_pdf.py` passed after fixing unsupported heading/list blocks in the new section; `python -B tools/project/check_workspace.py` passed (8 components, 45 documents, 375 local links, 790 repository-map files, 0 errors); `git diff --check` on the edited Markdown and log reported only the existing LF/CRLF conversion warning. No hardware test was performed.
- **Known gaps and risks** The single-AC power path, diode-OR thermal behaviour, charger reverse-current protection, BMS balance wiring, AC mains enclosure/fuses/terminal block, heatsinks, charger current limit and pack label remain unverified. Fused AC inlet, AC terminal block, DC fuse holders/fuses, heatsinks, and the optional relay are not in the 10 December inventory; the third MBR4045PT is now proposed for the diode-OR, so Module 1 actuator clamps still need verified onboard clamps or another suitable stock diode. The INA219 3.2 A limit, XL4015 12 V droop near pack cutoff, toggle-switch DC rating, Pi 5 5 A source and BMS actual pad markings all still need bench confirmation.
- **Rollback and recovery** Revert the changes to `docs/hardware/MODULE1_MAIN_WIRING.md`, both PDFs and this log entry, then rerun `python -B tools/project/build_wiring_pdf.py --module 1`, `python -B tools/project/build_wiring_pdf.py` and `python -B tools/project/check_workspace.py`. No source code, manifests, devices, credentials or patient data were changed.

## 2026-12-24 - Connect pilot revision and supporting engineering documents

- **Date, time and author** 2026-12-24 15:33:34 (Asia/Calcutta, UTC+05:30), Codex.
- **Changed paths** `AMAR-Connect` gitlink and its standalone code, tests, branding, guides and log listed in `AMAR-Connect/docs/development.md` on 24 December. Parent changes include `docs/README.md`, `docs/planning/{IMPLEMENTATION_STATUS,AMAR_PROJECT_DOSSIER}.md`, `docs/hardware/AMAR_Module1_Wiring_and_Pin_Mapping.md`, `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md`, `docs/development/organization/2026-12-24-supporting-documents.json` and this log. The previously pending `docs/hardware/MODULE1_MAIN_WIRING.md`, `MODULE-1_WIRING_GUIDE.pdf` and `MODULE_WIRING_GUIDE.pdf` changes are preserved with the 19 December OpenCode entry above.
- **What and why** The owner requested a simpler staff pilot, persistent sign-in until explicit sign-out, revised public pages, consistent navigation and branding, per-visit transcripts, photo editing and professional patient reports. The independent site implements these against the existing Firebase services. The owner asked to publish both main branches and exclude sensitive material. The two existing root drafts are now supporting references under planning and hardware, linked from the docs index. Preserved their originals under the ignored local backup folder `connect-20261224-source-documents`. Omitted private network and access details in the published copy.
- **Decision** Preserve the separate deployable website, owner-approved pilot scope, patient and event identity, consent controls, offline device architecture and previous hardware work. Keep the master and current wiring guide authoritative. Updated status distinguishes this local pilot validation from the prior release. The move record contains checksums of the published documents.
- **Checks** On Windows, `python -B tools/project/build_repo_map.py`, `python -B tools/project/check_workspace.py` and its `--record docs/development/organization/2026-12-24-supporting-documents.json` run passed for 8 components, 47 documents, 379 local links, 793 mapped files and both moves. Used UTF-8 for the master plan after the console default encoding failed. Both staged diff checks passed. Reviewed outgoing paths and added text for private material, including the previous two website commits, PNG metadata and extracted wiring PDF content (18 and 29 pages, no attachments). The web password autocomplete string was benign.
- **Website evidence** Node 26.13.1 `npm.cmd run check` passed lint, typecheck, 35 tests and the optimized build. All 12 tests in `node --test tests/firestore.rules.test.mjs` passed using local Firebase emulators after correcting missing history fallback, revoked scope handling and a first-page-only test assertion. The split-image test reported nonfatal listener warnings. Chrome verified 27 responsive route checks, approval decisions, patient editing, browser restarts, cookie renewal and explicit two-tab sign-out. Poppler and pypdf checked synthetic report layout, portrait embedding and multilingual visit data. The website entry records intermediate failures, resolutions and local evidence.
- **Known gaps** Implemented but not fully verified. No Pi synchronization, production Firebase changes, live clinical sign-in, physical speech capture or electrical bench checks. Professional credentials and extended enrollment remain deferred for the requested pilot. The pre-existing power design remains proposed.
- **Recovery** Revert the parent change relative to `1c9bc15` and coordinate the website rollback to `defdb0b`. Use the move record and local source backup to recover original drafts if required. The 19 December entry covers the wiring PDFs. Preserve device releases and all clinical, media and staff data.

## 2026-12-25 - Grant administrator full AMAR Connect access including PDF export and publish main branches

- **Date, time and author** 2026-12-25 00:20:43 +05:30 (Asia/Calcutta, UTC+05:30), Antigravity, at the owner's request to check uncommitted AMAR Connect updates, fix the administrator `"This record does not have complete export authorization."` PDF download failure so the administrator has full access, and push everything to GitHub `main`.
- **Changed paths** `AMAR-Connect` submodule gitlink (updated from `defdb0b` through `43c102a` to `287a7da` on `AMAR-Connect` `main`, covering `README.md`, `docs/{PATIENT_HISTORY,STAFF_ACCESS,development}.md`, `src/lib/staff.ts`, `src/server/{clinical,operations}.ts`, `src/app/api/staff/{operations,patients/[id]}/route.ts`, `src/app/dashboard/{page.tsx,operations/page.tsx}`, `src/components/{app-shell,staff-admin}.tsx` and `tests/{staff.test.ts,firestore.rules.test.mjs}`), plus parent `docs/planning/{IMPLEMENTATION_STATUS,AMAR_WEBSITE_ARCHITECTURE}.md` and this log, published together with the previously staged 19/24 December parent documentation, wiring PDF, move-record and repository-map updates listed in the two preceding entries.
- **What changed** In `AMAR-Connect`, added `fullAdmin(staff)` and `intakeRoles` (`['device_operator', 'super_admin']`) so active administrators (`super_admin`) have unrestricted `canExport = true` and `POST /api/staff/patients/[id]` PDF report export across every registered patient (including Module 0 gateway-created patients with no `patient_grants` or `patient_scopes`, multi-site patients and records with legacy `profile_details`), unrestricted portrait upload across multi-site or unscoped patients (`editableSite`), and full access to `/dashboard/operations` and `/api/staff/operations` (`Intake & devices`) across all registered sites, patients and active devices, with **Intake & devices** and **Recent measurements** surfaced in the administrator navigation and overview. Clinician grant/export rules, operator site scoping, session/MFA checks, closed Firestore/Storage client rules and `staff_audit` logging remain intact. Completed the interrupted parent `AMAR` publication by staging the updated `AMAR-Connect` gitlink alongside the verified 24 December parent documentation/map/wiring changes and pushing both `AMAR-Connect` `main` and `AMAR` `main` to GitHub.
- **Why needed** The earlier 24 December session pushed `AMAR-Connect` (`43c102a`) and staged the 11 parent documentation/map/wiring files without staging the `AMAR-Connect` gitlink or committing/pushing `AMAR` `main`, and on the deployed website an administrator attempting to download a patient PDF report hit `403 scope: "This record does not have complete export authorization."` because `clinicalRecord()` still required per-patient `patient_grants` and `patient_scopes` with `export: true` even for `super_admin`, while `/dashboard/operations` also excluded `super_admin`.
- **Why this decision** Scoping the bypass strictly to active `super_admin` via `fullAdmin(staff)` satisfies the owner's requirement that the administrator have full access across `AMAR Connect` without relaxing doctor export consent checks or auditability (`report.release`, `record.read`, `media.attach` and `intake.*` remain logged in `staff_audit`). Publishing `AMAR-Connect` `main` first and then committing its exact gitlink in the parent `AMAR` repository keeps the standalone Vercel deployment root and complete workspace clone synchronized.
- **Validation** Pre-edit full workspace baseline `./tools/project/run_checks.ps1` passed all runnable suites on Windows (Workspace navigation: 8 components, 47 documents, 379 local links, 793 repository-map files; Module 0 baseline: 22 tests; Patient v2 cross-module: passed; Module 0 gateway sync: passed; Module 2 offline tab: passed; Speech model-free: passed; Website: 35 unit tests, lint, typecheck and build; Module 1 baseline skipped on Windows `fcntl`). After the administrator full-access fix: `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,website"` passed ESLint, `tsc --noEmit`, 35 unit tests and the Next.js 16.4.6 production build; `npm.cmd run test:rules` with portable Node 26.13.1 and Java 21 (`jdk-21.0.13+9-jre`) passed all 13 Firebase Auth, Firestore and Storage emulator tests including `an active administrator has full PDF export, portrait and intake access without per-patient grants`; `python -B tools/project/build_repo_map.py --check` reported current; `python -B tools/project/check_workspace.py --record docs/development/organization/2026-12-24-supporting-documents.json` passed with zero errors; secret/privacy scan across all outgoing diffs found no credentials, private IPs or patient data; and `git diff --check` passed in both repositories. Failed checks and resolution: direct `& .\scripts\with-node.ps1` hit the Windows PowerShell execution policy and `-File run_checks.ps1 -Only workspace,website` passed a single comma string instead of an array; rerunning via `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command` succeeded.
- **Known gaps and risks** Status is **Implemented but not fully verified** against live production clinical acceptance. Verification used local unit tests, production Next.js builds and local Firebase emulators with synthetic fixtures; Vercel deploys `AMAR-Connect` automatically from GitHub `main` so live browser PDF export can be confirmed once the rollout finishes. No Pi hardware, device source manifests, Firebase rules or stored cloud records were modified.
- **Rollback and recovery** Revert the new `AMAR-Connect` commit back to `43c102a` (or `defdb0b` if rolling back the 24 December pilot update as well) and revert the parent `AMAR` commit back to `1c9bc15`, keeping append-only log history. No database, Storage or credential migration is required.

## 2026-12-25 - Enable PDF report downloads for doctors, clinical experts, centre users and all authorized roles

- **Date, time and author** 2026-12-25 00:45:23 +05:30 (Asia/Calcutta, UTC+05:30), Antigravity, at the owner's follow-up request: "also lets docators and evveeryhone donald the pdf report" and "after the fix push everyhting to github main".
- **Changed paths** `AMAR-Connect` submodule gitlink (`287a7da` -> `0e8f617` on `AMAR-Connect` `main`, covering `README.md`, `docs/{PATIENT_HISTORY,STAFF_ACCESS,development}.md`, `src/lib/staff.ts`, `src/server/{administration,clinical,http,staff}.ts`, `src/app/api/staff/{media/[id]/[image],patients/[id]}/route.ts`, `src/components/{patient-admin,staff-admin,staff-operations}.tsx` and `tests/firestore.rules.test.mjs`), plus parent `docs/planning/{IMPLEMENTATION_STATUS,AMAR_WEBSITE_ARCHITECTURE}.md` and this log.
- **What changed** In `AMAR-Connect`, enabled direct PDF report downloads (`canExport: true` and `POST /api/staff/patients/[id]` across all active `roles`) for active doctors and clinical experts (both without a grant and under any active narrowed grant), active centre users (`device_operator`) for patients at their assigned sites or unscoped gateway records, and active administrators (alongside public `/demo` visitors on fictional fixtures). Added a compact **PDF** download action to each patient row in `StaffOperations` (`Intake & devices`), authorized active `device_operator` sessions on `GET /api/staff/media/[id]/[image]` for assigned-site and unscoped gateway records so embedded report photos render cleanly, simplified `StaffAdmin` and `addGrant` so narrowed grants no longer block or reject PDF export, and updated `requireSession`/`session`/`privatePage` to accept `Role | readonly Role[]`.
- **Why needed** The owner requested that doctors and everyone else—not only administrators—be able to download the patient PDF report without being blocked by `"This record does not have complete export authorization."`, and that everything be pushed to GitHub `main`.
- **Why this decision** Exporting the exact authorized `report` view assembled by `clinicalRecord()` allows every active authorized staff member to download PDF reports immediately while preserving section/visit narrowing on limited clinician grants, revocation denial, site isolation for centre users, clinical-only edit/delete endpoints (`reviewRoles`), closed direct browser Firestore/Storage rules, and `report.release` / `media.read` audit logging in `staff_audit`.
- **Validation** On Windows with portable Node 26.13.1 and Java 21 (`jdk-21.0.13+9-jre`), `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,website"` passed ESLint, `tsc --noEmit`, all 35 unit tests and the Next.js 16.4.6 production build across all 20 routes. `npm.cmd run test:rules` passed all 13 Firebase Auth, Firestore and Storage emulator tests, verifying direct PDF export for un-granted doctors, clinical experts, narrowed-grant doctors, assigned-site and gateway-record centre users (with embedded image bytes and out-of-site/non-export denial), revoked-grant denial, and full administrator access. `python -B tools/project/build_repo_map.py --check`, `python -B tools/project/check_workspace.py` (8 components, 47 documents, 379 local links, 793 repository-map files, 0 errors), and `git diff --check` in both repositories all passed. Failed check and resolution: an initial `tsc --noEmit` check reported `TS2345` passing `readonly` `roles` to `session`; widening `role?: Role | readonly Role[]` in `src/server/staff.ts` and `src/server/http.ts` resolved it.
- **Known gaps and risks** Status remains **Implemented but not fully verified** for live clinical production acceptance. All checks ran locally against synthetic fixtures and Firebase emulators; Vercel deploys `AMAR-Connect` automatically from GitHub `main`. No Pi devices, source manifests, Firebase rules, credentials or stored patient records were altered.
- **Rollback and recovery** Revert `AMAR-Connect` from `0e8f617` to `287a7da` and revert the parent `AMAR` commit back to `6cdfeb3`, preserving append-only log history. No database, Storage or credential migration is required.

## 2026-12-25 - Temporarily disable AMAR Connect SMS 2FA and redesign minimalist production login UI

- **Date, time and author** 2026-12-25 02:06:08 +05:30 (Asia/Calcutta, UTC+05:30), Antigravity, at the owner's request: "remove the 2fa message code login disabale it for now keep it as fiture update and make the login form more minimalistic profetional and production ready remopve teh extra texta like will stay for login etc etc remove all those" and "after complition test and push eveuything to github main".
- **Changed paths** `AMAR-Connect` submodule gitlink (`0e8f617` -> `ae6daef` on `AMAR-Connect` `main`, covering `docs/{STAFF_ACCESS,development}.md`, `scripts/bootstrap-staff.ts`, `src/app/{globals.css,login/page.tsx}`, `src/components/{public-site,staff-login}.tsx`, `src/lib/staff.ts` and `tests/{staff.test.ts,firestore.rules.test.mjs}`, with `src/components/phone-verification.tsx` preserved unchanged), plus parent `docs/planning/{IMPLEMENTATION_STATUS,AMAR_WEBSITE_ARCHITECTURE}.md` and this log. Cloud configuration: `multiFactorConfig` set to `{ state: 'DISABLED', factorIds: [] }` on Firebase project `immortals-3` (root and `staff-staging` tenant), with non-sensitive before/after snapshots stored under ignored `.work/backups/amar-connect-mfa-20261225/`.
- **What changed** In `AMAR-Connect`, gated two-step SMS phone verification behind `STAFF_PHONE_MFA_ENABLED = false` in `src/lib/staff.ts` (`needsPhone(role, byRequest, enabled = STAFF_PHONE_MFA_ENABLED)`) and `scripts/bootstrap-staff.ts`, keeping `src/components/phone-verification.tsx` and the future-update MFA logic intact and tested. Redesigned `/login` (`src/components/staff-login.tsx` and `src/app/globals.css`) into a clean, minimalist `400px` production card with a compact segmented `Clinical` / `Centre` / `Admin` switcher, portal heading, `Work email` and `Password` fields with `Forgot password?` inline on the password label row, primary `Sign in` button, `or` divider, `Continue with Google`, and minimal footer links (`Create account` / `Use invitation`), removing all extra helper and persistence text ("You’ll stay signed in on this browser. Sign out before leaving a shared device.", "New here? Sign in with Google or create an account to request access.", and per-role subtitle copy). Disabled `multiFactorConfig` on Firebase Identity Platform (`immortals-3` root and `staff-staging`) while preserving all 3 existing production users' enrolled phone numbers intact for future re-activation.
- **Why needed** The owner directed that SMS 2FA code verification be disabled for now (kept for a future update) and that the login form be minimalist, professional and free of extra explanatory prose. Because all 3 existing production Firebase Auth accounts had phone MFA enrolled while project-level `multiFactorConfig.state` was `ENABLED`, disabling MFA at both the application and Identity Platform project config layers was required so Firebase Auth issues ID tokens directly without SMS challenges.
- **Why this decision** Using `STAFF_PHONE_MFA_ENABLED = false` alongside Firebase `multiFactorConfig.state = 'DISABLED'` preserves `phone-verification.tsx` in the repository and preserves every user's enrolled phone numbers in Firebase Auth—verified first on `staff-staging` with a synthetic probe account (`has idToken: true, has mfaPendingCredential: false`, enrolled phone retained) and confirmed by post-update readback (`3 of 3` production phone enrollments preserved).
- **Validation** On Windows with portable Node 26.13.1 and Java 21 (`jdk-21.0.13+9-jre`), `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,website"` passed ESLint, `tsc --noEmit`, all 35 unit tests (testing both `STAFF_PHONE_MFA_ENABLED === false` and `enabled = true` in `tests/staff.test.ts`), and the Next.js 16.4.6 production build across all 20 routes. `npm.cmd run test:rules` passed all 13 Firebase Auth, Firestore and Storage emulator tests. Interactive browser QA against `http://127.0.0.1:3127/login` passed all 7 desktop (`1280x800`) and mobile (`375x812`, zero horizontal overflow) checks across `Clinical`, `Centre`, `Admin`, `Create account`, `Reset password` and `Use invitation` with zero occurrences of the removed verbose helper/persistence/2FA strings. Post-QA clean `run_checks.ps1 -Only workspace,website`, `python -B tools/project/build_repo_map.py --check`, `python -B tools/project/check_workspace.py` (8 components, 47 documents, 379 local links, 793 repository-map files, 0 errors), and `git diff --check` in both repositories all passed. Failed checks and resolution: an initial `node -e` command hit PowerShell `-e` ambiguity in `with-node.ps1` (resolved via stdin `--input-type=module`), an initial unauthenticated staging probe lacked the web API key (resolved via in-memory Firebase Management API webApp config lookup without printing keys), and initial `next start` QA runs on ports 3125/3126 showed the unconfigured fallback because `NEXT_PUBLIC_FIREBASE_PROJECT_ID` was baked at build time (resolved by launching `next dev` with `demo-immortals` env vars on port 3127, followed by a clean production rebuild).
- **Known gaps and risks** Status remains **Implemented but not fully verified** for final clinical production cutover: two-step SMS MFA is intentionally disabled per owner direction and can be re-enabled in a future update by setting `STAFF_PHONE_MFA_ENABLED = true` and restoring `multiFactorConfig: { state: 'ENABLED', factorIds: ['phone'] }` on `immortals-3`. No Pi devices, source manifests, Firestore/Storage security rules, credentials or patient records were altered.
- **Rollback and recovery** Revert `AMAR-Connect` from `ae6daef` to `0e8f617`, restore `multiFactorConfig` from `.work/backups/amar-connect-mfa-20261225/before.json` on `immortals-3` root and `staff-staging`, and revert the parent `AMAR` commit back to `11a7ba2`, preserving append-only log history. All enrolled phone numbers remain intact.

## 2026-12-25 - Add AMAR Connect Redis caching, WebP auto-conversion, lazy loading, debounced search, directory portraits and stable multi-page refresh

- **Date, time and author** 2026-12-25 14:41:15 +05:30 (Asia/Calcutta, UTC+05:30), Antigravity, at the owner's request to enable lazy loading and automatic WebP conversion for all images, add Redis caching, debounce search boxes, show patient images in both the patient list and patient directory, fix the patient list fluctuating between 10 and 11 patients, and push everything to GitHub `main`.
- **Changed paths** `AMAR-Connect` submodule gitlink (updating from `ae6daef` on `AMAR-Connect` `main`, covering `.env.example`, `README.md`, `docs/{PATIENT_HISTORY,STAFF_ACCESS,development}.md`, `next.config.ts`, `package.json`, `package-lock.json`, `src/app/api/staff/{media/[id]/[image],operations,patients,patients/[id]}/route.ts`, `src/app/dashboard/operations/page.tsx`, `src/app/globals.css`, `src/components/{app-shell,patient-admin,patient-detail,patient-directory,public-site,staff-login,staff-operations,ui}.tsx`, `src/lib/{staff-client,use-debounced-value,use-patients}.ts`, `src/server/{administration,clinical,operations,patients,redis,staff,webp}.ts` and `tests/{cache-webp.test.ts,firestore.rules.test.mjs}`), plus parent `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md`, `docs/planning/IMPLEMENTATION_STATUS.md` and this log.
- **What changed**
  - Fixed the `10 <-> 11` patient count fluctuation in `AMAR-Connect/src/lib/use-patients.ts`: `directory()` pages 10 patients per request, and `readDirectory()` previously called `setResult` after page 1 (`10` patients) during every 30-second background poll and window `focus` refresh before page 2 (`11` patients) arrived. Intermediate page streaming is now restricted to the initial load for a `refreshKey`, while background refreshes swap atomically once all pages finish.
  - Added `AMAR-Connect/src/server/redis.ts` (`ioredis@6.2.0` TCP `REDIS_URL`/`KV_URL`, serverless HTTP `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` / `KV_REST_API_*`, and a bounded 512-entry in-memory LRU fallback) caching authorized directory pages (`cachedDirectory`), clinical record reads (`cachedClinicalRecord`), intake lists (`cachedOperations`) and WebP media bytes (`cachedBytes`), with automatic versioned invalidation across patient, intake, staff and grant mutations and preserved `staff_audit` read logging on cache hits.
  - Added automatic WebP conversion (`sharp@0.35.5` in `src/server/webp.ts` + client Canvas WebP pre-conversion in `src/lib/staff-client.ts` + on-demand `?format=webp` / `Accept: image/webp` conversion in `GET /api/staff/media/[id]/[image]`), Next.js `images.formats: ['image/webp']` optimization in `next.config.ts`, and `loading="lazy"` + `decoding="async"` across public, shell, portrait and visit images.
  - Resolved latest authorized patient portraits in `directory()` and `operations()` and rendered circular lazy-loaded WebP `PatientAvatar` thumbnails (with initials fallback) across **Patient directory** list and grid views, **Recent measurements** on the dashboard overview, and **Patients at your sites** in **Intake & devices**.
  - Added `useDebouncedValue` (240 ms debounce, instant clear) across the **Patient directory**, **Transcripts**, and **Intake & devices** search boxes, and updated `tools/project/build_repo_map.py` and `docs/development/REPOSITORY_MAP.md` for the 4 new tracked files in `AMAR-Connect`.
- **Why needed** Multi-page patient directories (more than 10 patients, such as the live 11-patient dataset) briefly dropped back to 10 rows every 30 seconds or on tab focus, patient lists showed only initials instead of uploaded portraits, images were served unoptimized/eagerly in original PNG/JPEG formats, search boxes re-filtered on every keystroke, and repeated Firestore/Storage reads lacked a Redis caching layer.
- **Why this decision** Per-user, revision- and version-scoped Redis keys prevent cross-account data leaks while avoiding expensive key scans on writes, and the built-in in-memory fallback ensures zero-downtime deployment whether or not external Redis credentials are set in Vercel. Dual upload-time and read-time WebP conversion ensures both new uploads and existing Module 0 gateway JPEG/PNG originals render as WebP while keeping authenticated `private, no-store` routes intact.
- **Validation** On Windows with portable Node 26.13.1 and Java 21 (`jdk-21.0.13+9-jre`), `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& './tools/project/run_checks.ps1' -Only workspace,website"` passed workspace navigation (8 components, 47 documents, 379 local links, 797 repository-map files, 0 errors), ESLint, `tsc --noEmit`, all 37 unit tests (including `tests/cache-webp.test.ts`), and the Next.js 16.4.6 production build across all 20 routes. `npm.cmd run test:rules` passed all 13 Firebase Auth, Firestore and Storage emulator integration tests. Intermediate failed checks and resolutions: fixed ESLint `react-hooks/set-state-in-effect` in `use-debounced-value.ts` using a `0 ms` timer for clear, fixed `TS2322` `Buffer` widening in `operations.ts`, exposed `incr()` version counters through `get()` in `redis.ts` memory stores after `cache-webp.test.ts` caught `0 !== 1`, and added `hasCompleteImageContainer()` in `webp.ts` so real PNG/JPEG/WebP files convert on upload while the 4 MiB zero-padded `favicon.png` split-upload fixture in `firestore.rules.test.mjs` retains exact bytes.
- **Known gaps and risks** Status remains **Implemented but not fully verified** for live clinical production acceptance. Provisioning `REDIS_URL` or `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` in Vercel enables cross-instance Redis caching; when unset, each serverless instance uses the bounded in-memory LRU cache cleanly. No Pi devices, source manifests, Firebase rules, credentials or stored patient records were altered.
- **Rollback and recovery** Revert the new `AMAR-Connect` commit back to `ae6daef` and revert the parent `AMAR` commit back to `bfafb42`, preserving append-only log history. No database, Storage or credential migration is required.

## 2026-12-26 - Module 2 patient directory redesign and edit-patient portrait capture

- **Date, time and author** 2026-12-26 21:27:34 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to allow adding/changing a patient portrait from **Edit patient** as well as **Add New Patient**, redesign **Patient Records** toward the AMAR Connect patient directory with circular photos/initials and List/Grid views, validate locally with WSL/offscreen GTK tests, retain screenshots and push to GitHub `main`.
- **Changed paths** `Module2_Tab/app.py`, `Module2_Tab/encounters.py`, `Module2_Tab/store.py`, `Module2_Tab/widgets.py`, `Module2_Tab/locales/en.json`, `Module2_Tab/icons/list.svg`, `Module2_Tab/icons/search.svg`, `Module2_Tab/tests/test_tab.py`, `Module2_Tab/tests/kiosk_flow.py`, `Module2_Tab/README.md`, `tools/project/build_repo_map.py`, `tools/project/capture_module2_screens.py`, `artifacts/screenshots/module2/2026-12-26/` (11 PNG captures and README), `.gitignore`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/planning/AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`, `docs/development/REPOSITORY_MAP.md` and this log.
- **What changed**
  - **Patient Records / Choose Existing Patient directory** (`app.py::page_patients`, `widgets.py`): replaced the previous simple list with the AMAR Connect directory layout - heading, subtitle, live count pill (`Store.count_patients`), search entry with search icon, 48 px **List view** / **Grid view** toggle with teal active segment, **Refresh patient records** action, list column headings (**Patient & ID**, **Age & sex**), touch-friendly rows/cards, **Previous**/**Next** pagination and a centered empty state. Grid view auto-fits up to four columns at 1024 px using the same 225 px minimum card width. Each entry shows a 48 px circular avatar, name, stable ID or draft identity, age and sex, and chevron, with an accessible name like `Open patient record <name>, <identity>`. The patient profile header now shows the same 64 px circular avatar. Circular portraits are produced in pure GdkPixbuf (`circular_pixbuf`, `patient_avatar`) through an alpha mask and 3x3 supersampling, with initials fallback (`initials`) on three pale tones matching AMAR Connect's name derivation.
  - **Edit patient portrait** (`app.py::patient_form`, `encounters.py`, `store.py`): **Edit patient** now offers the existing optional **Patient photo** camera action and a 48 px circular preview below the sex row. Captures started from Edit patient use a distinct owner `portrait-edit:<patient_id>`, are titled **Patient photo** without document/consent-row capture, and show the edit subject (`name · identity`) in the context banner. **Use This Photo** keeps the pending portrait in app state (`edit_portrait`) without writing it; **Save changes** calls `Store.edit_patient(..., portrait=...)` to store `portrait:<resolved key>` (and `portrait_job:<register_job>` for unresolved `draft-<job>` keys so registration completion cannot overwrite the newer portrait). Saving other fields without a new photo keeps the existing portrait, the Module 1 `edit_patient` job request keeps its existing profile-only fields, and leaving the edit screen without saving discards the pending private copy (`discard_edit_portrait`).
  - **Locales, icons and tests**: added English strings to `locales/en.json` and `list.svg` / `search.svg` icons; extended `tests/test_tab.py` with portrait payload/persistence, draft-transfer and count tests; updated `tests/kiosk_flow.py` for accessible-name directory navigation, List/Grid switching and the Edit patient photo capture/save flow.
  - **Evidence and docs**: updated `tools/project/capture_module2_screens.py` to seed three fictional cached directory entries around the driver's own fixture draft, park the pointer before captures, capture directory list/grid/search/scrolled views and the full Edit patient photo flow, and added the new purpose entries and `2026-12-26` date to `tools/project/build_repo_map.py`. Added the 11-image [26 December gallery](../../artifacts/screenshots/module2/2026-12-26/README.md), `.gitignore` allowlist entries, and updates to `Module2_Tab/README.md`, `IMPLEMENTATION_STATUS.md` and `AMAR_DEVICE_APP_UI_WORKFLOW_SPEC.md`.
- **Why needed** The owner wanted parity with AMAR Connect's patient directory (circular portraits/initials, List and Grid views) and the ability to add or replace a patient's photo when editing an existing record rather than only during registration.
- **Why this decision** Keeping a separate `portrait-edit:` camera owner and app-level pending portrait preserves the existing registration, encounter media and camera-permission/consent flows while guaranteeing that an edit portrait is written only on explicit **Save changes** and is deleted if abandoned. Updating `portrait_job` for drafts keeps the newest portrait through gateway registration completion. Masking portraits at render time avoids new image dependencies on the Pi. New English strings were added only to the English catalog rather than inventing untranslated strings.
- **Validation** WSL Ubuntu 26.04 (Python 3.14.4, GTK 3.24.52, PyGObject 3.56.2): `python3 -B -m py_compile` clean on all edited Python files; `Module2_Tab` unit tests `python3 -B -m unittest discover -s tests -p "test_*.py"` ran 101 tests OK (99 before the new portrait/count tests); full `Module2_Tab/tests/kiosk_flow.py` passed under Xvfb `1024x600` (`DISPLAY=127.0.0.1:99 GDK_BACKEND=x11 NO_AT_BRIDGE=1`) including List/Grid, accessible-name navigation, pending edit portrait, Save persistence and 48 px row avatar. Windows `run_checks.ps1 -Only workspace,tab` passed Workspace navigation and Module 2 offline tab workflows (101 tests OK). Offscreen capture driver (`--capture pixbuf`) produced 64 PNGs in a temporary directory; 11 focused captures copied to `artifacts/screenshots/module2/2026-12-26/` and visually inspected (list, grid, search, empty state, edit form, review, edit preview, profile with initials/portrait). `python -B tools/project/build_repo_map.py` initially failed with `Missing purpose entry for tracked path: list`; added the new icon/screenshot/date purpose entries and reran successfully (map now 811 files, including all 14 new files). `python -B tools/project/check_workspace.py` passed with 0 errors (8 components, 47 documents, 381 local links, 811 repository-map files).
- **Known gaps and risks** Status is **Implemented but not fully verified** on the physical tab. No Pi source synchronization, deployment, physical touch, camera hardware, gateway or cloud testing was performed on 26 December. The new directory and edit-portrait English strings have no hand-authored translations in the other 22 locale catalogs yet and fall back to English. The historical last-encounter-date column is still not shown in directory rows. Existing offline registration, module sync and hardware acceptance gaps remain unchanged.
- **Rollback and recovery** Revert this commit back to `5a39261` (append-only log history retained), which restores the prior directory layout, edit form and capture driver; the change adds only additive portrait keys and a read-only count query, so no database migration is required. Physical device releases and manifests were not changed. Remove the `artifacts/screenshots/module2/2026-12-26/` gallery and its `.gitignore` lines if removing the evidence with the rollback.

## 2026-12-29 - Adopt dual-connectivity target architecture, add automatic transport selection and persistent prototype device ID

- **Date, time and author** 2026-12-29 14:11:20 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to read `docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md` and make it the target architecture, keep GSM disabled for now because the GSM module is not available yet and enable it later, make transport selection/sync automatic with no data loss, give the prototype field device a fixed persistent `device_id`, and test locally in WSL Ubuntu.
- **Changed paths** `Module1_v2/transport.py` (new), `Module1_v2/patient_sender.py`, `Module1_v2/patient_common.py`, `Module1_v2/main.py`, `Module1_v2/module1.py`, `Module1_v2/zigbee_config.json`, `Module1_v2/tests/test_dual_connectivity.py` (new), `Module1_v2/{MODULE1.md,README.md,ZIGBEE_PROTOCOL.md,VALIDATION.md}`; `Module0_v2/gateway_api.py` (new), `Module0_v2/patient_common.py`, `Module0_v2/patient_gateway.py`, `Module0_v2/main.py`, `Module0_v2/receiver_config.json`, `Module0_v2/tests/test_gateway_sync.py`, `Module0_v2/tests/test_gateway_api.py` (new), `Module0_v2/{README.md,ZIGBEE_PROTOCOL.md,VALIDATION.md}`; `docs/planning/{AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md,AMAR_MASTER_PROJECT_DOCUMENT_v2.md,AMAR_PROJECT_DOSSIER.md,IMPLEMENTATION_STATUS.md}`, `docs/development/REPOSITORY_MAP.md`, `tools/project/build_repo_map.py`, `docs/development/development.md`; `AMAR-Connect` standalone repo working tree (`src/server/clinical.ts`, `src/components/patient-directory.tsx`, `docs/development.md`; parent gitlink not committed).
- **What changed**
  - **Architecture docs:** marked `AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md` as the owner-adopted target architecture (v1.1, 29 December 2026) with Zigbee primary/enabled and GSM/LTE direct-IP fallback deferred and disabled by configuration until modem, SIM, WireGuard and Module 0 reachability are provisioned; recorded the dated phase status, shared v3 event contract (`request_id` as the stable event ID, `device_id` separate from radio `sender_id`) and no-relay/Module 0-only-Firebase-gateway constraint. Added the target architecture, automatic transport selection, persistent `device_id` and updated acceptance gaps to `AMAR_MASTER_PROJECT_DOCUMENT_v2.md` Sections 3, 6.4, 7.2 and 13; updated `IMPLEMENTATION_STATUS.md` (29 December 2026), `AMAR_PROJECT_DOSSIER.md` Section 15/16, component README/protocol/validation docs and `build_repo_map.py` purpose entries.
  - **Persistent prototype device ID (`AMAR-M1-PROTO-001`):** `Module1_v2/zigbee_config.json` sets `device_id`; `patient_common.py` in both components adds `device_code()` validation (3-64 chars, `[A-Za-z0-9][A-Za-z0-9._:-]*`) and additive `device_id` support in `profile()`/`validate_event()`; Module 1 `Store.ensure_device_id(default)` persists it once in SQLite `sync_state`, so later config changes do not split a unit's history. `PatientSender` attaches `device_id` to every event, patient profile and reading; `module1.py` captures it; `patient_gateway.py` preserves it in created patient/reading/session/latest/session Firestore documents and backfills missing cloud patient docs. Validation defaults a missing message `device_id` to the radio source for legacy compatibility and requires a reading's `device_id` to equal its envelope.
  - **Automatic transport selection (Module 1):** new `Module1_v2/transport.py` with `TransportUnavailable`, `Transport`, `ZigbeeTransport` (priority 1, enabled), `DirectIpTransport` (priority 2, disabled by default, bearer-token authenticated health/message calls, optional TLS) and `TransportManager` (priority ordering, bounded failure cooldown, recovery, throttled config refresh, status reporting). `PatientSender.run()` now uses the manager; after two unacknowledged attempts for one event it prefers the alternate enabled transport, while always reusing the durable outbox entry and original `request_id` so Module 0 idempotency prevents duplicates. Responses feed the existing `_received`/ACK path. `main.py` validates `device_id` and transport config (`direct_ip.token_file` required when enabled).
  - **Direct-IP gateway API (Module 0):** new `Module0_v2/gateway_api.py`, disabled by default in `receiver_config.json` (`bind_host: 10.88.0.1`, port `8788`, placeholder `token_file`, `allowed_senders`, optional TLS, body limit). Exposes authenticated `GET /api/gateway/v1/health` and `POST /api/gateway/v1/message` (`{"message": <v3 event>}`), enforces token/sender/body checks, and runs requests through the existing `validate_event` -> `PatientGateway.accept` -> durable outbox -> cloud-worker path via a thread-local synchronous response sink, returning `{"ok": true, "response": ...}`; the Zigbee receiver/response queue is unchanged. `main.py` owns the API lifecycle and reports `gateway_api` status in `/api/readings`.
  - **Tests:** added `Module1_v2/tests/test_dual_connectivity.py` (device-ID persistence/propagation, legacy fallback, validation separation, priority/failover/cooldown/recovery, direct-IP disabled default) and `Module0_v2/tests/test_gateway_api.py` (disabled default, bearer auth, sender/device rejection, localhost transport round-trip, duplicate `request_id` idempotency, device-ID persistence). Updated `Module0_v2/tests/test_gateway_sync.py` expected patient merge to include intentional `device_id` backfill.
  - **Website patient directory:** `AMAR-Connect/src/server/clinical.ts` carries `deviceId` in directory list rows; `AMAR-Connect/src/components/patient-directory.tsx` shows the device ID in row metadata and includes it in search with updated search label/placeholder. Website log updated separately.
- **Why needed** The owner adopted the dual-connectivity design as the target while GSM hardware is not yet available, required automatic transport choice/sync without data loss, and wanted a fixed prototype device identity persisted in the database so patient/device records can be filtered/viewed like production data.
- **Why this decision** Keeping the direct-IP path additive and disabled by default satisfies the target architecture without changing current Zigbee operation or requiring a GSM modem/SIM/WireGuard now. Persisting `device_id` once in local SQLite prevents a config edit from re-identifying one unit's history, while keeping radio `sender_id` preserves existing Zigbee addressing and legacy validation. Reusing the durable outbox, `request_id` and `PatientGateway.accept` gives one idempotent acceptance/cloud path for both transports and avoids a second gateway implementation or relay. Keeping direct IP out of Module 1's Firebase path preserves Module 0 as the sole Firebase gateway.
- **Validation** WSL Ubuntu 26.04 (`~/amar-wsl-venv/bin/python -m unittest discover -s tests`, synthetic data only): `Module1_v2` ran 85 tests in 9.088s, OK (skipped=3); `Module0_v2` ran 27 tests in 2.889s, OK. `python -B tools/project/build_repo_map.py` wrote `docs/development/REPOSITORY_MAP.md` (815 files) and exited 0; the 4 new files were marked intent-to-add (`git add -N`) so the tracked-file map includes them. `python -B tools/project/check_workspace.py` checked 8 components, 47 documents, 356 local links and 815 repository-map files with no errors from these changes, but exited 1 solely because of 12 pre-existing broken links to untouched deleted screenshot fixtures under `artifacts/screenshots/module2/` (documented below). Website checks: `tools/project/run_checks.ps1 -Only workspace,website` failed because the `npm.cmd`/`eslint.cmd` shim command path containing the workspace em dash was misparsed by `cmd.exe` (`'Recording\AMAR-Connect\node_modules\.bin\' is not recognized`), so the same checks were run directly with portable Node 26.13.1: `node node_modules/eslint/bin/eslint.js .` clean (exit 0), `node node_modules/typescript/bin/tsc6 --noEmit` clean (exit 0), `node --test tests/*.test.ts` 37 tests passed / 0 failed, `node node_modules/next/dist/bin/next build` succeeded across 20 routes (exit 0). `git diff --check` was not run due to the log update following validation; rerun after the final log append if needed.
- **Known gaps and risks** Status is **Implemented but not fully verified** for the local software path and **Not started / planned** for GSM/LTE hardware and network. No Pi source synchronization, deployment, modem/SIM/power/EMI bench, WireGuard tunnel, Module 0 public reachability, real GSM/LTE traffic, media transfer over the tunnel, Firebase/cloud upload or field failover acceptance was performed on 29 December 2026. `direct_ip` and `gateway_api` remain disabled in config; `source-sha256.json` manifests were not changed. Pre-existing unrelated working-tree deletions under `artifacts/screenshots/module2/` (260 files) were left untouched and cause the workspace checker's missing-screenshot links. The website `npm.cmd run check` shim failed in this workspace path; direct Node invocations passed.
- **Rollback and recovery** Revert these working-tree changes (and reset the intent-to-add index entries for the 4 new files if uncommitted); no database migration is required because `device_id` is additive and `sync_state` storage is new, and both new transports stay disabled by default. Revert the two `AMAR-Connect` website files to return the directory to name/ID search only; website changes are uncommitted in the standalone checkout. Existing releases, Pi deployments and manifests were not modified.
- **Follow-up check resolution** `git diff --check` initially reported trailing double-spaces on three added header lines of `docs/planning/AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md`; the trailing spaces were trimmed and `git diff --check` then passed with exit 0 in both the parent repository and `AMAR-Connect`.

## 2026-12-29 - Backfill existing Firebase patient records with prototype device ID

- **Date, time and author** 2026-12-29 14:21:28 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to update the patients currently in the database with the new device ID and add the device ID in the Firebase database.
- **Changed paths** Firestore project `immortals-3`, database `(default)`: 86 documents under `patients` and patient subcollections `monitoring`, `readings`, `sessions`, `transcripts` and `care_events` (11 `patients` documents, 11 `monitoring` documents, 33 `readings`, 24 `sessions`, 5 `transcripts`, 2 `care_events`), plus `docs/development/development.md` and `AMAR-Connect/docs/development.md`; private backup at `.work/backups/firestore-device-id-20261229/before-device-id.json` (ignored, not pushed).
- **What changed** Set `device_id` to `AMAR-M1-PROTO-001` on every existing production patient document and every device-generated subcollection document listed above. Before migration, 10 of 11 patient documents carried `device_id: "0013A200408DF0F0"` and one had no `device_id`; all existing subcollection documents carried `0013A200408DF0F0`. Patient IDs, names, ages, sex, `sender_id` radio addresses, `profile_changes` staff-edit documents and all other fields were left unchanged; `staff-staging` database and schema/rules were not modified.
- **Why needed** Existing Firestore patients predated the persistent prototype device identity and showed the old radio address as `device_id` (or no device ID), so the new website device search/filter and production device attribution would not recognize them as the prototype field unit.
- **Why this decision** Updating only the additive `device_id` field preserves historical patient IDs and radio `sender_id` transport identity, avoids rewriting staff-edit audit records that are not device-originated, and allows exact rollback from the saved per-document before-state backup. Production `(default)` was targeted because it holds the owner's live patient directory; preview `staff-staging` remains separate.
- **Validation** Dry-run before migration: 86 target documents, 11 patients/11 monitoring/33 readings/24 sessions/5 transcripts/2 care_events; before values as above. Backup saved for all 86 document paths; applied 86 batched `device_id` updates via the Firebase Admin service account; post-write scan confirmed all 86 documents now carry `AMAR-M1-PROTO-001` and no old or missing values remain in those collections. `AMAR-Connect` checks from the same day remained passing (37 tests, lint, TypeScript and Next.js build).
- **Known gaps and risks** No Pi deployment, source synchronization, gateway/local SQLite migration or `staff-staging` migration was performed. Firestore security rules, Storage, credentials and schema were not changed. Website cached directory entries expire after the existing short cache TTL on new reads.
- **Rollback and recovery** Restore the `device_id` values recorded per document path in `.work/backups/firestore-device-id-20261229/before-device-id.json` (old `0013A200408DF0F0`, or delete the field for the one patient where `existed` was false). All changes are additive to Firestore documents; no code or database schema rollback is required.

## 2026-12-29 - Move Zigbee to Raspberry Pi 5 GPIO UART, document Module 0/Module 1 pin maps, reserve A7670C LTE pins

- **Date, time and author** 2026-12-29 15:00:13 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to switch both Module 1 and Module 0 Zigbee serial links from the USB/CP2102 carrier to Raspberry Pi 5 GPIO UART, test locally in WSL, document the new pin maps for both modules (no physical circuit built yet), reserve Module 1 pins for the attached Robocraze/SIMCom A7670C 4G LTE module, evaluate whether that module can work, and finalize the circuit/code so it can be enabled after purchase.
- **Changed paths** `Module0_v2/{main.py,receiver_config.json,README.md}`, `Module0_v2/tests/test_receiver_config.py` (new); `Module1_v2/{main.py,module1_sensors.py,transport.py,module1_config.json,zigbee_config.json,MODULE1.md,README.md}`, `Module1_v2/tests/test_module1.py`; `docs/hardware/MODULE0_GATEWAY_WIRING.md` (new), `docs/hardware/MODULE1_MAIN_WIRING.md`, `docs/hardware/AMAR_Module1_Wiring_and_Pin_Mapping.md`, `docs/hardware/README.md`, `docs/hardware/figures/pi5-module1-header.png`, `docs/hardware/MODULE_WIRING_GUIDE.pdf`, `docs/hardware/MODULE-1_WIRING_GUIDE.pdf`; `docs/architecture/HARDWARE_INTERFACES.md`; `docs/planning/{AMAR_DUAL_CONNECTIVITY_IMPLEMENTATION_PLAN.md,IMPLEMENTATION_STATUS.md}`; `docs/development/{development.md,REPOSITORY_MAP.md}`; `tools/project/build_repo_map.py`.
- **What changed**
  - **Module 0 gateway UART:** `receiver_config.json` and `main.py` `DEFAULTS['port']` now use `/dev/ttyAMA0` (UART0 GPIO14/15) instead of the CP2102 USB by-id path; USB-specific listener/lock wording became radio/serial wording. Added `test_receiver_config.py` checking the default/file `/dev/ttyAMA0` port, 115200 baud and disabled `gateway_api`.
  - **Module 1 Zigbee UART and pin relocations:** `zigbee_config.json` and `main.py` `ZIGBEE_DEFAULTS['port']` now use `/dev/ttyAMA4` (UART4 GPIO12/13); `transport.py` listener error wording is radio-based. To free UART2/UART4, DHT22 DATA moved from GPIO4 to GPIO25 (`board.D25`), HX710B OUT from GPIO5 to GPIO27 (`pressure_input_gpio`, SCK `pressure_clock_gpio` stays GPIO6, both with config defaults), and the pump driver assignment moved from GPIO12 to GPIO18 in docs. Added a disabled `gsm` section to `module1_config.json` reserving `/dev/ttyAMA2`, 115200 baud, `pwrkey_gpio` 23, `dtr_gpio` 21, `ri_gpio` 20, `net_gpio` 19; no modem/PPP worker starts.
  - **Module 1 tests:** `test_module1.py` adds `WiringConfigTests` for `/dev/ttyAMA4`, disabled direct IP, disabled GSM reservation, non-conflicting GPS/ECG/LTE/Zigbee UART nodes, and pressure GPIO 27/6.
  - **Module 0 pin map:** new `MODULE0_GATEWAY_WIRING.md` documents the XBee PRO S2B 20-pin wiring (pin 1 VCC regulated 3.3 V, pin 2 DOUT to Pi GPIO15 pin 10, pin 3 DIN to Pi GPIO14 pin 8, pin 10 GND common; leave 5/8/9/12/16 unconnected), `/dev/ttyAMA0` overlay (`dtoverlay=uart0-pi5` or `dtparam=uart0=on`), why `/dev/serial0` (`/dev/ttyAMA10`) is not used, config/address values, power caveats and an unbuilt-circuit bench checklist.
  - **Module 1 pin map and overlays:** `MODULE1_MAIN_WIRING.md` updates the Pi 5 GPIO table, bench wiring card and circuit tables for GPIO25 DHT22, GPIO27 HX710B OUT, GPIO18 pump, UART4 GPIO12/13 XBee, UART0 GPIO14/15 GPS, UART3 GPIO8/9 ECG, UART2 GPIO4/5 reserved LTE, and control reservations GPIO23/20/21/19. Added the UART allocation/overlay table (explicit `/dev/ttyAMA0/2/3/4`, `/dev/serial0` = debug `/dev/ttyAMA10`, serial console/getty and flow-control cautions) and a reserved A7670C LTE section: module can work at UART/AT + PPP level only if the breakout supplies a dedicated high-current supply and 3.3 V-safe UART levels (bare SIMCom UART is 1.8 V; board VCC/logic and PWRKEY/NET details unverified from conflicting product listings); enabling steps cover overlay/AT check, data SIM + PPP + WireGuard, and enabling `gateway_api`/`transports.direct_ip`. Updated the earlier proposal guide with a dated superseding pin note; regenerated the pin-map PNG and combined/Module 1 wiring PDFs with the project tools.
  - **Cross-references/status:** updated hardware README index (new Module 0 row), architecture `HARDWARE_INTERFACES.md`, dual-connectivity plan dated hardware note, `IMPLEMENTATION_STATUS.md`, component README/MODULE1 docs and `build_repo_map.py` descriptions; regenerated `REPOSITORY_MAP.md` after staging new files (817 tracked files).
- **Why needed** The owner is building Module 0 and Module 1 circuits from scratch and wants Zigbee wired to the Pi 5 GPIO UART rather than USB carriers, with the pin maps finalized before assembly and LTE pins reserved now so a future A7670C module can be connected/enabled without another pin reshuffle.
- **Why this decision** Pi 5 UART0/2/3/4 overlays expose explicit `/dev/ttyAMA0/2/3/4` nodes; UART4 on GPIO12/13 avoids the GPS UART0 and ECG UART3, while UART2 on GPIO4/5 is reserved for LTE. Relocating DHT22/HX710B/pump off GPIO4/5/12 was required for conflict-free UART ownership. XBee PRO S2B uses 3.3 V TTL and needs a regulated supply for transmit peaks, so the radio uses only four wires (VCC, GND, DIN, DOUT) with flow control off. Zigbee stays enabled and primary; GSM/LTE remains disabled pending verified board power/logic levels, PPP/WireGuard provisioning and reachability. The existing direct-IP transport/gateway API required no modem driver now; OS-level PPP/WireGuard will present the network interface later.
- **Validation** WSL Ubuntu 26.04 with `~/amar-wsl-venv/bin/python -B -m unittest discover -s tests -p 'test_*.py'` (synthetic data only): `Module0_v2` ran 28 tests in 2.846s, OK; `Module1_v2` ran 87 tests in 11.233s, OK (skipped=3). `py_compile` on changed Python files and `json.tool` on all three config files passed. `python -B tools/project/build_pi5_pin_map.py` regenerated `pi5-module1-header.png`; `python -B tools/project/build_wiring_pdf.py` and `--module 1` regenerated `MODULE_WIRING_GUIDE.pdf` and `MODULE-1_WIRING_GUIDE.pdf`. Initial PDF build failed with unsupported `h3`/`ol` Markdown blocks in the new LTE section; converted them to supported bold paragraphs and tables, then the build passed. `python -B tools/project/build_repo_map.py` wrote the map and `--check` reported current. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 372 local links and 817 repository-map files: no new errors, exit 1 solely from 12 pre-existing broken/missing links under deleted `artifacts/screenshots/module2/**` (left untouched/unstaged).
- **Known gaps and risks** Status: **Implemented but not fully verified** for local code/config/pin-map changes; **Not started / planned** for physical Module 0/Module 1 circuits, Pi overlay/UART/radio bench checks, LTE hardware, SIM/PPP/WireGuard, gateway reachability and field tests. No Pi synchronization, deployment, `source-sha256.json` update or hardware measurement was performed; those manifests still describe the prior Pi deployment snapshot. The A7670C breakout's actual input supply range/peak current, UART voltage levels and PWRKEY/NET polarity are unverified (bare module UART is 1.8 V and TX peaks ~2 A); no A7670C board is owned/connected, and no modem init script/PPP/WireGuard configuration is committed. Pre-existing deleted screenshot files under `artifacts/screenshots/module2/**` remain unstaged and break the workspace checker's links. Local unit tests do not establish Pi 5 device nodes, UART signal integrity, XBee recovery or RF link behavior.
- **Rollback and recovery** Revert these working-tree changes (unstage the two new files if uncommitted) to restore the CP2102 by-id ports, original sensor/pump pin assignments and prior documents/PDFs/PNG/map; no database migration or hardware state changed, Zigbee radio parameters on the XBees were not modified, and GSM/direct-IP paths remain disabled. Existing releases, Pi deployments, manifests, credentials and running services were not touched.

## 2026-12-30 - Add simple AMAR deboss SVG for Fusion 360 casings

- **Date, time and author** 2026-12-30 13:54:55 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to convert the AMAR icon into a simple SVG for debossing the 3D-printed module casings in Fusion 360.
- **Changed paths** `docs/hardware/cad/amar-deboss-icon.svg` (new), `docs/hardware/README.md`, `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md` and this log.
- **What changed** Added `docs/hardware/cad/amar-deboss-icon.svg`, a single-colour, filled-outline AMAR A-plus mark for cutting a recessed icon into a casing face. It is based on the compact A, curved accent and plus geometry from `AMAR-Connect/scripts/generate-brand-assets.mjs`, but removes the rounded-square app tile and converts every shape to closed fills: the accent arc is joined to both legs of the A as a curved crossbar (no overlapping paths), the A's upper triangle is a true hole with opposite winding, and the plus is a separate rounded-arm path. The SVG uses only `svg`, `title`, `desc`, `g` and two `path` elements, with no strokes, gradients, filters, text, embedded images, transforms or background rectangle. Its canvas is `32 x 28.3 mm` (`viewBox="0 0 424 375"`); the mark itself is about `30.49 x 26.72 mm`, with a `2.57 mm` plus arm, `4.10 mm` perpendicular A-leg width, `3.25 mm` arc band and `2.92 mm` gap between the A and plus. Added a usage section to `docs/hardware/README.md` with Fusion 360 steps (insert on a casing-face sketch, finish the sketch, then Extrude > Cut) and a suggested `0.6-0.8 mm` pocket depth for a `0.4 mm` FDM nozzle at `0.2 mm` layers. Added the new file's purpose to `tools/project/build_repo_map.py` and regenerated `docs/development/REPOSITORY_MAP.md`. All brand source PNGs, website assets, STL/G-code files and existing casing geometry were left unchanged.
- **Why needed** The owner needs a clean, printable SVG icon to import into Fusion 360 and deboss onto the enclosures for the three AMAR modules. The existing brand sources are raster PNGs or a multi-colour app tile with a background and stroke-based web artwork, none of which is an ideal direct cutting profile for Fusion 360.
- **Why this decision** A single-colour filled SVG is the most reliable input for Fusion 360's SVG import and Extrude Cut, while removing the tile background avoids recessing a large square around the mark. Unioning the curved accent into the A removes overlapping profiles and leaves clean closed loops; making the upper triangle a real hole with opposite winding supports both even-odd and non-zero fill rules. Keeping the drawable features at roughly `2.6 mm` or wider at the nominal scale makes the mark practical for a `0.4 mm` FDM nozzle without reducing it to an unrecognisable micro-logo. The rounded plus and curved crossbar preserve the visual identity of the supplied AMAR app icon rather than inventing a new symbol.
- **Validation** Local Windows laptop checks only. XML/vector validation (`verify_final.py`, Python 3 + Shapely) parsed the SVG, confirmed only allowed elements and two paths with three `Z`-closed subpaths, no banned attributes/elements, a valid A/crossbar polygon with hole and opposite winding signs (`46522.3` and `-5300.0`), a valid disjoint plus, and bounds `(10, 10)-(414, 364)` in the `424 x 375` viewBox. Local raster previews generated from the actual file with `sharp`/librsvg at `900 x 900` and `256 x 256` were visually inspected and show the A, curved crossbar, open upper triangle and separate plus legibly at both sizes; a non-zero fill-rule variant also kept the hole transparent. `python -B tools/project/build_repo_map.py` wrote the map (818 files) and `python -B tools/project/build_repo_map.py --check` reported it current. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 373 local links and 818 repository-map files with no errors from this change, but exited 1 solely because of the 12 pre-existing broken/missing links under the already-deleted, unstaged `artifacts/screenshots/module2/**` files; those files were left untouched. `git diff --check` on the changed tracked files and `git diff --cached --check` on the new SVG passed. The new SVG is marked intent-to-add (`git add -N`) so the repository map and status include it; nothing was committed or pushed.
- **Known gaps and risks** Status: **Implemented but not fully verified** for Fusion 360 and physical printing. The SVG has not been imported into Fusion 360, cut into an actual enclosure, sliced, or test-printed; no STL, F3D, G-code or casing model was modified. The `0.6-0.8 mm` cut depth is a starting recommendation, not a printer-validated value; casing wall thickness, screw bosses and clearance must be checked before cutting. This is a vector redraw of the compact mark, not a pixel-exact trace of `amar-app-icon.png`, and it contains no tagline, wordmark or background tile. Fusion 360 may interpret the `mm` canvas units differently depending on its SVG import units setting, so verify the inserted width (about 32 mm for the full canvas at scale 1) or rescale in the sketch. Local rendering does not establish Fusion 360 import behaviour, printer resolution or appearance in the final plastic.
- **Rollback and recovery** Remove `docs/hardware/cad/amar-deboss-icon.svg` and revert the edits to `docs/hardware/README.md`, `tools/project/build_repo_map.py` and `docs/development/REPOSITORY_MAP.md` (and clear the intent-to-add index entry for the SVG if still uncommitted); no STL, G-code, brand source, Pi deployment, source manifest or database state was changed. Preserve this append-only log history.

## 2026-12-30 - Add optional calm blue OLED status display and smooth touch/button animations to Module 0 gateway

- **Date, time and author** 2026-12-30 14:12:31 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to add a 0.96-inch I2C OLED status display with TTP223 touch sensor or one push button on the Module 0 gateway, show gateway/Zigbee/cloud/patient/vitals stats, save display screenshots in the project, then refine the screens to be uncrowded on a blue OLED with smooth animations.
- **Changed paths** `Module0_v2/gateway_display.py` (new), `Module0_v2/tests/test_gateway_display.py` (new), `Module0_v2/main.py`, `Module0_v2/receiver_config.json`, `Module0_v2/requirements.txt`, `Module0_v2/{README.md,VALIDATION.md}`; `tools/project/render_module0_display_screens.py` (new), `tools/project/{README.md,build_repo_map.py}`; `artifacts/screenshots/module0/2026-12-30/` (new: `01-gateway.png`, `02-radio.png`, `03-cloud.png`, `04-data.png`, `05-vitals.png`, `06-system.png`, `all-pages.png`, `preview-loop.gif`, `README.md`), `artifacts/README.md`, `.gitignore`; `docs/hardware/{MODULE0_GATEWAY_WIRING.md,README.md,bom/Inventory.md}`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/{REPOSITORY_MAP.md,development.md}`.
- **What changed**
  - **Optional OLED worker and driver:** `gateway_display.py` drives a 128 x 64 SSD1306 on I2C1 (SDA GPIO2/physical pin 3, SCL GPIO3/pin 5, 3.3 V pin 1, address `0x3C` default/`0x3D` configurable) through `smbus2`, and a TTP223 touch sensor or push button on GPIO17 (pin 11; optional second input GPIO27/pin 13) through `lgpio` with 50 ms software debounce and press-edge cycling; input GPIOs reject reserved `{0,1,2,3,14,15}` and duplicates. `main.py` validates the `display` block and starts/stops `GatewayDisplay` on an independent daemon thread; `receiver_config.json` adds `"display": {"enabled": false, ...}` and `requirements.txt` adds `smbus2==0.4.2` (`lgpio` from Raspberry Pi OS `python3-lgpio`). Missing packages/hardware or I2C/GPIO errors log a warning and retry (10 s init, 2 s worker) while radio, durable storage, cloud upload and LAN dashboard continue.
  - **Calm blue OLED UI:** six pages (GATEWAY, ZIGBEE, CLOUD, DATA, VITALS, SYSTEM) each have a fixed header (AMAR mark, activity dot, page dots with active pill), title, one hero icon/status/sub-line and only **two key tiles** instead of four crowded tiles: gateway radio/live + queue/patients; Zigbee radio, messages/lost + frames/invalid; cloud status/last upload or error/warning + pending/uploaded; data patient count, directory sequence/conflicts + pending pushes/images; vitals optical pulse separate from labelled ECG/candidate estimate, SpO2 + temperature; system hostname/LAN/input hint + uptime/API state. Patient names are never rendered. The framebuffer is 1-bit; previews target a blue OLED panel and are tinted blue.
  - **Smooth animations:** page changes play a five-frame eased horizontal slide (~0.45 s at ~11 fps) with the content sliding under a fixed header while the active page pill moves; active states add subtle motion (antenna wave pulse, cloud upload notch, heart beat only when pulse is fresh, chip core blink, breathing header dot). The driver sends only changed I2C columns per page between transitions and skips identical frames; `display.animation`/`animation: true` can be set `false` for static refresh-only updates. Initial previews were revised after the owner asked for uncrowded screens on a blue OLED with smooth animations.
  - **Screenshots/evidence:** `render_module0_display_screens.py` renders six blue 768 x 384 PNGs, a captioned contact sheet and a 60-frame looped blue OLED animation GIF directly from the real `render_page`/`render_transition` framebuffer with synthetic fixture data (not a hardware photograph). Gallery notes carry page descriptions, synthetic-data caveat, blue-panel/1-bit note and regeneration command. `.gitignore` allowlists the gallery PNGs/GIF/README; `artifacts/README.md`, repo map purposes and workspace tools README updated.
  - **Docs/status:** updated `MODULE0_GATEWAY_WIRING.md` (OLED/input pin tables, 3.3 V/pin-order/pull-up cautions, `dtparam=i2c_arm=on`/`i2cdetect -y 1`/packages, display config block, I2C speed hint, bigger bench checklist and gaps), hardware README/Inventory (parts not owned), Module 0 README/VALIDATION and `IMPLEMENTATION_STATUS.md` (local implementation, not Pi-verified; blue OLED/TTP223/button not in recorded stock).
- **Why needed** The owner wants a quick glance at gateway/Zigbee/cloud/patient/vitals health on the Raspberry Pi 5 gateway without opening the LAN dashboard, with touch/button page cycling and saved visual previews, while hardware is not yet assembled. The follow-up required calmer screens (not overcrowded), blue OLED presentation and smooth motion.
- **Why this decision** 3.3 V I2C1 and a 3.3 V input on GPIO17 leave UART0 GPIO14/15 for the XBee and avoid HAT ID GPIO0/1; keeping the feature disabled by default, isolated on a daemon thread with retries and faked in tests means missing parts cannot break radio, storage, cloud or dashboard operation. Limiting each page to one hero status plus two key tiles with consistent icons and whitespace keeps a 128 x 64 1-bit panel readable at a glance; slide easing with partial I2C region writes gives smooth animation without the cost of full-frame refreshes on every tick. Rendering previews from the actual framebuffer in blue OLED colour documents the intended panel honestly without presenting synthetic images as hardware photographs.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module0_v2` passed **59 tests** in 5.076 s (includes new `tests/test_gateway_display.py`: disabled default and validation, two-tile/uncrowded layout, no patient names, truncation, slide transition endpoints, animation/static modes, SSD1306 full/partial region writes, GPIO pull/edge/debounce, worker cycling/transitions/animation-off/missing-hardware/I2C/snapshot recovery). `py_compile` on `gateway_display.py`, `main.py` and `render_module0_display_screens.py` clean; `json.tool` on `receiver_config.json` valid. `python -B tools/project/render_module0_display_screens.py` regenerated six PNGs, `all-pages.png` and `preview-loop.gif` (60 frames, 164 KB) from synthetic data and they were visually inspected. `python -B tools/project/build_repo_map.py` wrote 830-file map and `--check` reports current. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 381 local links and 830 repository-map files with no new errors, exiting 1 solely for the 12 pre-existing broken links to unstaged-deleted `artifacts/screenshots/module2/**` files (left untouched).
- **Known gaps and risks** Status: **Implemented locally, not Pi-verified**; **Not started / planned** for hardware and physical validation. No 0.96-inch blue SSD1306 OLED, TTP223 module or panel push button is in recorded stock, no circuit is built, no Pi I2C scan/GPIO/display/touch/contrast/address/bus-speed test or synchronization was performed, and `Module0_v2/source-sha256.json` still describes the prior Pi deployment snapshot. `lgpio` and `smbus2` were not exercised on the Pi; real OLED I2C throughput at 100 kHz/400 kHz, transition smoothness on hardware, blue-panel appearance and touch/button bounce remain bench checks. Pre-existing unstaged deletions under `artifacts/screenshots/module2/**` were left untouched.
- **Rollback and recovery** Revert these working-tree changes and remove the new untracked/intent-to-add paths (`Module0_v2/gateway_display.py`, `Module0_v2/tests/test_gateway_display.py`, `tools/project/render_module0_display_screens.py`, `artifacts/screenshots/module0/2026-12-30/`), restore `.gitignore`/docs/repo map; no database migration, deployment, credential, Pi service or existing release was changed. Display stays disabled by default in `receiver_config.json`, so reverting only the runtime files returns the gateway to its prior behavior. Preserve this append-only log history.

## 2026-12-30 - Switch Module 0 OLED to HOME screen with 12-hour clock, data flow and gateway device-only vitals

- **Date, time and author** 2026-12-30 14:23:05 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to show no patient vitals or patient details on the Module 0 gateway OLED, use the device's own vitals (board temperature, RAM, CPU, network), keep only device and patient counts, and add a HOME screen with current date/time in 12-hour AM/PM format, live/online/Zigbee/Ethernet speed and a constantly flowing data animation.
- **Changed paths** `Module0_v2/gateway_display.py`, `Module0_v2/patient_gateway.py`, `Module0_v2/tests/test_gateway_display.py`, `Module0_v2/tests/test_gateway_sync.py`, `Module0_v2/{README.md,VALIDATION.md}`; `tools/project/render_module0_display_screens.py`, `tools/project/{README.md,build_repo_map.py}`; `artifacts/screenshots/module0/2026-12-30/` (removed `01-gateway.png`, `02-radio.png`, `03-cloud.png`, `04-data.png`, `05-vitals.png`, `06-system.png`; added `01-home.png`, `02-gateway.png`, `03-radio.png`, `04-cloud.png`, `05-data.png`, `06-device.png`, `07-system.png`, regenerated `all-pages.png`, `preview-loop.gif` and `README.md`), `artifacts/README.md`; `docs/hardware/MODULE0_GATEWAY_WIRING.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/{REPOSITORY_MAP.md,development.md}`.
- **What changed**
  - **Seven-page calm layout:** `gateway_display.py` now starts on **HOME** (`PAGE_NAMES = ('home', 'gateway', 'radio', 'cloud', 'data', 'device', 'system')`) with a seven-dot sliding header indicator. HOME shows the local date (e.g. `WED 30 DEC 2026`), large 12-hour clock with AM/PM (`02:12 PM`, `12:05 AM`/`12:00 PM` edge cases handled), activity dot/LIVE radio state and a row of CLOUD online, ZIGBEE listen/down and ETH link speed (`1G`, `100M`, `UP`/`DOWN`/`--`), plus two lanes of packet blocks and moving dots that animate every frame from the display tick even when no new snapshot arrives.
  - **Device-only vitals:** removed the old patient-sensor `_vitals_page`, `heart_beat` icon, pulse freshness helper and all sensor/waveform reads. The new **DEVICE** page shows only gateway health: `CPU 23%`, combined network rate `NET 12K/S`, and two tiles `RAM 46%` and `BOARD 48C` from a new `SystemStats` sampler reading `/sys/class/thermal/thermal_zone0/temp`, `/proc/stat` CPU deltas, `/proc/meminfo` MemTotal/MemAvailable (MemFree+Buffers+Cached fallback) and `/sys/class/net/<iface>/statistics/{rx,tx}_bytes`, `speed`, `operstate` (prefers `eth0`, else first non-loopback). Missing/bad files or non-finite values yield `--` and `active=False` without raising; the sampler is injectable for fake-filesystem tests and cached in the worker context with the snapshot refresh.
  - **Counts only:** GATEWAY shows distinct DEVICES and PATIENTS counts; DATA shows the patient count and directory/sync counts. `PatientGateway.status()` adds `device_count` as the number of distinct non-empty `device_id` values across cached patients (reported as 0 for legacy records without device IDs), exposed via the existing `cloud` block in `receiver.snapshot()`. No patient names, patient IDs, patient details or patient sensor values are rendered anywhere; a test sets patient names and changing pulse/ECG/MLX sensor snapshots and asserts every page frame is identical.
  - **Preview evidence/docs:** `render_module0_display_screens.py` fixture now includes a fixed `2026-12-30 14:12 +05:30` clock and realistic device stats (board `48.2 C`, CPU `23.4%`, RAM `46%`, 1000 Mbps Ethernet, ~12 KB/s network rate) and writes seven blue 768 x 384 page PNGs, a captioned contact sheet and a 70-frame GIF (`preview-loop.gif`); the gallery README was rewritten for the seven pages and the no-patient-data rule. Updated the wiring guide (page list, animation/device-stats notes, bench checklist page order, status), Module 0 README/VALIDATION (new follow-up validation section appended, prior 59-test entry preserved), `IMPLEMENTATION_STATUS.md`, evidence/tool READMEs, repo-map descriptions and regenerated `REPOSITORY_MAP.md`. Display remains `enabled: false` by default; pins, 50 ms debounce, animation config and non-blocking retry behaviour are unchanged.
- **Why needed** The owner clarified that no patient vitals or patient details may appear on the gateway OLED; its health screen should report only the gateway device's own board temperature, CPU, RAM and network, while device and patient counts stay acceptable. The owner also asked for a first HOME screen with current date, 12-hour AM/PM time, live/online/Zigbee/Ethernet-speed status and continuous data-flow animation for a modern, glanceable gateway display.
- **Why this decision** Sampling Linux thermal/procfs/sysfs inside the display worker avoids adding sensor fields to the radio/cloud snapshot contract and keeps radio, cloud and display concerns separate. Reading only local device files ensures no patient measurement path is touched by the OLED renderer; `--` fallbacks and exception guards keep the worker non-blocking on non-Linux hosts or missing kernel interfaces. Keeping the clock in `context()` and driving the HOME flow purely from the render tick gives smooth continuous motion without extra snapshots or storage reads, while `animation: false` still yields static frames. Replacing the six-page patient-vitals gallery with seven device-safe pages documents the intended appearance honestly from the real 1-bit framebuffer.
- **Validation** `python -B -m unittest discover -s tests -p "test_*.py"` in `Module0_v2` passed **65 tests** in 5.598 s (updated `tests/test_gateway_display.py` covers 12-hour/date formatting, HOME statuses and always-changing/static data flow, DEVICE stats and malformed values, fake thermal/procfs/sysfs sampling and missing-file fallback, seven-dot indicator, static mode for every page, transitions, partial I2C updates, debounce, worker retries/errors and patient-data non-interference; new `test_gateway_sync.py` case verifies distinct `device_count`). `py_compile` on changed Python files clean and `json.tool` on `receiver_config.json` valid. `python -B tools/project/render_module0_display_screens.py` wrote seven page PNGs, `all-pages.png` and `preview-loop.gif` (70 frames, 200 KB); `all-pages.png`, `01-home.png` and `06-device.png` were visually inspected for clear layout on the blue preview panel. `python -B tools/project/build_repo_map.py` wrote the 831-file map and `--check` reports current. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 381 local links and 831 repository-map files with no errors from this change, exiting 1 solely for the 12 pre-existing broken links under unstaged-deleted `artifacts/screenshots/module2/**` files (left untouched).
- **Known gaps and risks** Status: **Implemented locally, not Pi-verified**; **Not started / planned** for hardware and physical validation. No 0.96-inch blue SSD1306 OLED, TTP223 module or panel push button is in recorded stock, no circuit is fitted, and no Pi I2C/GPIO test, real `/sys/class/thermal`//`/proc/stat`/`/proc/meminfo`/`/sys/class/net` read on the Pi, actual Ethernet-speed/board-temperature/CPU/RAM comparison, clock timezone/12-hour rollover test, or OLED animation smoothness check on physical hardware was performed. `Module0_v2/source-sha256.json` still describes the prior Pi deployment snapshot and was not relabelled; `lgpio`/`smbus2` remain unexercised on hardware. Pre-existing unstaged deletions under `artifacts/screenshots/module2/**` were left untouched.
- **Rollback and recovery** Revert this follow-up edit to `gateway_display.py`, `patient_gateway.py`, tests, renderer script, docs/repo map and gallery; restore the previous six-page preview files/README from the prior working state if desired. The `device_count` key is additive to `status()`/snapshot `cloud`, no schema/database migration or deployment was made, and `receiver_config.json` still keeps `display.enabled: false`, so reverting runtime files restores prior gateway behaviour. Preserve this append-only log history.

## 2026-12-30 - Refine Module 0 HOME animation into single-colour IN/OUT data streams and test in WSL

- **Date, time and author** 2026-12-30 14:38:14 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to show data flowing in and out on the HOME page in a single colour with different styles for incoming and outgoing data, as fluid/smooth motion, and to test the code locally in WSL for now.
- **Changed paths** `Module0_v2/gateway_display.py`, `Module0_v2/tests/test_gateway_display.py`, `Module0_v2/{README.md,VALIDATION.md}`, `tools/project/render_module0_display_screens.py`, `tools/project/build_repo_map.py`, `artifacts/screenshots/module0/2026-12-30/` (`01-home.png` through `07-system.png`, `all-pages.png`, `preview-loop.gif`, `README.md` regenerated), `docs/hardware/MODULE0_GATEWAY_WIRING.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `docs/development/{REPOSITORY_MAP.md,development.md}`.
- **What changed**
  - **Two distinct single-colour HOME streams:** replaced the old HOME block lanes with explicit `IN` and `OUT` tiny labels at the left and two independent animated lanes in the same 1-bit blue framebuffer. Incoming (`IN`, y=50..54) is a **solid comet with two trailing dots** that moves **left** toward the IN label; outgoing (`OUT`, y=57..61) is a **hollow ring** that moves **right** away from the OUT label. Both stay in one colour (no second hue exists in the framebuffer); the styles differ by fill/outline shape and motion direction.
  - **Fluid constant motion:** a shared `_flow_phase` advances 1.5 px per tick (rounded to integer pixels), packets are evenly spaced across 104 px (4 comets at 26 px) and 105 px (5 rings at 21 px) lanes, and `_draw_flow_sprite` clips cleanly at lane edges instead of wrapping a single sprite across both sides, so packets enter/exit smoothly at the edges. `animation: false` still yields the static layout. Rows y=62/63 remain empty.
  - **Tests/evidence/docs:** added `test_home_data_flow_uses_distinct_incoming_and_outgoing_styles` (sprite styles, pixel density difference, opposite directions, clipping/empty bottom rows, static mode), updated HOME docs/status/gallery text, updated the renderer subtitle and repo-map descriptions, and regenerated the seven PNGs, contact sheet and GIF from the real framebuffer. Inspected consecutive HOME frames visually to confirm clean edge clipping and distinct IN/OUT appearance.
- **Why needed** The owner wanted the HOME flow animation to read as data moving both into and out of the gateway, using a single panel colour, with visibly different incoming/outgoing styles and smoother fluid motion rather than generic blocks, and asked for local WSL testing before any Pi work.
- **Why this decision** A 1-bit SSD1306 has only one emissive colour, so shape and direction are the only honest ways to distinguish flows: solid comet-with-trail for incoming and outlined ring for outgoing remain legible at 5 px height without adding new fonts or crowding the clock/status rows. Clipping packets at lane boundaries avoids split artifacts, and a 1.5 px/tick phase keeps motion continuous at the existing ~11 fps partial-update cadence without changing I2C timing or worker architecture. Keeping the animation tick-driven preserves independence from radio/cloud snapshots and keeps `animation: false` static.
- **Validation** Local WSL Ubuntu 26.04 (`~/amar-wsl-venv/bin/python`, Python 3.14.4) `python -B -m unittest discover -s tests -p 'test_*.py'` in `Module0_v2` passed **66 tests** in 3.705 s; `py_compile` on changed Python files passed in WSL. Local Windows Python 3.11 passed the same **66 tests** in 7.271 s. `python -B tools/project/render_module0_display_screens.py` regenerated seven PNGs, `all-pages.png` and `preview-loop.gif` (70 rendered frames); inspected HOME consecutive-tick strip and final gallery PNG/contact sheet. `python -B tools/project/build_repo_map.py` wrote the 831-file map and `--check` reports current. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 381 local links and 831 repository-map files with no new errors, exiting 1 solely from the 12 pre-existing broken links under unstaged-deleted `artifacts/screenshots/module2/**` files (left untouched). WSL venv lacks Pillow/reportlab, so screenshot rendering was verified on Windows only.
- **Known gaps and risks** Status: **Implemented locally, not Pi-verified**; **Not started / planned** for physical hardware. No 0.96-inch blue SSD1306 OLED, TTP223 or button is fitted, no Pi I2C/GPIO/display test was performed, and real motion smoothness at 100/400 kHz I2C, 1-bit contrast of solid-vs-hollow sprites, and constant-animation CPU/load remain bench checks. No Pi sync or `source-sha256.json` relabel was done; pre-existing deleted `artifacts/screenshots/module2/**` files were left untouched.
- **Rollback and recovery** Revert the follow-up edits to `gateway_display.py`, tests, renderer subtitle, docs/repo map and gallery; restore previous HOME dash-lane code and prior gallery images if needed. No config, schema, deployment or hardware state changed, and `display.enabled` remains false in `receiver_config.json`. Preserve this append-only log history.

## 2026-12-31 - AMAR-Connect derived BMI/BSA metrics and latest/full PDF report options

- **Date, time and author** 2026-12-31 14:44:44 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to plan and implement additional health metrics computable from already-fetched vitals (such as BMI) first in `AMAR-Connect` and to give PDF report downloads two choices: latest patient report only or the whole patient report.
- **Changed paths** `AMAR-Connect` gitlink; website files `README.md`, `docs/{PATIENT_HISTORY,development}.md`, `src/app/globals.css`, `src/components/{patient-admin,patient-detail}.tsx`, `src/lib/{model,patient-history,patient-pdf,preview}.ts`, `tests/history.test.ts`; central log `docs/development/development.md`.
- **What changed** In `AMAR-Connect`, added browser-side derived screening calculations in `src/lib/patient-history.ts`: BMI (`kg/m²`) and Mosteller body surface area (`m²`) from same-capture height/weight after unit normalization (`kg/g/lb/oz`, `mm/cm/m/in/ft`) with plausibility guards and no fabricated values; WHO adult BMI reference labels only when recorded age is 18 or older; derived rows/basis shown in Latest readings (fresh or stored captures), expanded Visit history captures and PDF reports; preview `DEMO-001` includes sample weight/height. Existing fetched vitals do not include blood pressure or circumference, so pulse pressure, MAP, shock index, waist-to-height and body-fat estimates were deliberately not calculated (BMP180 is ambient air pressure). For PDFs, `ReportDownload` now offers **Latest report** and **Full report** choices on patient tabs and a compact **PDF** menu with the same choices in list/table rows; `reportForScope()` and `downloadReport(report, scope)` generate `-latest-report.pdf` containing the current profile and newest visit only (no past profile changes/portraits) or `-full-report.pdf` containing all visits, profile changes and prior portraits, with scoped PDF titles and embedded `patient-history.json`. Authorization (`POST /api/staff/patients/[id]`, `report.release` audit) is unchanged. Documented in website README and `docs/PATIENT_HISTORY.md`, with expanded tests.
- **Why needed** The owner wanted a plan of additional metrics derivable from existing fetched data, implementation first in the website, and two explicit PDF download options because the previous single button always downloaded the entire patient history.
- **Why this decision** BMI and BSA are the defensible standard indices computable from existing collected weight/height without new hardware or manual inputs; same-capture plausibility checks avoid inventing values, adult-only WHO labels avoid pediatric misclassification, and labels state these are derived screening references for clinician review rather than diagnoses. Client-side scoping reuses the existing authorized report and audit path with no schema or server-contract change, and distinct titles/filenames make the selected scope clear. Stored measurements, units and source times remain unchanged.
- **Validation** Windows, portable Node 26.13.1 (`AMAR-Connect/.tools/node-v26.13.1-win-x64`). Direct entry points (because `npm.cmd run check` hits the pre-existing workspace-path `.bin` shim failure `'Recording\AMAR-Connect\node_modules\.bin\' is not recognized`; see 2026-12-29 entry): ESLint exit 0; `tsc --noEmit` (tsc6) exit 0; `node --test tests/*.test.ts` passed 40/40 tests (unit conversion, missing/non-positive/unsupported/implausible inputs, minor/unrecorded-age classification, preview derived rows and latest/full report scope). `next build` with pinned Node prepended to `PATH` succeeded across all 20 routes; an initial direct build failed because Turbopack's child process selected system Node 20.16 from `PATH` for ESM `magic-string`, resolved by prepending the pinned Node directory. In-app browser QA on `next start -p 3131` at `/demo/patients/DEMO-001?section=overview` showed BMI `23.5 kg/m²` and BSA `1.79 m²` and downloaded `AMAR-DEMO-001-latest-report.pdf` (124,999 bytes) and `AMAR-DEMO-001-full-report.pdf` with no console errors. `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 381 local links and 831 repository-map files, exiting 1 solely for the 12 pre-existing broken links to unstaged-deleted `artifacts/screenshots/module2/**` files left untouched; no new files were added so the repository map was unchanged.
- **Known gaps and risks** Status: **Implemented but not fully verified** in live production. Derived formulas and BMI reference labels await clinical review and field validation and are not persisted to Firestore; no schema, rules, credentials or Vercel deployment changed. Report scope is selected client-side after the authorized report is fetched, and `report.release` logs one release regardless of scope. Pre-existing dirty parent changes were preserved.
- **Rollback and recovery** Revert the website commit (parent baseline `08523f7`) and coordinate the parent `AMAR-Connect` gitlink; revert only this central log entry and gitlink in the parent. No Firestore, Storage, patient, staff or credential migration is required in either direction.

## 2026-12-31 - Google redirect sign-in fallback, derived HRV/stress vitals, gateway persistence and Firestore backfill

- **Date, time and author** 2026-12-31 15:15:42 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to fix `Continue with Google` failing with `window.open is not a function` and push it, then calculate all derived vitals available from existing calculations (including stress levels), display them in the dashboard and report, and update both the website and Firebase.
- **Changed paths** Website commits `43b25ec` (login fallback) and `948e281` (derived vitals/Firestore backfill) in `AMAR-Connect`, plus parent `AMAR-Connect` gitlink; `Module0_v2/patient_common.py`, `Module0_v2/patient_gateway.py`, `Module0_v2/tests/test_gateway_api.py`; `tools/project/build_repo_map.py`, `docs/development/{REPOSITORY_MAP.md,development.md}`; Firestore project `immortals-3` `(default)` database `readings`/`monitoring/latest` documents. Private backup at `.work/backups/firestore-derived-vitals-20261231/before-derived-vitals.json` (ignored, not committed).
- **What changed**
  - **Google sign-in fallback:** `AMAR-Connect` now tries popup Google sign-in first and switches to full-page redirect (`signInWithRedirect`/`getRedirectResult` with a cached per-tenant result promise and mount effect) when the popup is blocked, unsupported or fails with `window.open is not a function`; centralized readable auth messages and added `tests/login-errors.test.ts`.
  - **Derived vitals:** In addition to BMI/Mosteller BSA, the website now derives labelled 8-second short-term HRV (`RMSSD`, `SDNN`, mean rate, intervals) and an explicitly screening-only `stress_score`/`stress_category` heuristic (`stressFromVariability`; not a diagnosis) from the capture's own ECG waveform with optical-pulse fallback, quality ≥ 50%, ≥ 5 intervals and plausibility/sensor-rate guards. Source labels distinguish ECG from optical pulse. Values display on the patient dashboard (`Latest readings`/`Visit history`) and in PDF reports, with stored `derived_vitals` preferred for the same capture when valid/fresh; raw measurements, units and source times remain untouched.
  - **Gateway/Firebase persistence:** Added stdlib-only `derive_vitals()` in `Module0_v2/patient_common.py` mirroring the TypeScript algorithm and wired it into `FirestoreBackend.upload()` in `Module0_v2/patient_gateway.py` so new captures write `derived_vitals` to reading history and `monitoring/latest` (and drop stale derived values when none derive). Added `AMAR-Connect/scripts/backfill-derived-vitals.mjs` / `npm run staff:backfill-derived-vitals` with dry-run, backup, idempotent compare and no patient-data logging. Ran the live backfill on `immortals-3`: 17 of 33 readings and 6 of 11 `monitoring/latest` documents updated (all usable existing traces were optical pulse because stored ECG quality was 0; no historical height/weight was stored so BMI/BSA was not invented); 16 readings and 5 latest docs had no derivable inputs and were untouched. Post-apply dry-run showed 17+6 current documents and 0 pending updates.
- **Why needed** Popup-only Google sign-in failed in environments lacking `window.open`; existing ECG/pulse captures already contained enough trace data for short-term variability and a screening stress indicator, but the website neither derived nor persisted it, and existing Firestore documents had no `derived_vitals`.
- **Why this decision** Popup-first with redirect fallback preserves normal UX and works when popups are unavailable. Strict plausibility, quality and sensor-rate guards plus explicit ECG/optical-pulse labels avoid fabricating or conflating measurements, and the stress score is labelled a screening heuristic rather than clinical diagnosis. Keeping the Python helper standard-library-only avoids adding gateway dependencies, and the Node backfill reuses the exact website derivation logic. Only additive `derived_vitals` fields are written, preserving raw capture data, identities, units and timestamps.
- **Validation** Website portable Node 26.13.1: ESLint exit 0; `tsc6 --noEmit` exit 0; `node --test tests/*.test.ts` passed 47/47 (including HRV/stress ECG, pulse fallback, quality/impossible trace rejection, stored-derived validation, stress monotonicity, preview fixture, login fallback/messages); Next.js production build succeeded across all routes. Failed check resolved: initial ESLint `react-hooks/refs` error for updating `enterRef.current` during render was fixed by moving the update into `useEffect`. Module 0: `python -B -m unittest discover -s tests -p "test_*.py"` ran 68 tests OK; Python `derive_vitals` fixture matched website values (`bmi_kg_m2 23.53`, `bsa_m2 1.79`, `hrv_rmssd_ms 46.9`, `hrv_sdnn_ms 24.7`, `hrv_mean_rate_bpm 74.8`, `hrv_source ecg`, `hrv_intervals 9`, `stress_score 33`, `stress_category Low`); ad hoc gateway upload check confirmed `derived_vitals` written to both history and `monitoring/latest`. Firestore dry-run before/after and apply counts above with 0 errors. `python -B tools/project/build_repo_map.py` wrote the map; `python -B tools/project/check_workspace.py` checked 8 components, 48 documents, 381 local links and 835 repository-map files, exiting 1 only for the 12 pre-existing broken links to unstaged-deleted `artifacts/screenshots/module2/**` files (left untouched). Both website commits pushed to `origin/main` (`21b8c7e..948e281`). No live browser OAuth redirect round-trip or Vercel deploy was verified in this run.
- **Known gaps and risks** Status: **Implemented but not fully verified** for live production/clinical acceptance. Stress heuristic is not a validated clinical scale; 8-second HRV is not a clinical HRV report; existing captures still lack BMI/BSA without stored height/weight; historical ECG traces with quality 0 use labelled optical-pulse fallback. Gateway source was not synchronized to physical Pi or `source-sha256.json` relabelled. Pre-existing unrelated dirty parent changes (Module 0 display work, deleted `artifacts/screenshots/module2/**`, docs/tools) were preserved and not staged. No credentials or patient data were logged.
- **Rollback and recovery** Revert website commits `43b25ec` and `948e281` (or restore parent gitlink to `21b8c7e` after website-history revert) and revert the parent gateway commit; remove only the appended 2026-12-31 log entries for rollback. Remove `derived_vitals` from the 17 readings and 6 `monitoring/latest` documents, or restore prior fields from `.work/backups/firestore-derived-vitals-20261231/before-derived-vitals.json` (private, ignored).

## 2026-12-31 - AMAR-Connect Google sign-in popup opener fallback and redirect error

- **Date, time and author** 2026-12-31 16:39:15 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to fix Google sign-in returning to the login page after selecting an account and push the fix.
- **Changed paths** `AMAR-Connect` gitlink (website commit following `948e281`); website `src/lib/popup-opener.ts` (new), `src/lib/staff-auth.ts`, `src/lib/login-errors.ts`, `src/components/staff-login.tsx`, `tests/popup-opener.test.ts` (new), `tests/login-errors.test.ts`, `docs/STAFF_ACCESS.md`, `docs/development.md`; parent `docs/development/{development.md,REPOSITORY_MAP.md}`.
- **What changed** In `AMAR-Connect`, Google sign-in now uses an anchor-click popup opener (`rel="opener"`, returning a popup handle and restoring `window.open` afterward) whenever `window.open` is not a function, keeping Firebase popup auth on the working `postMessage`/opener path instead of the cross-site `firebaseapp.com` redirect helper whose iframe storage is partitioned from `amar-connect.vercel.app`. Popup fallback has a 120-second timeout. Redirect returns that yield no user now record a pending marker around `signInWithRedirect` and show a readable `auth/redirect-failed` message rather than silently returning to `/login`; `auth/timeout` is also mapped. Added unit tests and updated `docs/STAFF_ACCESS.md`.
- **Why needed** The prior redirect fallback was chosen when `window.open` was missing, but after Google account selection the redirect helper's auth event could not be read across partitioned third-party storage, so `getRedirectResult()` returned `null` and the user stayed on the login page with no feedback.
- **Why this decision** Anchor-opened popups preserve the user gesture and opener relationship without requiring Google OAuth console/redirect-URI changes, work where `window.open` is absent, and keep the standard popup path for normal browsers. The redirect marker/error preserves the fallback for genuinely blocked popups while making failure visible. No data, rules, schema, hardware, gateway or credential changes were needed.
- **Validation** Windows portable Node 26.13.1: ESLint exit 0; `tsc6 --noEmit` exit 0; `node --test tests/*.test.ts` passed 49/49 including new popup-opener and error-message tests; Next.js production build succeeded across all 20 routes. Local emulator Playwright check with `window.open` undefined confirmed the anchor fallback opened the auth handler popup, account selection completed, `/api/staff/session` received a real `idToken`, and the client attempted `/dashboard` navigation (session API mocked in the browser test; real server cookie flow unchanged). `python -B tools/project/build_repo_map.py` regenerated the parent map for the new tracked website files and `python -B tools/project/check_workspace.py` results are recorded in the commit handoff (pre-existing deleted `artifacts/screenshots/module2/**` link errors remain unrelated/preserved). Live production account selection was not performed.
- **Known gaps and risks** Status: **Implemented and locally emulator-verified; not live-verified with a real Google account in production.** Popup blockers/webviews suppressing new windows cannot complete popup auth; redirect fallback still depends on third-party storage and now shows a readable error if it fails. Pre-existing unrelated dirty parent workspace changes were preserved and not staged. No credentials or patient data were logged.
- **Rollback and recovery** Revert the website commit and restore the parent `AMAR-Connect` gitlink to `948e281`; revert only this appended parent log entry and regenerate the repository map. No Firestore, Storage, rules, OAuth or credential migration is required.

## 2027-01-01 14:34:36 Asia/Calcutta (UTC+05:30) — Codex, complete interrupted work and publish both main branches

- Website paths and checks are recorded in AMAR-Connect/docs/development.md at 6cf786a. Updated AMAR-Connect gitlink, Module0_v2/patient_common.py, patient_gateway.py and tests/test_gateway_api.py. Module 0 now writes version 2 derived_vitals on eligible uploads. Replayed submissions compare original capture fields independently of later recalculations. The website shows measured and calculated results and releases only authorized vitals and identification in both PDF scopes. This owner request supersedes the older full-record PDF scope. The Google login changes verify the staff cookie before navigating and handle missing window.open and redirect failures.
- The owner explicitly requested all pending changes. Included the earlier optional gateway OLED worker and device count changes in Module0_v2/{gateway_display.py,main.py,patient_gateway.py,receiver_config.json,requirements.txt,README.md,VALIDATION.md,tests/test_gateway_display.py,tests/test_gateway_sync.py}, docs/hardware/{MODULE0_GATEWAY_WIRING.md,README.md,bom/Inventory.md,cad/amar-deboss-icon.svg}, docs/planning/IMPLEMENTATION_STATUS.md, tools/project/{README.md,render_module0_display_screens.py,build_repo_map.py}, .gitignore, docs/development/{REPOSITORY_MAP.md,development.md}, artifacts/README.md and artifacts/screenshots/module0/2026-12-30/*. The OLED stays off by default to preserve independent radio and upload work.
- Move record in artifacts/README.md. Moved root 04_current_state.png and render_01_hero_three_quarter.jpg unchanged to artifacts/screenshots/module0/enclosure/. Recorded the pending removal of 243 PNGs under artifacts/screenshots/module2/2026-12-{10,11,12,15,16,17,18}/. Each dated README.md now points to its original gallery at d4e9344 so historical citations continue to work.
- Windows checks. Module0_v2 python -B -m unittest discover -s tests -p "test_*.py" passed 70/70 including simulated OLED failures. Website direct Node 26 lint, tsc6, 57 unit tests and production build passed after npm's Windows wrapper split the path at the ampersand and the first compiler path was missing. Firebase emulator tests passed 13/13 with media stream listener warnings. Playwright Chrome used the running Next server after a second start detected it. Both Google popup modes reached the dashboard with a fictional identity. pypdf and pdftoppm confirmed the demo reports and latest layout. A stale helper path and default Firebase CLI account failed. Using the configured deployment account, read-only Firestore verification matched 19 history and 8 latest calculated maps to the earlier private backup. No patient fields were changed. python -B tools/project/build_repo_map.py regenerated the index and python -B tools/project/check_workspace.py passed 599 tracked paths, 48 documents and 381 links. Website git push origin HEAD:main and ls-remote confirmed 6cf786a.
- Implemented but not fully verified. No Pi synchronization, hardware, clinical validation or real Google account selection in this run. The stress heuristic is experimental and BP requires an actual paired cuff reading. Recovery is by reverting this parent change to d4e9344 and coordinating the website revert to 40bffbf. The complete earlier galleries are preserved at d4e9344. Only restore matching Firestore maps after comparing the private .work/backups/firestore-derived-vitals-20270101-140459/before-derived-vitals.json after state.

## 2027-01-01 17:38:23 Asia/Calcutta (UTC+05:30) - OpenCode, document shared Zigbee to Pi 5 GPIO UART connection plan for agents

- **Date, time and author** 2027-01-01 17:38:23 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to add the Zigbee-to-Pi-5 connection plan to the documents so other agents can find it.
- **Changed paths** `AGENTS.md`, `docs/README.md`, `docs/hardware/ZIGBEE_PI5_CONNECTION_PLAN.md` (new), `docs/hardware/README.md`, `docs/architecture/HARDWARE_INTERFACES.md`, `docs/planning/AMAR_MASTER_PROJECT_DOCUMENT_v2.md`, `docs/planning/IMPLEMENTATION_STATUS.md`, `tools/project/build_repo_map.py`, `docs/development/REPOSITORY_MAP.md`, `docs/development/development.md`.
- **What changed** Added `docs/hardware/ZIGBEE_PI5_CONNECTION_PLAN.md` as the shared agent and bench quick-reference for both Digi XBee PRO S2B radios on Raspberry Pi 5 GPIO UARTs: Module 1 UART4 GPIO12/13 (`/dev/ttyAMA4`, `dtoverlay=uart4-pi5`), Module 0 UART0 GPIO14/15 (`/dev/ttyAMA0`, `dtoverlay=uart0-pi5`); XBee pin 1/2/3/10 wiring and 3.3 V power/common-ground/unconnected-pin rules; 115200 8N1 flow-control-off and no-`/dev/serial0` guardrail; Module 1 relocated DHT22/HX710B/pump pins; reserved unconnected disabled A7670C LTE pins; Module 0 optional OLED/input conflicts; Zigbee-primary/LTE-disabled status; and links to the detailed guides. Added a direct agent instruction and plan link to `AGENTS.md`, a Module 0 row and plan links to `docs/README.md`, a plan paragraph to `docs/hardware/README.md`, a pointer in `docs/architecture/HARDWARE_INTERFACES.md`, a dated 1 January 2027 superseding hardware update in the master plan, and a 1 January 2027 documentation-index note in `docs/planning/IMPLEMENTATION_STATUS.md`. Updated the repository-map description and regenerated the map for the new tracked document (600 files). No code, configuration, tests, PDFs, manifests or runtime behaviour changed.
- **Why needed** The detailed Module 0 and Module 1 wiring guides and local code/config were added on 29 December 2026, but the mandatory `AGENTS.md` guidance and main documentation index did not point directly to a shared cross-module Zigbee-to-Pi-5 plan, `docs/README.md` omitted Module 0 from its build table, and the master plan still carried earlier USB-XBee text without a dated pointer to the GPIO-UART plan.
- **Why this decision** A short cross-module quick reference linked from the mandatory agent guide and all main indexes makes the connection plan discoverable without duplicating the complete per-module wiring guides, which remain authoritative. A dated superseding note in the master plan prevents agents from acting on historical USB-XBee assumptions. Keeping the update documentation-only avoids touching unverified hardware assumptions, code, config, deployment manifests or credentials.
- **Validation** `python -B tools/project/build_repo_map.py` wrote `docs/development/REPOSITORY_MAP.md`; `python -B tools/project/build_repo_map.py --check` printed "Repository map is current."; `python -B tools/project/check_workspace.py` passed with 8 components, 49 documents, 403 local links and 600 repository-map files checked and `errors: []`. No unit or hardware tests were run because only documentation, the repo-map description and the development log changed. No physical GPIO-UART circuit exists and no Pi/UART/radio/LTE validation was performed.
- **Known gaps and risks** Documentation-only update; the hardware status remains **Implemented locally, not Pi-verified** for the radio/UART code and **Not started / planned** for physical builds and GSM/LTE hardware/network. Zigbee remains the enabled primary transport and LTE/direct IP remains disabled. `source-sha256.json` manifests were intentionally left unchanged because no Pi synchronization occurred. No credentials or patient data were touched.
- **Rollback and recovery** Revert this documentation commit (restore the prior versions of the listed documents, delete `docs/hardware/ZIGBEE_PI5_CONNECTION_PLAN.md`, restore the prior repo-map description, and rerun `python -B tools/project/build_repo_map.py`). No runtime, data, hardware, cloud or credential state needs recovery.

## 2027-01-01 17:46:10 Asia/Calcutta (UTC+05:30) - OpenCode, organize workspace navigation and private credentials placement

- **Date, time and author** 2027-01-01 17:46:10 +05:30 (Asia/Calcutta, UTC+05:30), OpenCode (DeepSeek V4.1 Flash), at the owner's request to organize the whole repository.
- **Changed paths** `AGENTS.md`, `README.md`, `docs/development/PROJECT_STRUCTURE.md`, `tools/project/build_repo_map.py`, `tools/project/check_workspace.py`, `docs/development/REPOSITORY_MAP.md`, `docs/development/development.md`; local private `.work/README.md` and the local ignored Firebase admin JSON moved from the workspace root to `.work/credentials/` (no tracked credential file).
- **What changed** Added a top-level Repository layout table to `README.md` linking every active source root, the speech tester, `docs/`, `tools/project/`, `artifacts/`, `archive/` and private `.work/`. Updated `AGENTS.md`, `PROJECT_STRUCTURE.md`, `.work/README.md` and `build_repo_map.py` so private service-account/cloud credential files are documented and kept under `.work/credentials/` instead of the repository root; the local root Firebase admin JSON was moved there without modifying its bytes. Updated `check_workspace.py` to enumerate every tracked active Markdown document from Git for local-link checking (excluding deliberate historical originals under `archive/` while retaining archive index READMEs), raising coverage from 49 to 79 documents and from 403 to 422 local links. Regenerated `REPOSITORY_MAP.md`.
- **Why needed** The repository already had component, documentation, evidence and archive conventions, but the root entry point did not list every top-level directory, a private service-account key was sitting loose in the visible repository root despite the `.work/` private-material rule, and the workspace link checker covered only a hand-picked subset of active Markdown files.
- **Why this decision** Keeping the root limited to project entry/navigation files plus the established component and documentation directories makes the workspace easier to scan and keeps credentials inside the ignored private `.work/` area. The layout table is a concise index rather than a duplicate of `PROJECT_STRUCTURE.md`. Enumerating tracked Markdown from Git makes documentation checks automatic for future active docs while preserving historical archive text unchanged.
- **Validation** `python -B tools/project/build_repo_map.py` rewrote the map; `python -B tools/project/build_repo_map.py --check` printed "Repository map is current."; `python -B tools/project/check_workspace.py` passed with 8 components, 79 documents, 422 local links and 600 repository-map files checked and `errors: []`; `python -B -m py_compile tools/project/check_workspace.py tools/project/build_repo_map.py` passed; `git diff --check` passed. Moving the ignored credential file verified the SHA-256 hash before and after the local move and confirmed zero `*firebase-adminsdk*.json` files remain at the repository root. The optional `python -B tools/project/check_workspace.py --record archive/organization/2026-11-13/manifest.json` historical-snapshot check still reports the dated baseline's pre-reorganization paths (for example the earlier architecture PNG and local diagnostic screenshots); those later intentional moves predate this change and do not affect the routine workspace check. No code, runtime, hardware or website changes were made, so component suites and Pi checks were not rerun.
- **Known gaps and risks** Tooling/documentation organization only; the repository's runtime, hardware, Pi, cloud, clinical and website verification status is unchanged. Historical archive documents retain their original archived content and links. The private credential file remains local and is not part of Git history or any tracked artifact.
- **Rollback and recovery** Revert this parent commit and rerun `python -B tools/project/build_repo_map.py` to restore the prior map; if needed, move the local credential JSON from `.work/credentials/` back to the repository root. No runtime, data, hardware, cloud or website state needs recovery. The private `.work/README.md` edit is local-only and can be reverted independently.
