"""
Statistical analysis for verification deficit replication.

Implements:
1. Proportion comparison (Chi-square / Fisher's exact)
2. Effect size (Cohen's h for proportions)
3. Confidence intervals
4. Power analysis
"""

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass
class ProportionComparison:
    """Results of comparing two proportions."""
    prop1: float
    prop2: float
    n1: int
    n2: int
    difference: float  # prop1 - prop2
    cohens_h: float    # Effect size
    chi2_statistic: float
    chi2_p_value: float
    fisher_p_value: float  # More appropriate for small samples
    ci_lower: float    # 95% CI for difference
    ci_upper: float
    

def cohens_h(p1: float, p2: float) -> float:
    """
    Compute Cohen's h effect size for proportion difference.
    
    h = 2 * (arcsin(sqrt(p1)) - arcsin(sqrt(p2)))
    
    Interpretation (Cohen, 1988):
    - Small: 0.2
    - Medium: 0.5
    - Large: 0.8
    """
    phi1 = 2 * math.asin(math.sqrt(p1))
    phi2 = 2 * math.asin(math.sqrt(p2))
    return phi1 - phi2


def compare_proportions(
    successes1: int,
    n1: int,
    successes2: int,
    n2: int,
) -> ProportionComparison:
    """
    Compare two proportions with full statistical analysis.
    
    Uses:
    - Chi-square test (asymptotic)
    - Fisher's exact test (exact, preferred for small samples)
    - Confidence interval for difference (Agresti-Caffo method)
    """
    p1 = successes1 / n1
    p2 = successes2 / n2
    diff = p1 - p2
    
    # Cohen's h effect size
    h = cohens_h(p1, p2)
    
    # Chi-square test
    contingency = np.array([
        [successes1, n1 - successes1],
        [successes2, n2 - successes2]
    ])
    
    # Handle edge cases
    if np.any(contingency == 0):
        chi2_stat, chi2_p = 0.0, 1.0
    else:
        chi2_stat, chi2_p, _, _ = stats.chi2_contingency(contingency, correction=True)
    
    # Fisher's exact test (preferred for n < 1000 or any cell < 5)
    _, fisher_p = stats.fisher_exact(contingency)
    
    # Agresti-Caffo confidence interval for difference
    # (adds 1 success and 1 failure to each group)
    p1_adj = (successes1 + 1) / (n1 + 2)
    p2_adj = (successes2 + 1) / (n2 + 2)
    se = math.sqrt(p1_adj * (1 - p1_adj) / (n1 + 2) + p2_adj * (1 - p2_adj) / (n2 + 2))
    ci_lower = diff - 1.96 * se
    ci_upper = diff + 1.96 * se
    
    return ProportionComparison(
        prop1=p1,
        prop2=p2,
        n1=n1,
        n2=n2,
        difference=diff,
        cohens_h=h,
        chi2_statistic=chi2_stat,
        chi2_p_value=chi2_p,
        fisher_p_value=fisher_p,
        ci_lower=ci_lower,
        ci_upper=ci_upper,
    )


def power_analysis(
    expected_p1: float,
    expected_p2: float,
    n_per_group: int,
    alpha: float = 0.05,
) -> float:
    """
    Compute statistical power for detecting proportion difference.
    
    Uses normal approximation to binomial.
    """
    h = abs(cohens_h(expected_p1, expected_p2))
    
    # Standard error under null hypothesis (pooled proportion)
    p_pooled = (expected_p1 + expected_p2) / 2
    se_null = math.sqrt(2 * p_pooled * (1 - p_pooled) / n_per_group)
    
    # Standard error under alternative hypothesis
    se_alt = math.sqrt(
        expected_p1 * (1 - expected_p1) / n_per_group +
        expected_p2 * (1 - expected_p2) / n_per_group
    )
    
    # Critical value
    z_crit = stats.norm.ppf(1 - alpha / 2)
    
    # Non-centrality parameter
    ncp = abs(expected_p1 - expected_p2) / se_alt
    
    # Power
    power = 1 - stats.norm.cdf(z_crit - ncp) + stats.norm.cdf(-z_crit - ncp)
    
    return power


def interpret_results(comparison: ProportionComparison, alpha: float = 0.05) -> str:
    """Generate human-readable interpretation of results."""
    lines = []
    
    # Basic stats
    lines.append(f"Generation accuracy: {comparison.prop1:.1%} ({int(comparison.prop1 * comparison.n1)}/{comparison.n1})")
    lines.append(f"Verification accuracy: {comparison.prop2:.1%} ({int(comparison.prop2 * comparison.n2)}/{comparison.n2})")
    lines.append(f"Difference (Gen - Ver): {comparison.difference:+.1%}")
    lines.append(f"95% CI: [{comparison.ci_lower:+.1%}, {comparison.ci_upper:+.1%}]")
    
    # Effect size
    h_abs = abs(comparison.cohens_h)
    if h_abs < 0.2:
        h_interp = "negligible"
    elif h_abs < 0.5:
        h_interp = "small"
    elif h_abs < 0.8:
        h_interp = "medium"
    else:
        h_interp = "large"
    lines.append(f"Effect size (Cohen's h): {comparison.cohens_h:.3f} ({h_interp})")
    
    # Statistical significance
    p = comparison.fisher_p_value  # Prefer Fisher's for this sample size
    if p < alpha:
        lines.append(f"Fisher's exact p = {p:.4f} (significant at α = {alpha})")
    else:
        lines.append(f"Fisher's exact p = {p:.4f} (not significant at α = {alpha})")
    
    # Framework prediction check
    lines.append("")
    lines.append("--- Framework Prediction Check ---")
    if comparison.difference > 0:
        lines.append("✓ Generation > Verification (matches prediction)")
    elif comparison.difference < 0:
        lines.append("✗ Verification > Generation (opposite of prediction)")
    else:
        lines.append("~ No difference observed")
    
    if comparison.difference > 0 and p < alpha:
        lines.append("✓ Effect is statistically significant")
    elif comparison.difference > 0 and p >= alpha:
        lines.append("~ Direction matches but not significant (may need larger N)")
    
    return "\n".join(lines)


if __name__ == "__main__":
    # Test with framework's claimed effect (100% gen, 76% ver)
    print("Testing with claimed effect (100% gen, 76% ver, n=50):")
    result = compare_proportions(50, 50, 38, 50)
    print(interpret_results(result))
    
    print("\n" + "="*50 + "\n")
    
    # Power analysis
    print("Power analysis for detecting 24% difference (100% vs 76%):")
    for n in [25, 50, 100]:
        pwr = power_analysis(1.0, 0.76, n)
        print(f"  N = {n} per group: power = {pwr:.1%}")
