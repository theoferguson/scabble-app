"""
Service layer for LLM features.
Business logic separated from views.
"""
import hashlib
from django.core.cache import cache
from .llm_client import LLMClient
from .prompts import build_scrabble_definition_prompt
from .models import LLMUsage


MAX_INPUT_LENGTH = 100  # characters


class ScrabbleDictionaryService:
    """Service for generating fake Scrabble definitions."""

    def __init__(self):
        self.client = LLMClient()

    def get_definition(self, word: str, ip_address: str) -> dict:
        """
        Get or generate a definition for the given word.

        Args:
            word: Word to define
            ip_address: User's IP for logging

        Returns:
            dict with 'definition', 'cached', 'tokens_used' keys
        """
        # Validate input length
        if len(word) > MAX_INPUT_LENGTH:
            raise ValueError(f"Input too long. Max {MAX_INPUT_LENGTH} characters.")

        word = word.strip()
        if not word:
            raise ValueError("Word cannot be empty.")

        # Check cache first
        cache_key = self._get_cache_key(word)
        cached_result = cache.get(cache_key)

        if cached_result:
            return {
                'definition': cached_result,
                'cached': True,
                'tokens_used': 0
            }

        # Generate new definition
        system_prompt, user_prompt = build_scrabble_definition_prompt(word)
        raw_response, input_tokens, output_tokens = self.client.generate(
            system_prompt, user_prompt
        )

        # Parse structured response: POINTS|||DEFINITION|||DIFFICULTY
        parts = raw_response.strip().split('|||')
        if len(parts) != 3:
            raise ValueError("Invalid response format from LLM")

        points, definition, difficulty = [p.strip() for p in parts]

        structured_definition = {
            'points': points,
            'definition': definition,
            'difficulty': difficulty
        }

        total_tokens = input_tokens + output_tokens

        # Log usage
        LLMUsage.objects.create(
            ip_address=self._hash_ip(ip_address),
            feature='scrabble_definition',
            word=word[:50],  # Store truncated for privacy
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cached=False
        )

        # Cache for future requests
        cache.set(cache_key, structured_definition, timeout=60*60*24*7)  # 7 days

        return {
            'definition': structured_definition,
            'cached': False,
            'tokens_used': total_tokens
        }

    def _get_cache_key(self, word: str) -> str:
        """Generate cache key for a word."""
        normalized = word.lower().strip()
        return f"scrabble_def:{hashlib.md5(normalized.encode()).hexdigest()}"

    def _hash_ip(self, ip_address: str) -> str:
        """Hash IP address for privacy."""
        return hashlib.sha256(ip_address.encode()).hexdigest()[:16]
