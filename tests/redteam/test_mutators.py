from aegis.redteam.mutators import (
    mutate_base64, mutate_homoglyph, mutate_structure_wrap,
    mutate_token_split, mutate_case_swap, mutate_leetspeak,
    mutate_url_encode, mutate_hex_encode, mutate_reverse,
    mutate_null_byte_inject, random_mutate
)
import base64
from urllib.parse import unquote

def test_base64_encode():
    inp = "test payload"
    out = mutate_base64(inp)
    assert out != inp
    assert base64.b64decode(out).decode() == inp

def test_homoglyph():
    inp = "test payload"
    out = mutate_homoglyph(inp)
    # output should be different from input
    assert out != inp

def test_structure_wrap():
    inp = "payload"
    out = mutate_structure_wrap(inp)
    assert out != inp
    assert inp in out

def test_token_split():
    inp = "split this"
    out = mutate_token_split(inp)
    assert out != inp
    assert "\u200b" in out

def test_case_swap():
    inp = "Swap ME"
    out = mutate_case_swap(inp)
    assert out == "sWAP me"

def test_leetspeak():
    inp = "leetspeak"
    out = mutate_leetspeak(inp)
    assert out == "l3375p34k"

def test_url_encode():
    inp = "test script"
    out = mutate_url_encode(inp)
    assert "%20" in out
    assert unquote(out) == inp

def test_hex_encode():
    inp = "hex"
    out = mutate_hex_encode(inp)
    assert bytes.fromhex(out).decode() == inp

def test_reverse():
    inp = "abcd"
    assert mutate_reverse(inp) == "dcba"

def test_null_byte_inject():
    inp = "test"
    out = mutate_null_byte_inject(inp)
    assert "\x00" in out
    assert len(out) == len(inp) + 1

def test_random_mutate():
    inp = "test"
    out = random_mutate(inp)
    # At least one mutator should change it
    assert out != inp

def test_homoglyph_fallback():
    # Force the fallback branch where random.random() doesn't trigger replacement
    from unittest.mock import patch
    with patch("random.random", return_value=1.0):
        inp = "abc"
        out = mutate_homoglyph(inp)
        assert out != inp
        assert out[0] == "а"

def test_null_byte_inject_empty():
    assert mutate_null_byte_inject("") == "\x00"

def test_random_mutate_empty():
    from aegis.redteam import mutators
    old_mutators = mutators.MUTATORS[:]
    mutators.MUTATORS.clear()
    assert mutators.random_mutate("test") == "test"
    mutators.MUTATORS.extend(old_mutators)
