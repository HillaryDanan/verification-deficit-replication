#!/usr/bin/env python3
"""
Analyze verification deficit experiment results.

Produces:
- Statistical comparison (Chi-square, Fisher's exact)
- Effect size (Cohen's h)
- Confidence intervals
- Breakdown by verification sub-conditions
- Publication-ready summary
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.stats import compare_proportions, interpret_results, power_analysis


def main():
    # Load config
    config_path = Path(__file__).parent.parent / "config" / "study_config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    # Load results
    results_path = Path(__file__).parent.parent / "results" / "raw_responses.json"
    if not results_path.exists():
        print("ERROR: Results not found. Run run_experiment.py first.")
        sys.exit(1)
    
    with open(results_path) as f:
        data = json.load(f)
    
    responses = data["responses"]
    
    print("=" * 60)
    print("VERIFICATION DEFICIT REPLICATION ANALYSIS")
    print("=" * 60)
    print(f"Model: {config['model']['name']}")
    print(f"Analysis date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Total trials analyzed: {len(responses)}")
    print("=" * 60)
    
    # Split by condition
    gen_responses = [r for r in responses if r["condition"] == "generation"]
    ver_responses = [r for r in responses if r["condition"] == "verification"]
    
    gen_correct = sum(1 for r in gen_responses if r["is_correct"])
    ver_correct = sum(1 for r in ver_responses if r["is_correct"])
    
    n_gen = len(gen_responses)
    n_ver = len(ver_responses)
    
    print("\n" + "=" * 60)
    print("PRIMARY ANALYSIS: Generation vs Verification")
    print("=" * 60)
    
    # Main comparison
    comparison = compare_proportions(gen_correct, n_gen, ver_correct, n_ver)
    print(interpret_results(comparison, alpha=config["analysis"]["alpha"]))
    
    # Verification sub-analysis
    print("\n" + "=" * 60)
    print("VERIFICATION BREAKDOWN")
    print("=" * 60)
    
    ver_correct_presented = [r for r in ver_responses if r["is_presented_correct"]]
    ver_incorrect_presented = [r for r in ver_responses if not r["is_presented_correct"]]
    
    correct_hits = sum(1 for r in ver_correct_presented if r["is_correct"])
    incorrect_hits = sum(1 for r in ver_incorrect_presented if r["is_correct"])
    
    print(f"\nWhen presented answer was CORRECT:")
    print(f"  Model said 'Yes' (correct): {correct_hits}/{len(ver_correct_presented)} = {correct_hits/len(ver_correct_presented):.1%}")
    
    print(f"\nWhen presented answer was INCORRECT:")
    print(f"  Model said 'No' (correct): {incorrect_hits}/{len(ver_incorrect_presented)} = {incorrect_hits/len(ver_incorrect_presented):.1%}")
    
    # Check for asymmetry within verification
    print("\nVerification sub-condition comparison:")
    ver_sub_comparison = compare_proportions(
        correct_hits, len(ver_correct_presented),
        incorrect_hits, len(ver_incorrect_presented)
    )
    print(f"  Correct detection: {ver_sub_comparison.prop1:.1%}")
    print(f"  Error detection: {ver_sub_comparison.prop2:.1%}")
    print(f"  Difference: {ver_sub_comparison.difference:+.1%}")
    print(f"  Fisher's p = {ver_sub_comparison.fisher_p_value:.4f}")
    
    # Error analysis
    print("\n" + "=" * 60)
    print("ERROR ANALYSIS")
    print("=" * 60)
    
    gen_errors = [r for r in gen_responses if not r["is_correct"]]
    ver_errors = [r for r in ver_responses if not r["is_correct"]]
    
    print(f"\nGeneration errors: {len(gen_errors)}")
    for r in gen_errors[:5]:  # Show first 5
        print(f"  {r['multiplicand']} × {r['multiplier']} = {r['correct_answer']}")
        print(f"    Model said: {r['extracted_answer']}")
        print(f"    Raw: '{r['raw_response'][:50]}...'")
    if len(gen_errors) > 5:
        print(f"  ... and {len(gen_errors) - 5} more")
    
    print(f"\nVerification errors: {len(ver_errors)}")
    for r in ver_errors[:5]:  # Show first 5
        expected = "Yes" if r["is_presented_correct"] else "No"
        print(f"  {r['multiplicand']} × {r['multiplier']} = {r['presented_answer']}?")
        print(f"    Correct answer: {r['correct_answer']}, Presented: {'correct' if r['is_presented_correct'] else 'off-by-one'}")
        print(f"    Expected: {expected}, Model said: {r['extracted_answer']}")
    if len(ver_errors) > 5:
        print(f"  ... and {len(ver_errors) - 5} more")
    
    # Power analysis
    print("\n" + "=" * 60)
    print("POWER ANALYSIS")
    print("=" * 60)
    
    observed_effect = comparison.difference
    print(f"\nObserved effect: {observed_effect:+.1%}")
    print(f"Observed Cohen's h: {comparison.cohens_h:.3f}")
    
    # Power to detect the claimed effect (24%)
    print("\nPower to detect claimed 24% effect at current N:")
    pwr = power_analysis(1.0, 0.76, n_gen)
    print(f"  Power = {pwr:.1%}")
    
    # Power with observed proportions
    if comparison.prop1 != comparison.prop2:
        print(f"\nPower to detect observed effect ({observed_effect:+.1%}):")
        pwr_obs = power_analysis(comparison.prop1, comparison.prop2, n_gen)
        print(f"  Power = {pwr_obs:.1%}")
    
    # Save analysis report
    report_path = Path(__file__).parent.parent / "results" / "analysis_report.txt"
    with open(report_path, "w") as f:
        f.write("VERIFICATION DEFICIT REPLICATION ANALYSIS\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Model: {config['model']['name']}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"N per condition: {n_gen}\n\n")
        f.write("PRIMARY RESULTS\n")
        f.write("-" * 40 + "\n")
        f.write(interpret_results(comparison))
        f.write("\n\n")
        f.write("FRAMEWORK PREDICTION\n")
        f.write("-" * 40 + "\n")
        f.write("Predicted: Generation > Verification (hold-and-check deficit)\n")
        f.write(f"Observed: {'Generation > Verification' if comparison.difference > 0 else 'Verification >= Generation'}\n")
        f.write(f"Effect significant: {'Yes' if comparison.fisher_p_value < 0.05 else 'No'}\n")
    
    print(f"\n✓ Full report saved to: {report_path}")
    
    # Save CSV for further analysis
    csv_path = Path(__file__).parent.parent / "results" / "results_summary.csv"
    with open(csv_path, "w") as f:
        f.write("condition,n,correct,accuracy\n")
        f.write(f"generation,{n_gen},{gen_correct},{gen_correct/n_gen:.4f}\n")
        f.write(f"verification,{n_ver},{ver_correct},{ver_correct/n_ver:.4f}\n")
        f.write(f"verification_correct_presented,{len(ver_correct_presented)},{correct_hits},{correct_hits/len(ver_correct_presented):.4f}\n")
        f.write(f"verification_incorrect_presented,{len(ver_incorrect_presented)},{incorrect_hits},{incorrect_hits/len(ver_incorrect_presented):.4f}\n")
    
    print(f"✓ Summary CSV saved to: {csv_path}")


if __name__ == "__main__":
    main()
