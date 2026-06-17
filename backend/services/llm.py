"""
Groq LLM service for podcast script generation.
Uses the Groq API with llama-3.3-70b-versatile.
Loads prompts from the backend/prompts/ directory.
"""

import json
import re
from pathlib import Path
from groq import Groq

from backend.config import settings


_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def _load_prompt(filename: str) -> str:
    """Load a prompt text file from the prompts directory."""
    filepath = _PROMPTS_DIR / filename
    if not filepath.exists():
        raise FileNotFoundError(f"Prompt file not found: {filepath}")
    return filepath.read_text(encoding="utf-8").strip()


def _build_system_prompt(style: str, target_lines: int, duration_min: int) -> str:
    """Build the system prompt from base + style file."""
    base = _load_prompt("system_base.txt")
    style_text = _load_prompt(f"{style}.txt")

    # Inject metrics into base template
    base = base.replace("{target_lines}", str(target_lines))
    base = base.replace("{duration_min}", str(duration_min))

    return f"{base}\n\n{style_text}"


def _build_user_prompt(content: str, style: str, target_lines: int) -> str:
    """Build the user prompt with the source content."""
    return (
        f"Here is the source content to base the podcast on:\n\n"
        f"---\n{content}\n---\n\n"
        f"Write a {style} podcast script of approximately {target_lines} lines."
    )


def _parse_script_response(response_text: str) -> list[dict]:
    """
    Parse the LLM response into a list of {speaker, text} objects.
    Expects a JSON object with a 'dialogue' array or a raw JSON array. Retries cleaning if initial parse fails.
    """
    text = response_text.strip()

    # Remove markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict) and "dialogue" in parsed and isinstance(parsed["dialogue"], list):
            return parsed["dialogue"]
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    # Try to find a JSON array in the text
    array_match = re.search(r"\[.*\]", text, re.DOTALL)
    if array_match:
        try:
            parsed = json.loads(array_match.group())
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            pass

    raise ValueError(
        "Failed to parse LLM response as JSON. "
        f"Response preview: {response_text[:200]}"
    )


def generate_script(
    content: str,
    style: str,
    duration_min: int,
    target_lines: int,
) -> list[dict]:
    """
    Generate a podcast script using Groq API.

    Args:
        content: The source content to base the script on.
        style: Podcast style (conversational, interview, debate, educational).
        duration_min: Target duration in minutes.
        target_lines: Number of dialogue lines to generate.

    Returns:
        List of dicts with keys "speaker" (int 1|2) and "text" (str).
    """
    api_key = settings.groq_api_key
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")

    model = settings.groq_model

    client = Groq(api_key=api_key)

    system_prompt = _build_system_prompt(style, target_lines, duration_min)
    user_prompt = _build_user_prompt(content, style, target_lines)

    # First attempt with JSON response format
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
        max_tokens=4096,
    )

    response_text = response.choices[0].message.content or ""

    try:
        return _parse_script_response(response_text)
    except ValueError:
        # Retry once with an explicit repair prompt
        repair_prompt = (
            f"Your previous response was not valid JSON. "
            f"Please output ONLY a valid JSON object with a 'dialogue' key containing an array of {{speaker, text}} objects. "
            f"Your previous response was:\n\n{response_text}"
        )

        retry_response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
                {"role": "assistant", "content": response_text},
                {"role": "user", "content": repair_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=4096,
        )

        retry_text = retry_response.choices[0].message.content or ""
        return _parse_script_response(retry_text)