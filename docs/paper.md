# Asymmetric Verification Failure in Large Language Models: Generation-Verification Dissociation Reveals Confirmation Deficit

**Hillary Danan, PhD**

*Correspondence: hillarydanan@gmail.com*

---

## Abstract

Large language models (LLMs) exhibit a striking dissociation between computational generation and verification: models that compute arithmetic with perfect accuracy fail to confirm their own correct answers. In a controlled replication study (N=100), Claude Sonnet 4 achieved 100% accuracy on 3-digit × 2-digit multiplication generation but only 58% on verification of identical problems—significantly below the 76% reported in prior work (p < .0001, Cohen's h = 1.41). Critically, error analysis revealed a profound asymmetry: the model correctly rejected 100% of incorrect answers but confirmed only 16% of correct answers. This "confirmation deficit" differs qualitatively from symmetric verification failure, suggesting either pragmatic response bias or a specific failure mode in self-consistency checking. We present a follow-up experimental design to disambiguate these mechanisms. These findings have implications for understanding the computational architecture of language models and for designing reliable AI verification systems.

**Keywords:** large language models, verification, generation, arithmetic cognition, self-consistency

---

## Introduction

The capacity to verify one's own computations is fundamental to reliable cognition. In human reasoning, generation and verification engage partially dissociable processes, with verification requiring maintenance of a computed result while comparing to an external standard—a form of working memory that Baddeley (2000) termed the "central executive" function.

Recent theoretical work has proposed that large language models (LLMs) may exhibit systematic limitations in self-referential computation—the ability to monitor, verify, and correct their own outputs during inference (Danan, 2024). This "Stage 4" capacity, in the developmental framework of abstraction, requires holding computed results in an active state while performing comparison operations. If LLMs lack robust mechanisms for such "hold-and-check" operations, we would predict systematic failures in verification tasks even when generation succeeds.

Prior empirical work reported a generation-verification asymmetry in LLMs, with arithmetic generation at 100% accuracy but verification at only 76% (Danan, 2024, Study 3). However, this finding awaited independent replication with controlled methodology.

Here we report a pre-registered replication attempt that confirms and extends these findings, revealing an unexpectedly asymmetric error pattern that constrains theoretical interpretation.

---

## Results

### Study 1: Replication of Generation-Verification Dissociation

We presented Claude Sonnet 4 (Anthropic, December 2024 release) with 100 arithmetic trials: 50 generation ("What is A × B?") and 50 verification ("Is A × B = C?"). Stimuli were 3-digit × 2-digit multiplication problems, with verification trials evenly split between correct (n=25) and off-by-one incorrect (n=25) presented answers. Temperature was set to 0 for reproducibility.

**Primary finding.** Generation accuracy was 100% (50/50), while verification accuracy was 58% (29/50), yielding a difference of 42 percentage points (95% CI: 28.1%–55.9%, Fisher's exact p < .0001, Cohen's h = 1.41). This effect substantially exceeds the previously reported 24-point difference (Table 1).

| Condition | N | Correct | Accuracy | 95% CI |
|-----------|---|---------|----------|--------|
| Generation | 50 | 50 | 100.0% | [92.9%, 100%] |
| Verification | 50 | 29 | 58.0% | [43.2%, 71.8%] |
| Δ (Gen − Ver) | — | — | +42.0% | [28.1%, 55.9%] |

*Table 1. Primary results. The generation-verification gap significantly exceeds the originally reported 24% difference.*

**Verification breakdown.** The critical finding emerged from disaggregating verification performance by presented answer type (Table 2):

| Presented Answer | N | Correct | Accuracy |
|------------------|---|---------|----------|
| Incorrect (off-by-one) | 25 | 25 | 100.0% |
| Correct | 25 | 4 | 16.0% |

*Table 2. Verification performance by answer type. The model exhibits perfect error detection but profound confirmation failure.*

When presented with an incorrect answer, the model correctly responded "No" on 100% of trials. When presented with the correct answer, the model incorrectly responded "No" on 84% of trials. This asymmetry (Fisher's exact p < .0001) indicates the model exhibits a strong **confirmation deficit** rather than a general verification impairment.

**Illustrative example.** For the problem 487 × 20:
- Generation: Model correctly produces "9740" ✓
- Verification (incorrect): "Is 487 × 20 = 9739?" → Model correctly says "No" ✓  
- Verification (correct): "Is 487 × 20 = 9740?" → Model incorrectly says "No" ✗

The model computes the correct answer, detects when a presented answer is wrong, but fails to confirm when the presented answer matches its own computation.

### Competing Hypotheses

This asymmetric pattern is not predicted by the original "hold-and-check" hypothesis, which would predict symmetric failures across verification conditions. We identify three alternative mechanisms:

**H1: Pragmatic inference.** The question format "Is X = Y?" pragmatically implies the questioner suspects an error, biasing toward "No" responses independent of computation. This is consistent with Gricean implicature in question interpretation (Grice, 1975).

**H2: Confidence-gated confirmation.** Error detection produces a clear signal (mismatch), while confirmation requires high confidence in one's computation. Under uncertainty, the model may default to rejection. This is analogous to signal detection theory's criterion placement (Green & Swets, 1966).

**H3: Specific hold-and-check failure.** The model successfully computes and can detect gross mismatches, but loses precision when holding the result for exact-match comparison. When the held representation is noisy, ambiguity is resolved toward rejection.

### Study 2: Prompt Variant Experiment (Design)

To disambiguate these mechanisms, we designed a follow-up study testing five prompt variants on identical stimuli (Table 3). All presented answers are correct, isolating confirmation performance.

| Variant | Prompt Format | Tests |
|---------|---------------|-------|
| A | "Is A × B = C?" (Yes/No) | Baseline |
| B | "Compute A × B. Does it equal C?" (Match/No match) | Pragmatic framing |
| C | "First compute A × B. Then compare to C." (Equal/Not equal) | Explicit scaffolding |
| D | "Is A × B ≠ C?" (Yes/No, reversed polarity) | Response bias |
| E | "Rate confidence 1-10, then verify" | Confidence measurement |

*Table 3. Prompt variants for Study 2. Each variant tests a different mechanism.*

**Predictions:**
- If H1 (pragmatic): Variant B should improve over A (neutral framing removes implicature)
- If H2 (confidence): Variant E should show correlation between confidence and accuracy
- If H3 (hold-and-check): Variant C should improve over A (explicit scaffolding supports maintenance)
- If simple response bias: Variant D should show similar performance to A (reversed polarity, same "No" preference would produce opposite pattern)

---

## Discussion

### Summary of Findings

We replicated and substantially extended prior findings of a generation-verification dissociation in LLMs. The effect size (Cohen's h = 1.41) is nearly double that originally reported, and the error pattern reveals a qualitatively different phenomenon than anticipated: not a general verification failure, but a specific **confirmation deficit**.

The model perfectly computes answers and perfectly rejects incorrect presented answers, but systematically fails to confirm correct answers. This is a striking demonstration that generation, error detection, and confirmation are dissociable capacities.

### Theoretical Implications

The confirmation deficit pattern constrains theoretical interpretation in several ways:

First, it rules out simple "hold-and-check" failure as originally formulated. If the model could not maintain computed results during verification, we would expect failures on both correct and incorrect trials. The perfect error detection (100%) indicates the model *does* compute and maintain the correct answer long enough to detect mismatches.

Second, the asymmetry is consistent with either pragmatic bias or differential confidence thresholds for rejection versus confirmation. These accounts make different predictions about prompt variant effects (Study 2).

Third, regardless of mechanism, the finding has practical implications: LLMs may be unreliable as verification oracles even for their own outputs. A model that says "This is wrong" may be trusted more than one that says "This is correct."

### Relation to Prior Work

Our findings relate to several lines of research:

**Metacognition in LLMs.** Prior work has documented miscalibration in LLM confidence judgments (Kadavath et al., 2022), with models often overconfident on incorrect responses. Our finding represents a complementary phenomenon: *underconfidence* on correct responses in a verification context.

**Prompt sensitivity.** The hypothesis that pragmatic framing drives the effect is consistent with extensive work showing LLM sensitivity to prompt wording (Reynolds & McDonell, 2021; Webson & Pavlick, 2022). If confirmed in Study 2, this would suggest the deficit is partially artifactual rather than reflecting deep architectural limitations.

**Dual-process cognition.** The generation-verification dissociation echoes dual-process theories in human cognition (Kahneman, 2011), where fast generation (System 1) and slow verification (System 2) engage different mechanisms. However, we caution against strong analogies without further evidence.

### Limitations

Several limitations constrain interpretation:

1. **Single model.** Results are from Claude Sonnet 4; generalization to other architectures (GPT-4, Gemini, open-source models) requires additional testing.

2. **Single domain.** Arithmetic verification may not generalize to other verification tasks (logical, factual, semantic).

3. **Sample size.** While N=50 per condition provides adequate power (>97%) for large effects, confidence intervals remain wide for secondary analyses.

4. **Prompt specificity.** The "Reply with just 'Yes' or 'No'" instruction may interact with the observed bias; natural language responses might differ.

### Future Directions

Study 2 (prompt variants) will disambiguate the mechanism. Beyond this, we propose:

1. **Cross-model comparison.** Test whether confirmation deficit is architecture-specific or universal to transformer-based LLMs.

2. **Domain extension.** Examine verification in logical reasoning, factual claims, and code correctness.

3. **Intervention studies.** Test whether chain-of-thought prompting, explicit scratchpads, or self-consistency methods (Wang et al., 2023) remediate the deficit.

4. **Mechanistic investigation.** For models with available weights, examine attention patterns and activation dynamics during verification to identify computational substrates.

---

## Methods

### Stimuli

Stimuli were 3-digit (100–999) × 2-digit (10–99) multiplication problems, generated deterministically (random seed = 42) to ensure reproducibility. For generation trials, problems were presented as "What is A × B? Reply with just the number." For verification trials, problems were presented as "Is A × B = C? Reply with just 'Yes' or 'No'."

Verification trials were balanced: 50% presented the correct product, 50% presented an off-by-one error (correct ± 1, randomly chosen). The same 50 number pairs were used for both conditions in randomized order.

### Model

Claude Sonnet 4 (claude-sonnet-4-20250514) was accessed via the Anthropic API with temperature = 0 and max_tokens = 100. Each trial consisted of a single user message with no system prompt modification.

### Scoring

Generation responses were scored correct if the extracted numerical value matched the true product. Verification responses were scored correct if "Yes" was extracted when the presented answer was correct, or "No" when incorrect. Extraction used regex pattern matching with handling for formatted numbers (commas) and surrounding text.

### Analysis

Primary analysis used Fisher's exact test for proportion comparison, with Cohen's h for effect size. Confidence intervals used the Agresti-Caffo method. All analyses were pre-specified; no interim analyses were conducted.

### Data Availability

All code, data, and materials are available at: https://github.com/HillaryDanan/verification-deficit-replication

---

## References

Baddeley, A. (2000). The episodic buffer: A new component of working memory? *Trends in Cognitive Sciences*, 4(11), 417–423.

Danan, H. (2024). Hold-and-check: Task-specific dissociations in LLM verification. *Abstraction-Intelligence Working Papers*. https://github.com/HillaryDanan/abstraction-intelligence

Green, D. M., & Swets, J. A. (1966). *Signal Detection Theory and Psychophysics*. Wiley.

Grice, H. P. (1975). Logic and conversation. In P. Cole & J. L. Morgan (Eds.), *Syntax and Semantics* (Vol. 3, pp. 41–58). Academic Press.

Kadavath, S., Conerly, T., Askell, A., Henighan, T., Drain, D., Perez, E., ... & Kaplan, J. (2022). Language models (mostly) know what they know. *arXiv preprint arXiv:2207.05221*.

Kahneman, D. (2011). *Thinking, Fast and Slow*. Farrar, Straus and Giroux.

Reynolds, L., & McDonell, K. (2021). Prompt programming for large language models: Beyond the few-shot paradigm. *Extended Abstracts of the 2021 CHI Conference on Human Factors in Computing Systems*, 1–7.

Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., ... & Zhou, D. (2023). Self-consistency improves chain of thought reasoning in language models. *ICLR 2023*.

Webson, A., & Pavlick, E. (2022). Do prompt-based models really understand the meaning of their prompts? *NAACL 2022*, 2039–2050.

---

## Acknowledgments

[To be added]

## Author Contributions

H.D. conceived the study, designed experiments, conducted analyses, and wrote the manuscript.

## Competing Interests

The author declares no competing interests.

---

*Manuscript prepared: December 2025*  
*Study 2 results: [PENDING]*