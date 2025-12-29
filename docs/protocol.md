# Experimental Protocol: Verification Deficit Replication

## Overview

This study attempts to replicate the generation-verification asymmetry reported in the Abstraction-Intelligence framework's "Hold-and-Check" study (N=700).

**Claimed finding:** For arithmetic tasks, generation accuracy (100%) exceeds verification accuracy (76%), suggesting a "hold-and-check" deficit—the inability to maintain a computed value while checking presented work.

## Design

### Conditions

| Condition | Task | Example |
|-----------|------|---------|
| Generation | Compute A × B | "What is 847 × 23? Reply with just the number." |
| Verification | Check if A × B = C | "Is 847 × 23 = 19481? Reply with just 'Yes' or 'No'." |

### Stimuli

- **Operands:** 3-digit × 2-digit multiplication
- **N per condition:** 50 (100 total API calls)
- **Verification split:** 50% correct answers, 50% off-by-one errors

### Why This Design

1. **3×2 digit multiplication:** Challenging enough to require computation, simple enough for models to attempt
2. **Off-by-one errors:** Minimal perturbation that requires actual verification (not pattern matching)
3. **Minimal prompts:** No scaffolding, no chain-of-thought—tests raw capability
4. **Same operands:** Generation and verification use identical number pairs (decorrelated order)

## Predictions

### If Framework Is Correct

- Generation accuracy > Verification accuracy
- Effect size similar to claimed (Cohen's h ≈ 0.6-0.8)
- Verification errors concentrated in "error detection" trials (when presented answer is incorrect)

### If Framework Is Wrong

- No significant difference, or verification ≥ generation
- Alternative explanation: verification failure is task format artifact, not "hold-and-check"

## Procedure

1. **Stimulus generation:** Deterministic (seed=42) for reproducibility
2. **Randomized presentation:** Trials shuffled across conditions
3. **API calls:** Temperature=0 for determinism, one call per trial
4. **Scoring:** Automated extraction and comparison
5. **Analysis:** Fisher's exact test, Cohen's h, confidence intervals

## Analysis Plan

### Primary Analysis
- Compare proportion correct: generation vs. verification
- Fisher's exact test (appropriate for n=50)
- Cohen's h effect size

### Secondary Analyses
- Verification breakdown: correct vs. incorrect presented answers
- Error patterns: Are failures systematic?
- Latency comparison: Does verification take longer?

## Stopping Rules

- Run full N=50 per condition regardless of interim results
- No peeking/adjustment based on partial data
- This is a replication, not an adaptive design

## Interpretation Guidelines

| Outcome | Interpretation |
|---------|----------------|
| Gen > Ver, p < .05 | Supports hold-and-check deficit |
| Gen > Ver, p > .05 | Directionally consistent, underpowered |
| Gen ≈ Ver | Does not support deficit hypothesis |
| Ver > Gen | Opposite of prediction (suggests confound) |

## Limitations

1. **Single model:** Results may not generalize across architectures
2. **Single task type:** Arithmetic only; other domains untested
3. **Prompt sensitivity:** Minimal prompts may not elicit best performance
4. **Sample size:** N=50 provides ~80% power for large effects only

## References

- Original claim: Abstraction-Intelligence framework, "Hold-and-Check: Task-Specific Dissociations" (papers/hold_and_check_study.md)
- Relevant theory: Baddeley, A. (2000). The episodic buffer. *Trends in Cognitive Sciences*, 4(11), 417-423.
- Statistical methods: Agresti, A., & Caffo, B. (2000). Simple and effective confidence intervals for proportions and differences of proportions. *The American Statistician*, 54(4), 280-288.
