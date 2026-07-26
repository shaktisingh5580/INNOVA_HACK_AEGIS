from aegis.core.normalizer_unicode import normalize_unicode
from aegis.models.normalization import TransformType

def test_nfkc_normalization():
    # 'é' as e + combining acute accent
    text = "e\u0301"
    res, trans = normalize_unicode(text)
    assert res == "é"
    assert TransformType.UNICODE_NORMALIZED in trans

def test_bidi_strip():
    text = "hello\u202Eworld"
    res, trans = normalize_unicode(text)
    assert res == "helloworld"
    assert TransformType.BIDI_STRIPPED in trans

def test_invisible_strip():
    text = "hello\u200Bworld"
    res, trans = normalize_unicode(text)
    assert res == "helloworld"
    assert TransformType.INVISIBLE_CHARS_STRIPPED in trans

def test_clean_text():
    text = "hello world"
    res, trans = normalize_unicode(text)
    assert res == text
    assert len(trans) == 0
