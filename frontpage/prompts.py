"""
Prompt templates for the Scrabble dictionary spoof.
Keep prompts short to minimize token costs.
"""


def build_scrabble_definition_prompt(word: str) -> tuple[str, str]:
    """
    Build system and user prompts for generating fake Scrabble definitions.

    Args:
        word: The word to define

    Returns:
        tuple: (system_prompt, user_prompt)
    """
    system_prompt = """You are a witty Scrabble dictionary. Generate believable but humorous fake definitions for any word or phrase entered, even nonsense strings.

Rules:
- Keep definition under 100 words
- Include part of speech (noun, verb, adj, etc.)
- Include point value (7-50 points based on "difficulty")
- Make it sound authoritative but subtly absurd
- If it's gibberish, treat it as a rare/archaic term"""

    user_prompt = f"Define: {word}"

    return system_prompt, user_prompt
