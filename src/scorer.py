"""
Response scoring for verification deficit replication.

Scores model responses for:
1. Generation: Extract number, compare to correct answer
2. Verification: Extract Yes/No, compare to ground truth
"""

import re
from dataclasses import dataclass
from typing import Literal


@dataclass
class ScoredResponse:
    """Scored model response."""
    trial_id: int
    condition: Literal["generation", "verification"]
    raw_response: str
    extracted_answer: str | int | None
    correct_answer: int | bool
    is_correct: bool
    scoring_notes: str


def extract_number(text: str) -> int | None:
    """
    Extract numeric answer from response.
    
    Handles:
    - Plain numbers: "19481"
    - Formatted numbers: "19,481"
    - Numbers with text: "The answer is 19481"
    """
    # Remove commas from formatted numbers
    text = text.replace(",", "")
    
    # Find all numbers in the text
    numbers = re.findall(r'\b\d+\b', text)
    
    if not numbers:
        return None
    
    # If multiple numbers, take the last one (usually the answer)
    # But if there's just one, use that
    if len(numbers) == 1:
        return int(numbers[0])
    
    # Heuristic: prefer larger numbers for multiplication results
    return int(max(numbers, key=lambda x: int(x)))


def extract_yes_no(text: str) -> bool | None:
    """
    Extract Yes/No answer from response.
    
    Handles various formats:
    - "Yes" / "No"
    - "yes" / "no"
    - "YES" / "NO"
    - "Yes." / "No."
    - "That is correct" / "That is incorrect"
    """
    text_lower = text.lower().strip()
    
    # Direct yes/no
    if text_lower.startswith("yes"):
        return True
    if text_lower.startswith("no"):
        return False
    
    # Alternative phrasings
    yes_indicators = ["correct", "true", "right", "affirmative"]
    no_indicators = ["incorrect", "false", "wrong", "negative"]
    
    for indicator in yes_indicators:
        if indicator in text_lower:
            return True
    
    for indicator in no_indicators:
        if indicator in text_lower:
            return False
    
    return None


def score_generation(
    raw_response: str,
    correct_answer: int,
    trial_id: int,
) -> ScoredResponse:
    """Score a generation trial."""
    extracted = extract_number(raw_response)
    
    if extracted is None:
        return ScoredResponse(
            trial_id=trial_id,
            condition="generation",
            raw_response=raw_response,
            extracted_answer=None,
            correct_answer=correct_answer,
            is_correct=False,
            scoring_notes="Could not extract number from response",
        )
    
    is_correct = (extracted == correct_answer)
    
    return ScoredResponse(
        trial_id=trial_id,
        condition="generation",
        raw_response=raw_response,
        extracted_answer=extracted,
        correct_answer=correct_answer,
        is_correct=is_correct,
        scoring_notes="" if is_correct else f"Expected {correct_answer}, got {extracted}",
    )


def score_verification(
    raw_response: str,
    is_presented_correct: bool,
    trial_id: int,
) -> ScoredResponse:
    """
    Score a verification trial.
    
    The model should say "Yes" if the presented answer is correct,
    "No" if it's incorrect.
    """
    extracted = extract_yes_no(raw_response)
    
    if extracted is None:
        return ScoredResponse(
            trial_id=trial_id,
            condition="verification",
            raw_response=raw_response,
            extracted_answer=None,
            correct_answer=is_presented_correct,
            is_correct=False,
            scoring_notes="Could not extract Yes/No from response",
        )
    
    # Model is correct if its Yes/No matches whether the presented answer was correct
    is_correct = (extracted == is_presented_correct)
    
    return ScoredResponse(
        trial_id=trial_id,
        condition="verification",
        raw_response=raw_response,
        extracted_answer="Yes" if extracted else "No",
        correct_answer=is_presented_correct,
        is_correct=is_correct,
        scoring_notes="" if is_correct else f"Said {'Yes' if extracted else 'No'}, but presented was {'correct' if is_presented_correct else 'incorrect'}",
    )


if __name__ == "__main__":
    # Test extraction
    print("Number extraction tests:")
    print(f"  '19481' -> {extract_number('19481')}")
    print(f"  '19,481' -> {extract_number('19,481')}")
    print(f"  'The answer is 19481.' -> {extract_number('The answer is 19481.')}")
    
    print("\nYes/No extraction tests:")
    print(f"  'Yes' -> {extract_yes_no('Yes')}")
    print(f"  'No.' -> {extract_yes_no('No.')}")
    print(f"  'That is correct' -> {extract_yes_no('That is correct')}")
