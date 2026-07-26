"""Pipeline orchestrator for input normalization."""
from aegis.models.normalization import NormalizationReport, TransformType
from aegis.core.normalizer_unicode import normalize_unicode
from aegis.core.normalizer_encoding import normalize_encoding
from aegis.core.normalizer_homoglyph import normalize_homoglyphs

def normalize_input(text: str) -> NormalizationReport:
    """
    Runs the full normalization pipeline on the input text.
    
    @param text {str} The raw input string.
    @returns {NormalizationReport} The normalization report with applied transforms.
    """
    transforms = []
    
    # 1. Encoding
    text_e, trans_e = normalize_encoding(text)
    transforms.extend(trans_e)
    
    # 2. Unicode
    text_u, trans_u = normalize_unicode(text_e)
    transforms.extend(trans_u)
    
    # 3. Homoglyph
    text_h, trans_h = normalize_homoglyphs(text_u)
    transforms.extend(trans_h)
    
    was_modified = text_h != text
    is_suspicious = was_modified and len(transforms) > 1
    
    return NormalizationReport(
        original_text=text,
        normalized_text=text_h,
        was_modified=was_modified,
        is_suspicious=is_suspicious,
        transforms=transforms
    )
