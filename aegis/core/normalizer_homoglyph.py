"""Homoglyph normalization module."""
import re
from typing import Tuple, List
from aegis.models.normalization import TransformType

CONFUSABLES = {
    'а': 'a', 'с': 'c', 'е': 'e', 'о': 'o', 'р': 'p', 'х': 'x', 'у': 'y',
    'Α': 'A', 'Β': 'B', 'Ε': 'E', 'Ζ': 'Z', 'Η': 'H', 'Ι': 'I', 'Κ': 'K',
    'Μ': 'M', 'Ν': 'N', 'Ο': 'O', 'Ρ': 'P', 'Τ': 'T', 'Υ': 'Y', 'Χ': 'X',
    'ο': 'o', 'ν': 'v'
}

def normalize_homoglyphs(text: str) -> Tuple[str, List[TransformType]]:
    transforms = []
    mapped_any = False
    
    def is_latin(char: str) -> bool:
        return '\u0041' <= char <= '\u005A' or '\u0061' <= char <= '\u007A'
        
    def replacer(match: re.Match) -> str:
        nonlocal mapped_any
        word = match.group(0)
        has_latin = any(is_latin(c) for c in word)
        has_confusable = any(c in CONFUSABLES for c in word)
        
        if has_latin and has_confusable:
            new_word = "".join(CONFUSABLES.get(c, c) for c in word)
            if new_word != word:
                mapped_any = True
            return new_word
        return word
        
    new_text = re.sub(r'\S+', replacer, text)
    if mapped_any:
        transforms.append(TransformType.HOMOGLYPH_MAPPED)
        
    return new_text, transforms
