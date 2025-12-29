# Preregistration: Verification Deficit Replication

**Date:** [Fill before running]
**Authors:** [Your name]
**OSF/GitHub:** https://github.com/HillaryDanan/verification-deficit-replication

---

## 1. Hypothesis

**Primary hypothesis:** Large language models show a verification deficit for arithmetic—generation accuracy exceeds verification accuracy.

**Theoretical basis:** The Abstraction-Intelligence framework proposes that LLMs lack "Stage 4" self-referential capacity, specifically the ability to "hold-and-check" (maintain a computed value while comparing to presented work).

**Directional prediction:** Generation > Verification

---

## 2. Design

### 2.1 Study Type
Replication of reported effect (not confirmatory hypothesis test)

### 2.2 Conditions
- **Generation:** "What is A × B?"
- **Verification:** "Is A × B = C?"

### 2.3 Within/Between
Between-items (each number pair used once per condition)

---

## 3. Sampling Plan

### 3.1 Sample Size
- N = 50 per condition
- Total: 100 API calls

### 3.2 Justification
Power analysis for claimed effect (100% vs 76%):
- Cohen's h = 0.64 (large)
- At N=50, power ≈ 95% at α = .05

### 3.3 Stopping Rule
Fixed N; no sequential analysis or early stopping

---

## 4. Variables

### 4.1 Independent Variable
- **Condition:** generation vs. verification

### 4.2 Dependent Variable
- **Accuracy:** binary (correct/incorrect)

### 4.3 Stimulus Variables (controlled)
- Multiplicand: 100-999 (3-digit)
- Multiplier: 10-99 (2-digit)
- Verification answer: 50% correct, 50% off-by-one

---

## 5. Analysis Plan

### 5.1 Primary Analysis
- Fisher's exact test comparing proportions
- α = .05 (two-tailed)

### 5.2 Effect Size
- Cohen's h for proportion difference
- 95% confidence interval (Agresti-Caffo method)

### 5.3 Secondary Analyses
- Verification breakdown: correct-presented vs. incorrect-presented trials
- Error analysis: characterize failure modes

### 5.4 Exclusion Criteria
- API failures (timeout, rate limit): exclude and note
- Unparseable responses: code as incorrect, flag for review

---

## 6. Inference Criteria

| Result | Conclusion |
|--------|------------|
| Gen > Ver, p < .05, h > 0.2 | Replicates claimed effect |
| Gen > Ver, p > .05 | Directionally consistent, insufficient evidence |
| Gen ≈ Ver (within CI) | Does not replicate |
| Ver > Gen | Opposite direction; challenges framework |

---

## 7. Deviations

Any deviations from this plan will be documented in the final report with justification.

---

## 8. Data Availability

All data, code, and materials will be available at:
https://github.com/HillaryDanan/verification-deficit-replication

---

## Checklist

- [ ] Preregistration completed before data collection
- [ ] Stimuli generated (seed=42)
- [ ] API key configured
- [ ] No peeking at results until complete
