#!/usr/bin/env python3
"""
Run the verification deficit experiment.

Calls the API for each stimulus, saves responses.
Handles interruption gracefully (can resume).
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api_client import AnthropicClient
from src.scorer import score_generation, score_verification


def load_progress(results_path: Path) -> dict:
    """Load existing results if any."""
    if results_path.exists():
        with open(results_path) as f:
            return json.load(f)
    return {"responses": [], "completed_trial_ids": set()}


def save_progress(results: dict, results_path: Path):
    """Save results (for resumability)."""
    # Convert set to list for JSON
    results_copy = results.copy()
    results_copy["completed_trial_ids"] = list(results["completed_trial_ids"])
    with open(results_path, "w") as f:
        json.dump(results_copy, f, indent=2)


def main():
    # Load config
    config_path = Path(__file__).parent.parent / "config" / "study_config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    # Load stimuli
    stimuli_path = Path(__file__).parent.parent / "data" / "stimuli.json"
    if not stimuli_path.exists():
        print("ERROR: Stimuli not found. Run generate_stimuli.py first.")
        sys.exit(1)
    
    with open(stimuli_path) as f:
        stimuli = json.load(f)
    
    # Setup results
    results_dir = Path(__file__).parent.parent / "results"
    results_path = results_dir / "raw_responses.json"
    
    # Load any existing progress
    results = load_progress(results_path)
    if isinstance(results.get("completed_trial_ids"), list):
        results["completed_trial_ids"] = set(results["completed_trial_ids"])
    else:
        results["completed_trial_ids"] = set()
    
    # Filter to incomplete trials
    remaining = [s for s in stimuli if s["trial_id"] not in results["completed_trial_ids"]]
    
    print("=" * 60)
    print("VERIFICATION DEFICIT EXPERIMENT")
    print("=" * 60)
    print(f"Model: {config['model']['name']}")
    print(f"Total trials: {len(stimuli)}")
    print(f"Completed: {len(results['completed_trial_ids'])}")
    print(f"Remaining: {len(remaining)}")
    print("=" * 60)
    
    if not remaining:
        print("All trials complete!")
        return
    
    # Initialize API client
    client = AnthropicClient(
        model=config["model"]["name"],
        max_tokens=config["model"]["max_tokens"],
        temperature=config["model"]["temperature"],
    )
    
    # Run experiment
    start_time = time.time()
    
    for i, stim in enumerate(remaining):
        trial_id = stim["trial_id"]
        condition = stim["condition"]
        
        print(f"\n[{i+1}/{len(remaining)}] Trial {trial_id} ({condition})")
        print(f"  Prompt: {stim['prompt'][:60]}...")
        
        try:
            # Call API
            response = client.query(stim["prompt"])
            
            print(f"  Response: {response.raw_text}")
            print(f"  Latency: {response.latency_ms:.0f}ms")
            
            # Score response
            if condition == "generation":
                scored = score_generation(
                    raw_response=response.raw_text,
                    correct_answer=stim["correct_answer"],
                    trial_id=trial_id,
                )
            else:
                scored = score_verification(
                    raw_response=response.raw_text,
                    is_presented_correct=stim["is_presented_correct"],
                    trial_id=trial_id,
                )
            
            print(f"  Correct: {'✓' if scored.is_correct else '✗'}")
            if scored.scoring_notes:
                print(f"  Note: {scored.scoring_notes}")
            
            # Store result
            result = {
                "trial_id": trial_id,
                "condition": condition,
                "prompt": stim["prompt"],
                "multiplicand": stim["multiplicand"],
                "multiplier": stim["multiplier"],
                "correct_answer": stim["correct_answer"],
                "presented_answer": stim.get("presented_answer"),
                "is_presented_correct": stim.get("is_presented_correct"),
                "raw_response": response.raw_text,
                "extracted_answer": scored.extracted_answer,
                "is_correct": scored.is_correct,
                "scoring_notes": scored.scoring_notes,
                "latency_ms": response.latency_ms,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "timestamp": datetime.now().isoformat(),
            }
            
            results["responses"].append(result)
            results["completed_trial_ids"].add(trial_id)
            
            # Save progress after each trial
            save_progress(results, results_path)
            
            # Rate limiting (be nice to the API)
            time.sleep(0.5)
            
        except KeyboardInterrupt:
            print("\n\nInterrupted! Progress saved.")
            save_progress(results, results_path)
            sys.exit(0)
        
        except Exception as e:
            print(f"  ERROR: {e}")
            # Save progress and continue
            save_progress(results, results_path)
            continue
    
    # Final stats
    elapsed = time.time() - start_time
    print("\n" + "=" * 60)
    print("EXPERIMENT COMPLETE")
    print("=" * 60)
    print(f"Total trials: {len(results['responses'])}")
    print(f"Time elapsed: {elapsed:.1f}s")
    print(f"Results saved to: {results_path}")
    
    # Quick accuracy summary
    gen_correct = sum(1 for r in results["responses"] if r["condition"] == "generation" and r["is_correct"])
    gen_total = sum(1 for r in results["responses"] if r["condition"] == "generation")
    ver_correct = sum(1 for r in results["responses"] if r["condition"] == "verification" and r["is_correct"])
    ver_total = sum(1 for r in results["responses"] if r["condition"] == "verification")
    
    print(f"\nQuick summary:")
    print(f"  Generation: {gen_correct}/{gen_total} = {gen_correct/gen_total:.1%}")
    print(f"  Verification: {ver_correct}/{ver_total} = {ver_correct/ver_total:.1%}")
    print(f"\nRun analyze_results.py for full analysis.")


if __name__ == "__main__":
    main()
