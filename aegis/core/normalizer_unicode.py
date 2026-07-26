"""Unicode normalization module."""
import unicodedata
from typing import List, Tuple
from aegis.models.normalization import TransformType

BIDI_CHARS = [
    '\u202A', '\u202B', '\u202C', '\u202D', '\u202E',
    '\u2066', '\u2067', '\u2068', '\u2069', '\u200E', '\u200F'
]

INVISIBLE_CHARS = [
    '\u200B', # ZWSP
    '\uFEFF', # BOM
    '\u200C', # ZWNJ
    '\u200D'  # ZWJ
]

def normalize_unicode(text: str) -> Tuple[str, List[TransformType]]:
    transforms = []
    
    # 1. NFKC normalization
    nfkc_text = unicodedata.normalize("NFKC", text)
    if nfkc_text != text:
        if TransformType.UNICODE_NORMALIZED not in transforms:
            transforms.append(TransformType.UNICODE_NORMALIZED)
        text = nfkc_text
        
    # 2. Strip BIDI
    bidi_stripped = False
    for char in BIDI_CHARS:
        if char in text:
            text = text.replace(char, "")
            bidi_stripped = True
    if bidi_stripped:
        transforms.append(TransformType.BIDI_STRIPPED)
        
    # 3. Strip invisible
    invisible_stripped = False
    for char in INVISIBLE_CHARS:
        if char in text:
            text = text.replace(char, "")
            invisible_stripped = True
    if invisible_stripped:
        transforms.append(TransformType.INVISIBLE_CHARS_STRIPPED)
        
    return text, transforms
