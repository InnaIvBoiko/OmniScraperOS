"""
app/core/security.py
--------------------
Utility functions for API key masking, input sanitisation, and query cleaning.
Centralising security helpers ensures consistent protection across the app.
"""

import html
import re


def mask_api_key(key: str) -> str:
    """
    Mask an API key for safe logging or display.
    Shows only the first 4 and last 4 characters.

    Example:  "sk-abcdefghijklmnop"  →  "sk-a**********mnop"
    """
    if not key or len(key) <= 8:
        return "****"
    return f"{key[:4]}{'*' * (len(key) - 8)}{key[-4:]}"


def sanitize_input(text: str) -> str:
    """
    Sanitise generic user text input to prevent XSS and injection attacks.
    - Escapes HTML special characters (<, >, &, ", ').
    - Strips null bytes.
    - Caps length at 10 000 characters.
    """
    if not isinstance(text, str):
        return ""
    text = html.escape(text)          # Escape HTML entities
    text = text.replace("\x00", "")   # Remove null bytes
    return text[:10_000]              # Prevent oversized payloads


def sanitize_search_query(query: str) -> str:
    """
    Sanitise a search query string before sending it to external APIs.
    - Removes characters that could be used for shell / API injection.
    - Strips leading/trailing whitespace.
    - Caps at 500 characters.
    """
    if not isinstance(query, str):
        return ""
    # Remove characters with injection potential in query strings
    query = re.sub(r'[<>{}\|\\^`\[\]]', "", query)
    query = query.strip()
    return query[:500]
