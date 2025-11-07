"""
Collector number normalization utilities for MTG card matching.

Provides functions to safely normalize and compare collector numbers
between Card Kingdom and MTGJSON datasets.
"""

import re
from typing import Optional


def normalize_collector_number(num: Optional[str]) -> str:
    """
    Normalize collector number formats into a clean form for comparison.
    
    Args:
        num: Raw collector number string (can be None or empty)
        
    Returns:
        Normalized collector number string (lowercase, alphanumeric)
        
    Rules:
        - Return empty string if input is None or empty
        - Split on spaces, take first segment ("269 (Full Art)" → "269")
        - If contains "//", take part before it ("17 // 4" → "17")
        - Strip trailing non-alphanumeric characters
        - Preserve alphabetic suffixes like "a", "b"
        - Remove leading zeros from numeric portion ("007A" → "7a")
        - Always lowercase the result
        
    Examples:
        >>> normalize_collector_number("17 // 4")
        '17'
        >>> normalize_collector_number("17a")
        '17a'
        >>> normalize_collector_number("269 (Full Art)")
        '269'
        >>> normalize_collector_number("182b/214")
        '182b'
        >>> normalize_collector_number("007A")
        '7a'
        >>> normalize_collector_number("")
        ''
        >>> normalize_collector_number(None)
        ''
    """
    if not num:
        return ""
    
    # Convert to string and strip whitespace
    num_str = str(num).strip()
    if not num_str:
        return ""
    
    # Split on spaces, take first segment
    first_segment = num_str.split()[0]
    
    # If contains "//", take part before it
    if "//" in first_segment:
        first_segment = first_segment.split("//")[0].strip()
    
    # If contains "/", take part before it (handles cases like "182b/214")
    if "/" in first_segment:
        first_segment = first_segment.split("/")[0].strip()
    
    # Strip trailing non-alphanumeric characters
    # This regex keeps alphanumeric chars from the start until we hit non-alphanumeric
    match = re.match(r'^([0-9]*[a-zA-Z]*)', first_segment)
    if not match:
        return ""
    
    clean_num = match.group(1)
    if not clean_num:
        return ""
    
    # Remove leading zeros from numeric portion while preserving alphabetic suffixes
    # Split numeric and alphabetic parts
    numeric_match = re.match(r'^(0*)([0-9]+)([a-zA-Z]*)$', clean_num)
    if numeric_match:
        # Remove leading zeros, keep number and suffix
        _, number, suffix = numeric_match.groups()
        clean_num = number + suffix
    
    # Always lowercase the result
    return clean_num.lower()


def collector_numbers_match(ck_num: Optional[str], mtgjson_num: Optional[str]) -> bool:
    """
    Determine if two collector numbers refer to the same card.
    
    Args:
        ck_num: Card Kingdom collector number
        mtgjson_num: MTGJSON collector number
        
    Returns:
        True if both numbers normalize to the same non-empty value, False otherwise
        
    Examples:
        >>> collector_numbers_match("007A", "7a")
        True
        >>> collector_numbers_match("17 // 4", "17")
        True
        >>> collector_numbers_match("182b/214", "182b")
        True
        >>> collector_numbers_match("", "17")
        False
        >>> collector_numbers_match(None, "17")
        False
    """
    normalized_ck = normalize_collector_number(ck_num)
    normalized_mtgjson = normalize_collector_number(mtgjson_num)
    
    # Return True only if both normalized values are non-empty and equal
    return bool(normalized_ck and normalized_mtgjson and normalized_ck == normalized_mtgjson)


if __name__ == "__main__":
    # Quick manual tests
    test_cases = [
        ("17 // 4", "17"),
        ("17a", "17a"),
        ("269 (Full Art)", "269"),
        ("182b/214", "182b"),
        ("007A", "7a"),
        ("", ""),
        (None, ""),
    ]
    
    print("Testing normalize_collector_number:")
    for input_val, expected in test_cases:
        result = normalize_collector_number(input_val)
        status = "✓" if result == expected else "✗"
        print(f"{status} {repr(input_val)} → {repr(result)} (expected {repr(expected)})")
    
    print("\nTesting collector_numbers_match:")
    match_tests = [
        ("007A", "7a", True),
        ("17 // 4", "17", True),
        ("182b/214", "182b", True),
        ("", "17", False),
        (None, "17", False),
        ("17a", "17b", False),
    ]
    
    for ck, mtgjson, expected in match_tests:
        result = collector_numbers_match(ck, mtgjson)
        status = "✓" if result == expected else "✗"
        print(f"{status} {repr(ck)} vs {repr(mtgjson)} → {result} (expected {expected})")