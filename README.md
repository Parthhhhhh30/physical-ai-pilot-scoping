# Physical AI: From Data to Customer Pilot

**Parth Vijay Udnoor**

**[View the live case study](https://physical-ai-pilot-scoping.vercel.app)**

## Problem

When does more robotics data justify more review effort?

This completed pilot-scoping study compared overhead-only review (A) with overhead plus two wrist cameras (B). The task was to identify the first clearly visible separation of a cup lid from its cup in short research demonstrations from the [original pinned ALOHA dataset](https://huggingface.co/datasets/lerobot/aloha_static_vinh_cup/tree/5d4fa67c0543d7f87cacffed638e1d2f25498427).

## Findings

| Observed measure | A: overhead | B: overhead + wrists |
| --- | ---: | ---: |
| Episodes marked visible | 8/12 | 8/12 |
| Uncertain | 2/12 | 2/12 |
| Not observed | 2/12 | 2/12 |
| Mean elapsed seconds per trial | 19.95 | 24.70 |

The same eight episodes were marked visible in both conditions. None of the four overhead-unresolved episodes became visible with added views. Two episodes changed between uncertain and not observed.

The median paired time difference, B minus A, was +1.38 seconds. First-pass and second-pass means across both conditions were 26.62 and 18.03 seconds. The timing effect is **indeterminate** because of order effects, skew, one novice reviewer and the small sample. Reported visibility is not verified accuracy.

## Method

One novice reviewer completed **28 human trials**, including **4 calibration trials** excluded from analysis. The **12 paired research episodes** produced **24 held-out observations**. Six episodes were A-first and six B-first, with the opposite condition in the second pass. Both conditions retained the overhead view at the same size on a 1440 × 360 canvas.

The reviewer watched each full clip before choosing visible, uncertain or not observed. Visible outcomes included a timestamp; replay and seeking were permitted. Elapsed time includes loading, viewing and local interaction, and excludes onboarding, data transfer, expert QA and rework.

The [decision brief](evidence/decision_brief.md), [trial results](evidence/trial_results.csv), [schedule](evidence/schedule.json), [observations](evidence/observations.json) and [manifest](evidence/manifest.json) preserve the recorded result.

## Reproducibility

From the repository root, using Python 3 and its standard library:

```sh
python3 verify_evidence.py
python3 -m unittest -v
```

The verifier checks the recorded source manifest against 44 expected source hashes, validates the schedule and 28 observations, regenerates both reports in a temporary directory, and compares them byte for byte. It does not download or recheck source media bytes. The six tests cover scheduling, invalid records, source-hash checking, incomplete analysis, synthetic analysis and a synthetic local HTTP workflow. Test observations are fixtures, not additional study evidence.

**No source clips are needed to reproduce the reports.** The original runner, `python3 run.py --prepare-only`, downloads clips and prepares review media using curl, FFmpeg and ffprobe. Use that path only to reproduce preparation or prepare a new study. `python3 run.py` starts preparation and a human annotation session; it is not the report-reproduction command. No preparation or new human study was run for this publication package.

The original recorded Mac verification covered six tests, 44 source hashes, 70 media files, 28 derived decodes, 28 observations and exact reproduction of both reports. Independent Claude review was read-only, not an independent test run. See the [validation record](docs/VALIDATION.md) for checks actually run on this local package and environment limits.

The static case-study files are in `site/`. Its `vercel.json` specifies static hosting with framework `null`, output directory `.` and no build command. It uses local assets, system fonts and no JavaScript or dependencies. The site is published at the live case-study link above.

## Scope and limitations

This is a scoping study, not a production evaluation. It has no gold labels, verified accuracy, model-performance result, Encord integration, measured production productivity or ROI. Short laboratory demonstrations do not represent customer operating conditions. Same-reviewer agreement and repeated exposure cannot establish correctness or isolate the effect of camera context.

The overhead-first escalation scenario in the report is hypothetical, not a measured third workflow. It reuses separate recorded passes and assumes overhead-visible labels are retained without further checks, potentially leaving errors undetected.

A customer pilot needs expert reference labels, a meaningful taxonomy, a representative sample, multiple reviewers, agreed quality and time thresholds, and measured escalation yield. Begin with the simplest review configuration and establish whether added context produces correct, useful resolutions at an acceptable review cost.

Parth Vijay Udnoor scoped the study, performed human annotation and interpreted the results. Code was AI-assisted. The public copy corrects the unsupported descriptor “edited” only in the generated report and its generator, using “short laboratory research demonstrations”; observations were unchanged. This publication task did not edit the source or evidence.
