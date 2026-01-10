"""
LLM client wrapper for OpenAI API calls.
Cost-first design with hard limits.
"""
import os
from openai import OpenAI
from typing import Optional


class LLMClient:
    """Thin wrapper around OpenAI client with cost controls."""

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = os.getenv('LLM_MODEL_NAME', 'gpt-4o-mini')
        self.max_output_tokens = int(os.getenv('LLM_MAX_OUTPUT_TOKENS', '300'))

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: Optional[int] = None
    ) -> tuple[str, int, int]:
        """
        Generate completion with token tracking.

        Returns:
            tuple: (response_text, input_tokens, output_tokens)
        """
        max_tokens = max_tokens or self.max_output_tokens

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.7
        )

        content = response.choices[0].message.content
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

        return content, input_tokens, output_tokens
