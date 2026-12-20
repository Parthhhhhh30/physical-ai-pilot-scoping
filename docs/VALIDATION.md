# Validation record

Local publication-package validation on 20 December 2026. Only `README.md`, this file and `site/` were authored for this task. The study source, tests, verifier and evidence were left unchanged.

## Evidence reproduction

`python3 verify_evidence.py` **passed**. It checked the source manifest against the expected pinned source hashes, confirmed the 28 observations and paired schedule, and reproduced `trial_results.csv` and `decision_brief.md` byte for byte in a temporary directory.

This is validation of recorded manifest values and report reproduction, not a fresh verification of downloaded media. No source clips were downloaded, no preparation was rerun and no new human observations were collected.

## Automated tests

`python3 -m unittest -v` ran all six tests: **five passed, one failed**.

- Passed: synthetic analysis, invalid-record rejection, incomplete-study rejection, paired scheduling and source-hash checks.
- Failed: `test_http.HTTPTests.test_complete_workflow`. The server thread did not signal readiness within four seconds. A separate local socket-bind check returned `PermissionError: [Errno 1] Operation not permitted`, consistent with the execution environment blocking the local HTTP server.

The HTTP workflow was not verified in this environment. The test and application were not altered to work around the restriction.

## Original recorded verification

The original recorded Mac verification covered **six tests, 44 source hashes, 70 media files, 28 derived decodes, 28 observations and exact reproduction of both reports**. These are the original recorded checks, not a claim that media checks were rerun for this publication package.

Independent Claude review was **read-only**. It was not an independent test execution and does not replace the reproducibility checks.

The public report and generator corrected the unsupported word “edited” to describe short laboratory research demonstrations. That correction was confined to those two artifacts before this publication task. The human observations were unchanged.

## Static publication checks

Local static checks **passed**:

- HTML tags are balanced, IDs are unique, and the page has one main landmark, one primary heading and semantic navigation. A skip link, visible keyboard-focus styles, labelled figures and table headers support accessibility.
- All local HTML assets, fragment targets and Markdown links resolve. The paired-outcome table contains all 12 held-out episodes. First-pass and second-pass means were recomputed from the recorded observations and agree with the public copy.
- Primary, secondary and accent text combinations checked at 4.66:1 or higher, exceeding the WCAG AA 4.5:1 text-contrast threshold. This is a targeted colour check, not a full accessibility audit.
- The static hosting configuration parses correctly. There are no scripts, external fonts, third-party media or CSS imports. Public prose contains no em dashes.
- SHA-256 comparisons against a local pre-edit baseline confirmed that all 13 existing source, evidence and configuration files outside the permitted publication paths were unchanged.

Responsive CSS includes layout changes at 1100 and 760 pixels, flexible figures, wrapping navigation, a mobile single-column layout and reduced-motion support. These rules were inspected statically. **Rendered desktop/mobile layouts, keyboard interaction and the browser console were not verified:** the browser tool reported that its access host was unavailable. No screenshots were taken. A local HTTP preview could not run because loopback socket binding is blocked.

External link destinations use HTTPS. The dataset URL matches the revision and dataset named by the original runner; the repository URL matches the supplied publication destination. External availability and the repository's `main` branch document URL were not checked over the network. Local link checks do not establish that those remote resources are available.

## Interpretation limits

The observations are reported visibility judgments by one novice reviewer. They do not establish gold-label accuracy, an Encord integration, production productivity or ROI. Timing remains indeterminate because of order, skew and sample size. The escalation scenario is hypothetical and was not a third measured workflow.

## Hosting handoff

`site/vercel.json` configures framework `null`, output directory `.` and an empty build command. The website has no backend, third-party media, external fonts, scripts or dependencies. Hosting should use `site/` as its project root. During the initial isolated build check, no push or deployment was performed.


## Final publication verification

Subsequent recorded Mac terminal output confirmed all six tests passed and exact reproduction of both reports. Desktop and mobile screenshots were captured; mobile visual quality has not been independently inspected. The initial isolated HTTP test failure above is retained as historical evidence and was not bypassed.

The four committed static-site files were deployed to the existing Vercel project without altering the study source or observations. Vercel reported production READY, and a cloud browser loaded the public [case study](https://physical-ai-pilot-scoping.vercel.app/) and rendered its desktop opening section. The README links to that public URL. No paid upgrade or additional data collection was required.
