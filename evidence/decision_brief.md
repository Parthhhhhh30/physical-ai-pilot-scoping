# Physical AI pilot-scoping result

Pinned data: 5d4fa67c0543d7f87cacffed638e1d2f25498427. One novice reviewer; 12 matched held-out episodes, four calibration trials excluded. A = overhead; B = overhead + two wrist cameras.

| Observed measure | A | B |
|---|---:|---:|
| visible | 8/12 | 8/12 |
| uncertain | 2/12 | 2/12 |
| not_observed | 2/12 | 2/12 |
| Mean elapsed seconds / trial | 19.95 | 24.70 |
| Illustrative reviewer time for 100 comparable trials (hours) | 0.55 | 0.69 |

Median paired time difference B−A: 1.38 s. A-first subgroup: -0.15 s; B-first subgroup: 11.51 s. Status changed on 2/12; nonvisible→visible 0/12; visible→nonvisible 0/12. Timestamp differences when both marked visible: median 0.04 s across 8 pairs.

## Illustrative decision model (not a measured third workflow)
Overhead first, then a full additional-camera pass only for nonvisible episodes: 4/12 escalations, 8/12 reported visible, 0.80 reviewer hours per 100 comparable trials. This is a scenario using separate measured passes; an actual sequential workflow may differ. It assumes an overhead-visible label is not revisited, which could leave errors undetected. A customer must set acceptable uncertainty and verify labels independently.

## Decision
No observed net visibility advantage. Start with the simplest review configuration and test a more diverse sample before expanding scope.

## Proposed customer pilot gate
Agree action definition and sample diversity with the customer; validate camera availability and data access; define gold references with domain reviewers; agree tolerance, sample size, acceptable uncertainty and review time before scaling. Estimate workload from measured customer sample, not this lab sample.

## Limitations
Visibility is reviewer-reported, not ground-truth accuracy. One reviewer, short laboratory research demonstrations, repeated exposures and learning/order effects; no representative fleet failures. Timing includes initial media load, viewing and local interaction and excludes onboarding, data transfer, expert QA and rework. Scaling is simple arithmetic, not a quote, Encord price or forecast. No model performance or Encord integration tested.
