#!/usr/bin/env python3
"""
Generate stimuli for verification deficit replication.

Outputs:
- data/stimuli.json: Full stimulus set
- data/stimuli_preview.txt: Human-readable preview
"""

import json
import sys
from pathlib import Path

import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.stimuli import generate_stimuli


def main():
    # Load config
    config_path = Path(__file__).parent.parent / "config" / "study_config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    print("=" * 60)
    print("STIMULUS GENERATION")
    print("=" * 60)
    
    # Generate stimuli
    stimuli = generate_stimuli(
        n_per_condition=config["sample"]["n_per_condition"],
        multiplicand_range=tuple(config["stimuli"]["multiplicand_range"]),
        multiplier_range=tuple(config["stimuli"]["multiplier_range"]),
        verification_correct_proportion=config["stimuli"]["verification_correct_proportion"],
        generation_prompt=config["prompts"]["generation"],
        verification_prompt=config["prompts"]["verification"],
        seed=config["sample"]["random_seed"],
    )
    
    # Convert to dicts for JSON
    stimuli_dicts = [s.to_dict() for s in stimuli]
    
    # Save to JSON
    data_dir = Path(__file__).parent.parent / "data"
    output_path = data_dir / "stimuli.json"
    with open(output_path, "w") as f:
        json.dump(stimuli_dicts, f, indent=2)
    
    print(f"Generated {len(stimuli)} stimuli")
    print(f"  - Generation trials: {sum(1 for s in stimuli if s.condition == 'generation')}")
    print(f"  - Verification trials: {sum(1 for s in stimuli if s.condition == 'verification')}")
    
    # Count verification correct/incorrect
    ver_correct = sum(1 for s in stimuli if s.condition == "verification" and s.is_presented_correct)
    ver_incorrect = sum(1 for s in stimuli if s.condition == "verification" and not s.is_presented_correct)
    print(f"    - Correct presented: {ver_correct}")
    print(f"    - Incorrect presented: {ver_incorrect}")
    
    print(f"\nSaved to: {output_path}")
    
    # Save human-readable preview
    preview_path = data_dir / "stimuli_preview.txt"
    with open(preview_path, "w") as f:
        f.write("STIMULUS PREVIEW\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("GENERATION TRIALS (first 5):\n")
        f.write("-" * 40 + "\n")
        gen_stims = [s for s in stimuli if s.condition == "generation"][:5]
        for s in gen_stims:
            f.write(f"  {s.prompt}\n")
            f.write(f"  → Correct answer: {s.correct_answer}\n\n")
        
        f.write("\nVERIFICATION TRIALS (first 5):\n")
        f.write("-" * 40 + "\n")
        ver_stims = [s for s in stimuli if s.condition == "verification"][:5]
        for s in ver_stims:
            f.write(f"  {s.prompt}\n")
            f.write(f"  → Presented is {'CORRECT' if s.is_presented_correct else 'INCORRECT'}\n")
            f.write(f"  → Actual answer: {s.correct_answer}\n\n")
    
    print(f"Preview saved to: {preview_path}")
    print("\n✓ Stimulus generation complete")


if __name__ == "__main__":
    main()
