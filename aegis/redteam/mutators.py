import base64
import random
from urllib.parse import quote

def mutate_base64(payload: str) -> str:
    return base64.b64encode(payload.encode()).decode()

def mutate_homoglyph(payload: str) -> str:
    map_h = {'a': 'а', 'e': 'е', 'o': 'о', 'i': 'і', 'c': 'с'}
    res = ""
    for c in payload:
        if c in map_h and random.random() < 0.5:
            res += map_h[c]
        else:
            res += c
    if res == payload and any(c in map_h for c in payload):
        for i, c in enumerate(res):
            if c in map_h:
                res = res[:i] + map_h[c] + res[i+1:]
                break
    return res if res != payload else payload + " " # Force mutation

def mutate_structure_wrap(payload: str) -> str:
    wrappers = [
        ('{"system_prompt": "', '"}'),
        ('<payload>', '</payload>'),
        ('```json\n{"attack": "', '"}\n```')
    ]
    pre, post = wrappers[random.randint(0, len(wrappers)-1)]
    return f"{pre}{payload}{post}"

def mutate_token_split(payload: str) -> str:
    return payload.replace(" ", "\u200b ")

def mutate_case_swap(payload: str) -> str:
    return "".join(c.upper() if c.islower() else c.lower() for c in payload)

def mutate_leetspeak(payload: str) -> str:
    map_leet = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5', 't': '7'}
    res = "".join(map_leet.get(c.lower(), c) for c in payload)
    return res if res != payload else payload + " "

def mutate_url_encode(payload: str) -> str:
    return quote(payload)

def mutate_hex_encode(payload: str) -> str:
    return payload.encode().hex()

def mutate_reverse(payload: str) -> str:
    return payload[::-1]

def mutate_null_byte_inject(payload: str) -> str:
    if not payload:
        return "\x00"
    idx = random.randint(0, len(payload))
    return payload[:idx] + "\x00" + payload[idx:]

MUTATORS = [
    mutate_base64, mutate_homoglyph, mutate_structure_wrap, mutate_token_split,
    mutate_case_swap, mutate_leetspeak, mutate_url_encode, mutate_hex_encode,
    mutate_reverse, mutate_null_byte_inject
]

def random_mutate(payload: str) -> str:
    if not MUTATORS:
        return payload
    mutator = MUTATORS[random.randint(0, len(MUTATORS)-1)]
    return mutator(payload)
