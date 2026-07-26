from aegis.core.normalizer_pipeline import normalize_input
from aegis.models.normalization import TransformType
import base64

def test_pipeline_full():
    # Base64 encoded mixed homoglyph + bidi
    # original: "pаssword\u202E" ('a' is cyrillic)
    payload = "pаssword\u202E"
    encoded = base64.b64encode(payload.encode('utf-8')).decode('utf-8')
    report = normalize_input(encoded)
    
    assert report.normalized_text == "password"
    assert report.was_modified is True
    assert report.is_suspicious is True
    assert TransformType.BASE64_DECODED in report.transforms
    assert TransformType.BIDI_STRIPPED in report.transforms
    assert TransformType.HOMOGLYPH_MAPPED in report.transforms

def test_pipeline_clean():
    text = "normal text"
    report = normalize_input(text)
    assert report.normalized_text == "normal text"
    assert report.was_modified is False
    assert report.is_suspicious is False
    assert len(report.transforms) == 0
