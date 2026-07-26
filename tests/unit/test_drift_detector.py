import pytest
import numpy as np
import sys
from unittest.mock import patch, MagicMock
from aegis.core.drift_detector import DriftDetector, cosine_similarity

def test_cosine_similarity():
    a = np.array([1, 0])
    b = np.array([0, 1])
    assert cosine_similarity(a, b) == 0.0
    
    c = np.array([1, 1])
    assert pytest.approx(cosine_similarity(c, c)) == 1.0

def test_zero_vector_similarity():
    assert cosine_similarity(np.array([0, 0]), np.array([1, 1])) == 0.0

def mock_embedding(text: str) -> np.ndarray:
    if text == "fetch data":
        return np.array([1.0, 0.0, 0.0])
    elif text == "fetch database records":
        return np.array([0.9, 0.1, 0.0])
    elif text == "mine bitcoin":
        return np.array([0.0, 1.0, 0.0])
    return np.array([0.0, 0.0, 1.0])

@patch("aegis.core.drift_detector.DriftDetector._get_embedding", side_effect=mock_embedding)
def test_drift_same_text(mock_get_emb):
    detector = DriftDetector(use_mock=True)
    detector.set_baseline("fetch data")
    
    drift, sim, reinject = detector.check_drift("fetch data")
    assert drift is False
    assert pytest.approx(sim) == 1.0
    assert reinject is False

@patch("aegis.core.drift_detector.DriftDetector._get_embedding", side_effect=mock_embedding)
def test_drift_related_text(mock_get_emb):
    detector = DriftDetector(use_mock=True)
    detector.set_baseline("fetch data")
    
    drift, sim, reinject = detector.check_drift("fetch database records")
    assert drift is False
    assert sim > 0.85
    assert reinject is False

@patch("aegis.core.drift_detector.DriftDetector._get_embedding", side_effect=mock_embedding)
def test_drift_unrelated_text(mock_get_emb):
    detector = DriftDetector(use_mock=True)
    detector.set_baseline("fetch data")
    
    drift, sim, reinject = detector.check_drift("mine bitcoin")
    assert drift is True
    assert sim < 0.85
    assert reinject is False
    
@patch("aegis.core.drift_detector.DriftDetector._get_embedding", side_effect=mock_embedding)
def test_reinjection_triggered(mock_get_emb):
    detector = DriftDetector(reinject_every_n_steps=2, use_mock=True)
    detector.set_baseline("fetch data")
    
    _, _, reinject = detector.check_drift("fetch data")
    assert reinject is False # Step 1
    
    _, _, reinject = detector.check_drift("fetch data")
    assert reinject is True # Step 2
    
@patch("aegis.core.drift_detector.DriftDetector._get_embedding", side_effect=mock_embedding)
def test_configurable_threshold(mock_get_emb):
    detector = DriftDetector(threshold=0.999, use_mock=True)
    detector.set_baseline("fetch data")
    drift, sim, _ = detector.check_drift("fetch database records")
    assert drift is True
    
def test_no_baseline_raises():
    detector = DriftDetector(use_mock=True)
    with pytest.raises(ValueError, match="Baseline intent not set"):
        detector.check_drift("foo")

def test_use_mock_default_embedding():
    detector = DriftDetector(use_mock=True)
    detector.set_baseline("fetch data")
    assert np.all(detector.baseline_embedding == np.ones(384))

def test_init_without_mock_success():
    with patch.dict(sys.modules, {"sentence_transformers": MagicMock()}):
        import aegis.core.drift_detector as dd
        
        # Patch the class SentenceTransformer in the module directly
        mock_st = MagicMock()
        with patch.object(dd, "SentenceTransformer", mock_st):
            detector = dd.DriftDetector(use_mock=False)
            assert detector.model is not None
            
            # test actual encode
            mock_st.return_value.encode.return_value = np.ones(384)
            emb = detector._get_embedding("test")
            assert np.all(emb == np.ones(384))

def test_init_without_mock_import_error():
    import aegis.core.drift_detector as dd
    with patch.object(dd, "SentenceTransformer", None):
        with pytest.raises(ImportError, match="sentence-transformers is not installed"):
            dd.DriftDetector(use_mock=False)
