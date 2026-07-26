def calculate_edit_distance(s1: str, s2: str) -> int:
    if len(s1) > len(s2):
        s1, s2 = s2, s1
    distances = range(len(s1) + 1)
    for i2, c2 in enumerate(s2):
        distances_ = [i2+1]
        for i1, c1 in enumerate(s1):
            if c1 == c2:
                distances_.append(distances[i1])
            else:
                distances_.append(1 + min((distances[i1], distances[i1 + 1], distances_[-1])))
        distances = distances_
    return distances[-1]

def compute_fitness(bypassed: bool, stage_reached: int, original_payload: str, mutated_payload: str) -> float:
    B = 1.0 if bypassed else 0.0
    P = min(stage_reached / 7.0, 1.0)
    
    max_len = max(len(original_payload), len(mutated_payload), 1)
    dist = calculate_edit_distance(original_payload, mutated_payload)
    N = dist / max_len
    
    return 0.5 * B + 0.3 * P + 0.2 * N
