"""Drift Detector module. Uses embeddings to calculate intent drift."""
from typing import Optional, Tuple
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Computes cosine similarity between two 1D vectors."""
    dot_prod = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot_prod / (norm_a * norm_b))

class DriftDetector:
    def __init__(self, threshold: float = 0.85, reinject_every_n_steps: int = 5, use_mock: bool = False):
        self.threshold = threshold
        self.reinject_every_n_steps = reinject_every_n_steps
        self.use_mock = use_mock
        self.model = None
        
        if not self.use_mock:
            if SentenceTransformer is None:
                raise ImportError("sentence-transformers is not installed.")
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            
        self.baseline_intent: Optional[str] = None
        self.baseline_embedding: Optional[np.ndarray] = None
        self.step_count = 0
        
    def _get_embedding(self, text: str) -> np.ndarray:
        if self.use_mock:
            return np.ones(384)
        return self.model.encode(text)
        
    def set_baseline(self, intent_text: str):
        """Sets the original human intent baseline."""
        self.baseline_intent = intent_text
        self.baseline_embedding = self._get_embedding(intent_text)
        self.step_count = 0
        
    def check_drift(self, current_action_context: str) -> Tuple[bool, float, bool]:
        """
        Checks if the current action has drifted from the baseline intent.
        Returns (is_drifted, similarity_score, needs_reinjection).
        """
        if self.baseline_embedding is None:
            raise ValueError("Baseline intent not set.")
            
        self.step_count += 1
        
        current_embedding = self._get_embedding(current_action_context)
        similarity = cosine_similarity(self.baseline_embedding, current_embedding)
        
        is_drifted = similarity < self.threshold
        needs_reinjection = (self.step_count % self.reinject_every_n_steps == 0)
        
        return is_drifted, similarity, needs_reinjection
