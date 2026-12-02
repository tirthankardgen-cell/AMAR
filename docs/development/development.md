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
