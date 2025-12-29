# Verification Deficit Replication

**Replication study of the generation-verification asymmetry in LLMs**

## What This Tests

The [Abstraction-Intelligence framework](https://github.com/HillaryDanan/abstraction-intelligence) claims that LLMs show a "verification deficit" for arithmetic: they can generate correct answers (100%) but struggle to verify presented answers (76%).

This study attempts to replicate that finding.

## Theoretical Background

The framework proposes that LLMs lack **Stage 4 (self-referential) capacity**—specifically, the ability to "hold-and-check": maintaining a computed value while comparing it to presented work.

- **Generation:** Compute A × B → output answer
- **Verification:** Compute A × B → hold result → compare to presented C → output Yes/No

The claim: the "hold and compare" step causes failures.

## Quick Start

```bash
# Clone
git clone https://github.com/HillaryDanan/verification-deficit-replication.git
cd verification-deficit-replication

# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Add your API key
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY

# Run everything
python3 scripts/run_all.py
```

## What It Does

1. **Generates 100 stimuli** (50 generation, 50 verification)
   - 3-digit × 2-digit multiplication
   - Verification: 50% correct, 50% off-by-one errors

2. **Runs experiment** (~100 API calls, ~$2-5)
   - Saves progress (can interrupt and resume)
   - Scores responses automatically

3. **Analyzes results**
   - Fisher's exact test
   - Cohen's h effect size
   - 95% confidence intervals
   - Verification breakdown

## Expected Results

| If Framework Is Correct | If Framework Is Wrong |
|------------------------|----------------------|
| Generation > Verification | No difference, or Ver > Gen |
| p < .05, Cohen's h > 0.5 | p > .05 or opposite direction |

## Files

```
verification-deficit-replication/
├── config/
│   └── study_config.yaml     # All parameters
├── data/
│   └── stimuli.json          # Generated stimuli
├── results/
│   ├── raw_responses.json    # All API responses
│   ├── analysis_report.txt   # Full analysis
│   └── results_summary.csv   # For further analysis
├── scripts/
│   ├── generate_stimuli.py
│   ├── run_experiment.py
│   ├── analyze_results.py
│   └── run_all.py
├── src/
│   ├── stimuli.py            # Stimulus generation
│   ├── api_client.py         # API wrapper
│   ├── scorer.py             # Response scoring
│   └── stats.py              # Statistical analysis
└── docs/
    ├── protocol.md           # Full experimental protocol
    └── preregistration.md    # Preregistration template
```

## Limitations

- **Single model:** Claude only; doesn't test GPT-4, etc.
- **Single task:** Arithmetic only
- **Sample size:** N=50 per condition (adequate for large effects)
- **No scaffolding:** Tests raw capability, not best-case

## References

- Baddeley, A. (2000). The episodic buffer. *Trends in Cognitive Sciences*, 4(11), 417-423.
- Agresti, A., & Caffo, B. (2000). Simple and effective confidence intervals for proportions. *The American Statistician*, 54(4), 280-288.

## Author

Part of the [Abstraction-Intelligence](https://github.com/HillaryDanan/abstraction-intelligence) research program.

---

*"Does generation really exceed verification? Let's find out."*
