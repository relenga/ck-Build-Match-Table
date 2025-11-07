"""
Unit tests for collector number normalization utilities.
"""

import pytest
from collector_number_helpers import normalize_collector_number, collector_numbers_match


@pytest.mark.parametrize("input_val,expected", [
    ("17 // 4", "17"),
    ("17a", "17a"),
    ("269 (Full Art)", "269"),
    ("182b/214", "182b"),
    ("007A", "7a"),
    ("", ""),
    (None, ""),
    ("   ", ""),  # whitespace only
    ("123", "123"),
    ("0001", "1"),
    ("000A", "a"),  # edge case: only leading zeros before letter
    ("17b // 4", "17b"),  # letter before //
    ("42 (Showcase)", "42"),
    ("5/10", "5"),  # slash without second //
    ("999z", "999z"),
    ("0", "0"),  # single zero
    ("00", "0"),  # multiple zeros
])
def test_normalize_collector_number(input_val, expected):
    """Test collector number normalization with various formats."""
    assert normalize_collector_number(input_val) == expected


@pytest.mark.parametrize("ck_num,mtgjson_num,expected", [
    ("007A", "7a", True),
    ("17 // 4", "17", True),
    ("182b/214", "182b", True),
    ("", "17", False),
    (None, "17", False),
    ("17", "", False),
    ("17", None, False),
    ("17a", "17b", False),
    ("269 (Full Art)", "269", True),
    ("   ", "123", False),  # whitespace vs number
    ("0001", "1", True),  # leading zeros
    ("17A", "17a", True),  # case insensitive
])
def test_collector_numbers_match(ck_num, mtgjson_num, expected):
    """Test collector number matching logic."""
    assert collector_numbers_match(ck_num, mtgjson_num) == expected


def test_normalize_collector_number_edge_cases():
    """Test edge cases for normalization."""
    # Non-standard formats
    assert normalize_collector_number("123abc456") == "123abc"  # stops at first non-alphanumeric sequence
    assert normalize_collector_number("!@# 123") == ""  # starts with non-alphanumeric
    assert normalize_collector_number("123 // 456 // 789") == "123"  # multiple //
    
    # Various whitespace
    assert normalize_collector_number("  17a  ") == "17a"
    assert normalize_collector_number("\t269\n") == "269"


def test_collector_numbers_match_edge_cases():
    """Test edge cases for matching."""
    # Both empty/None
    assert collector_numbers_match("", "") == False
    assert collector_numbers_match(None, None) == False
    
    # Same after normalization
    assert collector_numbers_match("007A", "7A") == True
    assert collector_numbers_match("17 // 4", "17 (Showcase)") == True


if __name__ == "__main__":
    # Run tests manually if pytest not available
    print("Running manual tests...")
    
    # Test normalize_collector_number
    test_cases = [
        ("17 // 4", "17"),
        ("17a", "17a"),
        ("269 (Full Art)", "269"),
        ("182b/214", "182b"),
        ("007A", "7a"),
        ("", ""),
        (None, ""),
    ]
    
    print("normalize_collector_number tests:")
    all_passed = True
    for input_val, expected in test_cases:
        result = normalize_collector_number(input_val)
        passed = result == expected
        status = "✓" if passed else "✗"
        print(f"  {status} {repr(input_val)} → {repr(result)} (expected {repr(expected)})")
        if not passed:
            all_passed = False
    
    # Test collector_numbers_match
    match_cases = [
        ("007A", "7a", True),
        ("17 // 4", "17", True),
        ("182b/214", "182b", True),
        ("", "17", False),
        (None, "17", False),
        ("17a", "17b", False),
    ]
    
    print("\ncollector_numbers_match tests:")
    for ck, mtgjson, expected in match_cases:
        result = collector_numbers_match(ck, mtgjson)
        passed = result == expected
        status = "✓" if passed else "✗"
        print(f"  {status} {repr(ck)} vs {repr(mtgjson)} → {result} (expected {expected})")
        if not passed:
            all_passed = False
    
    print(f"\nAll tests {'PASSED' if all_passed else 'FAILED'}")