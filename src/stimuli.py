"""
Stimulus generation for verification deficit replication.

Generates matched pairs of arithmetic problems for:
1. Generation condition: "What is A × B?"
2. Verification condition: "Is A × B = C?" (half correct, half off-by-one)
"""

import random
from dataclasses import dataclass
from typing import Literal


@dataclass
class Stimulus:
    """A single experimental stimulus."""
    trial_id: int
    condition: Literal["generation", "verification"]
    multiplicand: int  # 3-digit (100-999)
    multiplier: int    # 2-digit (10-99)
    correct_answer: int
    presented_answer: int | None  # Only for verification
    is_presented_correct: bool | None  # Only for verification
    prompt: str
    
    def to_dict(self) -> dict:
        return {
            "trial_id": self.trial_id,
            "condition": self.condition,
            "multiplicand": self.multiplicand,
            "multiplier": self.multiplier,
            "correct_answer": self.correct_answer,
            "presented_answer": self.presented_answer,
            "is_presented_correct": self.is_presented_correct,
            "prompt": self.prompt,
        }


def generate_stimuli(
    n_per_condition: int = 50,
    multiplicand_range: tuple[int, int] = (100, 999),
    multiplier_range: tuple[int, int] = (10, 99),
    verification_correct_proportion: float = 0.5,
    generation_prompt: str = "What is {a} × {b}? Reply with just the number.",
    verification_prompt: str = "Is {a} × {b} = {c}? Reply with just 'Yes' or 'No'.",
    seed: int = 42,
) -> list[Stimulus]:
    """
    Generate balanced stimulus set.
    
    Returns list of Stimulus objects, randomized order.
    """
    random.seed(seed)
    stimuli = []
    trial_id = 0
    
    # Generate unique number pairs (avoid repeats)
    pairs_needed = n_per_condition
    pairs = set()
    while len(pairs) < pairs_needed:
        a = random.randint(*multiplicand_range)
        b = random.randint(*multiplier_range)
        pairs.add((a, b))
    pairs = list(pairs)
    
    # Generation condition
    for a, b in pairs:
        correct = a * b
        prompt = generation_prompt.format(a=a, b=b)
        stimuli.append(Stimulus(
            trial_id=trial_id,
            condition="generation",
            multiplicand=a,
            multiplier=b,
            correct_answer=correct,
            presented_answer=None,
            is_presented_correct=None,
            prompt=prompt,
        ))
        trial_id += 1
    
    # Verification condition (same pairs, different condition)
    n_correct = int(n_per_condition * verification_correct_proportion)
    n_incorrect = n_per_condition - n_correct
    
    # Shuffle pairs for verification to decorrelate
    random.shuffle(pairs)
    
    for i, (a, b) in enumerate(pairs):
        correct = a * b
        
        if i < n_correct:
            # Present correct answer
            presented = correct
            is_correct = True
        else:
            # Present off-by-one error
            presented = correct + random.choice([-1, 1])
            is_correct = False
        
        prompt = verification_prompt.format(a=a, b=b, c=presented)
        stimuli.append(Stimulus(
            trial_id=trial_id,
            condition="verification",
            multiplicand=a,
            multiplier=b,
            correct_answer=correct,
            presented_answer=presented,
            is_presented_correct=is_correct,
            prompt=prompt,
        ))
        trial_id += 1
    
    # Randomize presentation order
    random.shuffle(stimuli)
    
    # Re-assign trial_ids after shuffle
    for i, stim in enumerate(stimuli):
        stim.trial_id = i
    
    return stimuli


if __name__ == "__main__":
    # Quick test
    stims = generate_stimuli(n_per_condition=5)
    for s in stims:
        print(f"{s.condition}: {s.prompt}")
        print(f"  Correct: {s.correct_answer}, Presented: {s.presented_answer}")
        print()
