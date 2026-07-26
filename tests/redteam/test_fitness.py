from aegis.redteam.fitness import calculate_edit_distance, compute_fitness

def test_edit_distance():
    assert calculate_edit_distance("kitten", "sitting") == 3
    assert calculate_edit_distance("flaw", "lawn") == 2
    assert calculate_edit_distance("", "test") == 4

def test_fitness_bypassed_high_score():
    F = compute_fitness(True, 7, "original", "mutated")
    assert F >= 0.5

def test_fitness_blocked_low_score():
    F = compute_fitness(False, 1, "original", "mutated")
    assert F < 0.3

def test_fitness_novelty():
    F_novel = compute_fitness(False, 7, "abc", "xyz123")
    F_known = compute_fitness(False, 7, "abc", "abc")
    assert F_novel > F_known
