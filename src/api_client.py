"""
API client for LLM calls.

Supports Anthropic Claude API.
Handles rate limiting, retries, and response extraction.
"""

import os
import time
from dataclasses import dataclass

import anthropic
from dotenv import load_dotenv

load_dotenv()


@dataclass
class APIResponse:
    """Structured API response."""
    raw_text: str
    latency_ms: float
    model: str
    input_tokens: int
    output_tokens: int


class AnthropicClient:
    """Client for Anthropic Claude API."""
    
    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 100,
        temperature: float = 0.0,
    ):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
    
    def query(self, prompt: str, max_retries: int = 3) -> APIResponse:
        """
        Send prompt to API, return structured response.
        
        Handles rate limiting with exponential backoff.
        """
        for attempt in range(max_retries):
            try:
                start_time = time.time()
                
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=[{"role": "user", "content": prompt}],
                )
                
                latency_ms = (time.time() - start_time) * 1000
                
                return APIResponse(
                    raw_text=response.content[0].text.strip(),
                    latency_ms=latency_ms,
                    model=self.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens,
                )
            
            except anthropic.RateLimitError:
                wait_time = 2 ** attempt
                print(f"Rate limited. Waiting {wait_time}s...")
                time.sleep(wait_time)
            
            except anthropic.APIError as e:
                if attempt == max_retries - 1:
                    raise
                print(f"API error: {e}. Retrying...")
                time.sleep(1)
        
        raise RuntimeError("Max retries exceeded")


if __name__ == "__main__":
    # Quick test (requires API key)
    client = AnthropicClient()
    resp = client.query("What is 2 + 2? Reply with just the number.")
    print(f"Response: {resp.raw_text}")
    print(f"Latency: {resp.latency_ms:.0f}ms")
