# 🛡️ AEGIS: Autonomous Execution Guard & Integrity Shield

> **Enterprise Zero-Trust Control Plane for Autonomous AI Agents**

AEGIS is a Zero-Trust Runtime Control Plane designed to secure autonomous AI agents before high-stakes actions execute. Rather than relying on post-reasoning prompt filters or expensive LLM voting councils, AEGIS decouples agent planning from untrusted data ingestion, freezes state-changing tool topologies, and enforces mathematical boundary constraints using formal verification (Z3 SMT solver).

---

## 🌟 Key Features

* **CQRS IPIGuard Graph Freezing**: Separates side-effect-free tools (`QUERY`) from state-changing tools (`COMMAND`). Cryptographically hashes and freezes the `COMMAND` graph *before* the agent reads untrusted data.
* **Z3 Formal Mathematical Verification**: Evaluates numeric limits, budget bounds, rate limits, and SQL injection policy constraints using C++ native first-order logic solver in **<3ms** with zero LLM token costs.
* **Multimodal Input Normalization**: Strips hidden Unicode control characters, homoglyphs, and recursive encodings (Base64, Hex, URL) to neutralize 80% of encoding-based evasion techniques.
* **Unified Verification Gate & Risk Engine**: Evaluates signed tool manifests, OPA/Rego policies, Z3 math proofs, and streaming Small Language Models (SLMs) to calculate calibrated risk scores.
* **Real-Time Control Plane Dashboard**: High-performance React dashboard featuring D3.js force-directed DAG visualization, real-time risk gauge, pipeline timeline, and interactive audit logging.
* **Runtime Safeguards & Sagas**: Registers compensating transaction rollback stacks and circuit breakers to halt malicious sessions automatically.

---

## 🏗️ Master Architecture Pipeline

```
                                [ USER INTENT ]
                                       │
                                       ▼
                   ┌──────────────────────────────────────┐
                   │ Stage 0: Intent Anchoring (Hash I₀)  │
                   └──────────────────┬───────────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────┐
                   │ Stage 1: CQRS Graph Freeze (IPIGuard)│
                   └──────────────────┬───────────────────┘
                                      │
                             [ UNTRUSTED DATA ]
                                      │
                                      ▼
                   ┌──────────────────────────────────────┐
                   │ Stage 2: Multimodal Normalization    │
                   └──────────────────┬───────────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────┐
                   │ Stage 3: Unified Verification Gate   │
                   │ • HMAC Manifest Verification         │
                   │ • Z3 Formal SMT Proofs               │
                   │ • Rego / OPA Policy Engine           │
                   │ • Irreversibility & BFT SLM Prover   │
                   └──────────────────┬───────────────────┘
                                      │
                        ┌─────────────┼─────────────┐
                        ▼             ▼             ▼
                   [ EXECUTE ]   [  REVIEW  ]   [  BLOCK  ]
                        │             │             │
                        └─────────────┼─────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────┐
                   │ Stage 4: Execution, Sagas & Audit Log│
                   └──────────────────────────────────────┘
```

---

## 📁 Repository Structure

```
INNOVA_HACK_AEGIS/
├── aegis/                         # Core Python Package
│   ├── api/                       # FastAPI Server & Routes
│   ├── core/                      # 8-Stage Pipeline Modules
│   │   ├── verifier_z3.py         # Z3 SMT Formal Solver Integration
│   │   ├── verifier_policy.py     # Policy Engine & Rules
│   │   ├── verifier_gate.py       # Unified Gate Orchestrator
│   │   ├── normalizer_unicode.py  # Unicode & BIDI Sanitizer
│   │   ├── normalizer_encoding.py # Recursive Base64/Hex Unwrapper
│   │   ├── normalizer_homoglyph.py# Homoglyph Confusables Mapper
│   │   └── executor.py            # Tool Registry & Execution Engine
│   └── models/                    # Pydantic Schemas & Verification Models
├── aegis-control-plane-dashboard/
│   └── react-dashboard/           # Production React Control Plane UI
│       ├── src/
│       │   ├── components/        # DagViewer, RiskGauge, StageTimeline, AuditTable
│       │   ├── App.jsx            # State Management & WebSocket/Polling Controller
│       │   └── demo-data.js       # Seed Data & Offline Simulator
│       └── package.json
├── policies/                      # OPA / Rego Enterprise Policies
├── tests/                         # Pytest Comprehensive Unit & Integration Suite
├── pyproject.toml                 # Package Configuration
└── README.md
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
* **Python**: 3.10+
* **Node.js**: 18+

### 2. Backend Setup
```bash
# Clone the repository
git clone https://github.com/shaktisingh5580/INNOVA_HACK_AEGIS.git
cd INNOVA_HACK_AEGIS

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate

# Install dependencies in editable mode
pip install -e .
```

### 3. Run Backend API Server
```bash
# Start the FastAPI server (runs on http://127.0.0.1:8000)
uvicorn aegis.api.server:app --reload
```

### 4. Frontend Setup & Launch
```bash
# Navigate to the React dashboard directory
cd aegis-control-plane-dashboard/react-dashboard

# Install frontend dependencies
npm install

# Start Vite development server (runs on http://localhost:5173)
npm run dev
```

---

## 🧪 Running Automated Tests

```bash
# Run unit and pipeline verification tests
pytest --cov=aegis
```

---

## 🛡️ License

Built for INNOVA Hackathon 2026. Distributed under the MIT License.
