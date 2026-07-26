from aegis.core.normalizer_homoglyph import normalize_homoglyphs
from aegis.models.normalization import TransformType

def test_mixed_cyrillic():
    # 'a' is Cyrillic \u0430
    text = "pаssword"
    res, trans = normalize_homoglyphs(text)
    assert res == "password"
    assert TransformType.HOMOGLYPH_MAPPED in trans

def test_pure_cyrillic():
    # all cyrillic
    text = "ассрх"
    res, trans = normalize_homoglyphs(text)
    assert res == text
    assert len(trans) == 0

def test_clean_text():
    text = "password"
    res, trans = normalize_homoglyphs(text)
    assert res == text
    assert len(trans) == 0
