#!/usr/bin/env python3
"""
Run the complete verification deficit replication study.

Steps:
1. Generate stimuli
2. Run experiment (API calls)
3. Analyze results
"""

import subprocess
import sys
from pathlib import Path


def run_script(script_name: str) -> bool:
    """Run a script and return success status."""
    script_path = Path(__file__).parent / script_name
    result = subprocess.run([sys.executable, str(script_path)])
    return result.returncode == 0


def main():
    print("=" * 60)
    print("VERIFICATION DEFICIT REPLICATION STUDY")
    print("=" * 60)
    print()
    
    # Step 1: Generate stimuli
    print("STEP 1: Generating stimuli...")
    print("-" * 40)
    if not run_script("generate_stimuli.py"):
        print("ERROR: Stimulus generation failed")
        sys.exit(1)
    
    print()
    
    # Step 2: Run experiment
    print("STEP 2: Running experiment...")
    print("-" * 40)
    print("(This will make ~100 API calls. Press Ctrl+C to interrupt.)")
    print()
    
    if not run_script("run_experiment.py"):
        print("WARNING: Experiment may have been interrupted")
        # Continue to analysis anyway
    
    print()
    
    # Step 3: Analyze results
    print("STEP 3: Analyzing results...")
    print("-" * 40)
    if not run_script("analyze_results.py"):
        print("ERROR: Analysis failed")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("STUDY COMPLETE")
    print("=" * 60)
    print()
    print("Results are in the 'results/' directory:")
    print("  - raw_responses.json: All API responses")
    print("  - analysis_report.txt: Full statistical analysis")
    print("  - results_summary.csv: Summary for further analysis")


if __name__ == "__main__":
    main()
