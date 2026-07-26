"""
Normalization models
"""
from pydantic import BaseModel
from typing import List
from enum import Enum

class TransformType(str, Enum):
    BASE64_DECODED = "BASE64_DECODED"
    HEX_DECODED = "HEX_DECODED"
    URL_DECODED = "URL_DECODED"
    UNICODE_NORMALIZED = "UNICODE_NORMALIZED"
    BIDI_STRIPPED = "BIDI_STRIPPED"
    INVISIBLE_CHARS_STRIPPED = "INVISIBLE_CHARS_STRIPPED"
    HOMOGLYPH_MAPPED = "HOMOGLYPH_MAPPED"
    WHITESPACE_TRIMMED = "WHITESPACE_TRIMMED"

class NormalizationReport(BaseModel):
    original_text: str
    normalized_text: str
    was_modified: bool
    is_suspicious: bool
    transforms: List[TransformType]
