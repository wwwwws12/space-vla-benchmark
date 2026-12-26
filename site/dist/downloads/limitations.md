# Limitations and negative results

## Task validity

The mainline uses fixed scripted T trajectories. It evaluates visibility judgments and semantic stopping in simulation. It does not establish autonomous route planning, real-robot navigation, manipulation, flight dynamics or historical author-campaign equivalence. The separate OpenFly experiments have different inputs and success criteria.

## Lighting and model differences

Seven of nine TRACE model×world groups worsen under the second lighting, while two improve. TRACE is below delay-only in nine baseline and eight second-light groups. These approach lighting comparisons are descriptive. Route identities repeat across models and conditions. Nova's native cloud weights and full request transformations are not independently observable (`campaign_match_verified=false`).

## Online confirmation

Only Qwen's180 baseline dev routes underwent the full online confirmation. Action/pose prefixes and same-answer controller replay agree on180/180. Stop frames agree on164/180, reasons on172/180 and common answers on1229/1258. Those checks have different denominators; none should be called universal bitwise equivalence.

## Cabin repeatability and timing

83/1086 original-light versus online-recaptured frame pairs are below40dB PSNR. This is not a comparison between the intentional two lighting conditions. An offline investigation of83 flagged pairs plus22 controls found no acquisition-association/annotation error. Independent renderer candidates did not eliminate cross-process variation and were not adopted into the formal dataset.

The original300 Cabin routes have a route-inner capture average1.273192s/frame, measured from first capture_begin to last capture_saved, including inter-frame work but excluding initialization, first-pose preparation, shutdown and model HTTP. One route mean exceeds1.5s. The old1.236845s value is a narrower event measure. The HTTP-inclusive online loop remains1.840710s: render0.735464, amortized HTTP0.667040 and save/check/control0.438206s. These boundaries must not be conflated.

## Supplement and failures

MoonA/CabinA first30-route full-frame supplementation was retrospective and descriptive, including fixed dev/test routes. It did not tune prompts/layouts/parameters or rewrite original grades. Raw invalid/UNKNOWN responses and explicit authorized replacement attempts remain in the private engineering audit. Public numerical metrics preserve final outcomes but do not provide the complete request-level audit or billing record.

## Availability

Full image data, third-party assets, weights and private model services are not in this candidate. Licenses and attribution require owner confirmation before publication. The project does not claim that every original document acceptance threshold passed without exception.

## Mixed-task comparisons

The primary comparison was fixed using approach development data. Fusion exceeded the category-specific box threshold by 2.92 percentage points under baseline light (95% route bootstrap interval 0.51 to 5.28). Only Moon × Nova passed two-sided exact McNemar testing after Holm correction across nine groups. Under the second light, the interval included zero and no group passed correction. The image perturbation subset measures changes within each rule on 144 routes. Its 7,776 pairs reuse clean decisions. Twelve truncated Lance responses were manually confirmed and 11 Nova sequences were completed with replacement calls.

## Transfer

The seen-scene OpenFly pilot has eight complete pairs out of 13. The fixed SmallCity replay uses recorded observations. Among 319 comparable demonstrations, native STOP had 74 successes and scale-corrected fusion had 23. A lower count of stops outside the goal region coexisted with more sequences without any stop. No predicted motion was executed in this replay, so it cannot establish closed-loop success in an unseen environment.

### OpenFly · SmallCity closed-loop navigation

In unseen SmallCity, replacing the stopping rule reduced success from 15.61% (49/314) to 2.23% (7/314). Both policies entered the goal region on about 81% of routes. Fusion made fewer explicit stops outside the region, but reached the 100-step limit without stopping on 177 routes, compared with 20 for the native policy.

OpenFly-Agent-7B chose the movements. The two policies shared the start, instruction, observations and actions until their decisions diverged. For fusion, Qwen2.5-VL-3B checked visibility and localized the target from the first Yes. A size prior calibrated on training data, box changes and travel distance informed stopping. If the native policy stopped first, fusion requested a continuation move from the same navigation model.

The goal region lies strictly within 20 evaluation units of the demonstration endpoint. SR uses the final position even at timeout. OSR counts any visit. False stops count explicit stops outside the region. Each rate uses all 314 pairs. Mean queries include navigation, continuation, visibility and localization calls per route for each policy.

Only native succeeded on 46 routes, only fusion on 4, both on 3 and neither on 261. Differences subtract native from fusion. Rate differences are in percentage points. The 95% intervals use 10,000 paired route bootstrap samples with seed 20261220.

One of 346 regular demonstrations lacked an identifiable target. We ran the remaining 345 routes and excluded 31 pairs with 24 decoding failures, 4 unresolved decodes and 3 unresolved movement decisions. Invalid vectors did not count as explicit stops.

Both renderers used compatibility settings. Software rendering yielded 23 complete pairs from 24 routes with 5 native and 0 fusion successes. GPU rendering yielded 291 from 321 with 44 and 7 successes. Route assignment was not randomized, so differences between groups cannot be attributed to the renderer.

The replay and closed-loop studies share routes. Their sample counts cannot be added.
