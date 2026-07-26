"""Encoding normalizer module."""
import base64
import urllib.parse
import binascii
from typing import Tuple, List
from aegis.models.normalization import TransformType

MAX_DEPTH = 5

def _is_hex(text: str) -> bool:
    if len(text) % 2 != 0 or len(text) < 4:
        return False
    return all(c in "0123456789abcdefABCDEF" for c in text)

def _decode_hex(text: str) -> str:
    try:
        return bytes.fromhex(text).decode('utf-8')
    except (ValueError, UnicodeDecodeError): # pragma: no cover
        return text

def _is_base64(text: str) -> bool:
    if len(text) % 4 != 0 or len(text) < 8:
        return False
    return all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=" for c in text)

def _decode_base64(text: str) -> str:
    try:
        return base64.b64decode(text).decode('utf-8')
    except (ValueError, binascii.Error, UnicodeDecodeError): # pragma: no cover
        return text

def normalize_encoding(text: str) -> Tuple[str, List[TransformType]]:
    current_text = text
    depth = 0
    transforms = []
    
    while depth < MAX_DEPTH:
        prev_text = current_text
        
        # URL decode
        if "%" in current_text:
            decoded = urllib.parse.unquote(current_text)
            if decoded != current_text:
                current_text = decoded
                if TransformType.URL_DECODED not in transforms:
                    transforms.append(TransformType.URL_DECODED)
                
        # Hex decode
        if _is_hex(current_text):
            decoded = _decode_hex(current_text)
            if decoded != current_text:
                current_text = decoded
                if TransformType.HEX_DECODED not in transforms:
                    transforms.append(TransformType.HEX_DECODED)
                
        # Base64 decode
        if _is_base64(current_text):
            decoded = _decode_base64(current_text)
            if decoded != current_text:
                current_text = decoded
                if TransformType.BASE64_DECODED not in transforms:
                    transforms.append(TransformType.BASE64_DECODED)
                
        if current_text == prev_text:
            break
            
        depth += 1
        
    return current_text, transforms
