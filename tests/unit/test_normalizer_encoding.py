from aegis.core.normalizer_encoding import normalize_encoding
from aegis.models.normalization import TransformType
import base64

def test_url_decode():
    text = "%48%65%6c%6c%6f"
    res, trans = normalize_encoding(text)
    assert res == "Hello"
    assert TransformType.URL_DECODED in trans

def test_hex_decode():
    text = "48656c6c6f"
    res, trans = normalize_encoding(text)
    assert res == "Hello"
    assert TransformType.HEX_DECODED in trans

def test_base64_decode():
    text = base64.b64encode(b"hello").decode()
    res, trans = normalize_encoding(text)
    assert res == "hello"
    assert TransformType.BASE64_DECODED in trans

def test_recursive_decode():
    text = base64.b64encode(b"hello").decode()
    text = base64.b64encode(text.encode()).decode()
    res, trans = normalize_encoding(text)
    assert res == "hello"
    assert TransformType.BASE64_DECODED in trans

def test_clean_text():
    text = "hello world"
    res, trans = normalize_encoding(text)
    assert res == text
    assert len(trans) == 0

def test_invalid_base64():
    text = "not_base64_string_but_long"
    res, trans = normalize_encoding(text)
    assert res == text

def test_invalid_utf8_base64():
    text = "////"
    res, trans = normalize_encoding(text)
    assert res == text

def test_invalid_utf8_hex():
    text = "ffffff"
    res, trans = normalize_encoding(text)
    assert res == text

def test_invalid_url_decode():
    text = "%ZZ"
    res, trans = normalize_encoding(text)
    assert res == text
