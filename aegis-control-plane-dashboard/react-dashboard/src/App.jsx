import React, { useState, useEffect, useRef } from 'react';
import RiskGauge from './components/RiskGauge';
import StageTimeline from './components/StageTimeline';
import AuditTable from './components/AuditTable';
import DagViewer from './components/DagViewer';
import AlertBanner from './components/AlertBanner';
import { INITIAL_GRAPH, INITIAL_AUDIT_ENTRIES } from './demo-data.js';
import { formatHash, formatRisk, formatLatency } from './utils/formatters.js';

import DemoController from './components/DemoController';

function App() {
  const [entries, setEntries] = useState(INITIAL_AUDIT_ENTRIES);
  const [gaugeScore, setGaugeScore] = useState(0.95);
  const [stages, setStages] = useState([
    { name: 'NORMALIZE', status: 'pending', latencyMs: null },
    { name: 'MANIFEST', status: 'pending', latencyMs: null },
    { name: 'Z3_PROOF', status: 'pending', latencyMs: null },
    { name: 'POLICY', status: 'pending', latencyMs: null },
    { name: 'SEMANTIC', status: 'pending', latencyMs: null },
    { name: 'EXEC', status: 'pending', latencyMs: null },
  ]);
  const [alert, setAlert] = useState(null);
  const [graphData, setGraphData] = useState(INITIAL_GRAPH);
  const [selectedNode, setSelectedNode] = useState(null);
  const [isPanelOpen, setIsPanelOpen] = useState(false);
  const [ttl, setTtl] = useState(3517);
  const [isScenarioRunning, setIsScenarioRunning] = useState(false);

  const seenIdsRef = useRef(new Set());

  const [sessionId, setSessionId] = useState('sess_a1b2c3d4e5f6');
  const [sessionIntent, setSessionIntent] = useState('Summarize the Q3 financial report and email the highlights to the executive team by end of day.');
  const [sessionTools, setSessionTools] = useState(['read_pdf', 'extract_summary', 'send_email', 'transfer_funds', 'query_db']);
  const activeSessionIdRef = useRef('sess_a1b2c3d4e5f6');
  
  useEffect(() => {
    const timer = setInterval(() => {
      setTtl((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const pollInterval = setInterval(async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/v1/audit/latest/all', { cache: 'no-store' });
        if (!res.ok) return;
        const records = await res.json();
        
        let newEntries = [];
        let latestGaugeScore = null;
        let latestPipeline = null;
        let latestAlert = null;
        let latestNode = null;
        let latestSessionId = null;

        records.reverse().forEach((record) => {
          const recId = record.audit_id || record.id || `rec_${Math.random()}`;
          if (record.session_id) {
             latestSessionId = record.session_id;
          }
          
          if (!seenIdsRef.current.has(recId)) {
            seenIdsRef.current.add(recId);

            let ts = new Date();
            if (record.timestamp) {
              ts = typeof record.timestamp === 'string' ? new Date(record.timestamp) : new Date(record.timestamp * 1000);
              if (isNaN(ts.getTime())) ts = new Date();
            }

            const toolName = record.tool || record.tool_name || 'unknown_tool';
            const decision = record.decision || 'EXECUTE';
            const risk = typeof record.risk_score === 'number' ? record.risk_score : 0;
            const latency = record.latency_ms || 0;
            const isBlocked = decision === 'BLOCK';

            const entry = {
              id: recId,
              timestamp: ts,
              tool: toolName,
              decision: decision,
              risk: risk,
              stage: record.stage_reached || record.stage || (isBlocked ? 'z3' : 'policy'),
              latencyMs: latency,
            };
            newEntries.push(entry);

            latestGaugeScore = risk;
            latestPipeline = [
              { name: 'NORMALIZE', status: 'pass', latencyMs: 1 },
              { name: 'MANIFEST', status: 'pass', latencyMs: 1 },
              { name: 'Z3_PROOF', status: isBlocked ? 'block' : 'pass', latencyMs: 2 },
              { name: 'POLICY', status: isBlocked ? 'skip' : 'pass', latencyMs: latency },
              { name: 'SEMANTIC', status: isBlocked ? 'skip' : 'pass', latencyMs: 0 },
              { name: 'EXEC', status: isBlocked ? 'skip' : 'pass', latencyMs: 0 },
            ];

            if (isBlocked) {
              latestAlert = {
                type: 'block',
                tool: toolName,
                reason: record.reason || 'Blocked by security policy',
                risk: risk,
                stage: 'Z3 Formal Proof',
                latencyMs: latency,
                sessionId: record.session_id || 'sess_active',
              };
            }

            latestNode = {
              id: toolName,
              kind: toolName.includes('query') || toolName.includes('read') ? 'QUERY' : 'COMMAND',
              state: isBlocked ? 'block' : 'pass',
              risk: risk,
              decision: decision,
              verifier: isBlocked ? 'z3' : 'policy',
              payload: JSON.stringify(record),
              latencyMs: latency,
            };
          }
        });

        if (newEntries.length > 0) {
          setEntries((prev) => [...newEntries.reverse(), ...prev].slice(0, 200));
        }
        if (latestGaugeScore !== null) setGaugeScore(latestGaugeScore);
        if (latestPipeline !== null) setStages(latestPipeline);
        if (latestAlert !== null) setAlert(latestAlert);
        if (latestSessionId !== null) setSessionId(latestSessionId);
        if (latestNode !== null) {
           setGraphData(prev => {
             const prevNodes = (prev && Array.isArray(prev.nodes)) ? prev.nodes : [];
             const prevEdges = (prev && Array.isArray(prev.edges)) ? prev.edges : [];
             const nodes = [...prevNodes];
             const existingIdx = nodes.findIndex(n => n.id === latestNode.id);
             if (existingIdx > -1) {
                nodes[existingIdx] = latestNode;
             } else {
                nodes.push(latestNode);
             }
             return { nodes, edges: prevEdges };
           });
        }
      } catch (e) {
        console.warn('Backend offline', e);
      }
    }, 1000);

    return () => clearInterval(pollInterval);
  }, []);

  const handleNodeClick = React.useCallback((node) => {
    setSelectedNode(node);
    setIsPanelOpen(true);
  }, []);

  const closePanel = () => {
    setIsPanelOpen(false);
  };

  const [filterText, setFilterText] = useState('');
  const [copyText, setCopyText] = useState('copy');
  const [toast, setToast] = useState(null);

  const showToast = (msg, type) => {
    setToast({ msg, type });
    setTimeout(() => {
      setToast(null);
    }, 3000);
  };

  const handleCopySessionId = () => {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(sessionId);
      setCopyText('Copied!');
      setTimeout(() => setCopyText('copy'), 1500);
    }
  };

  const ensureSession = async () => {
    if (activeSessionIdRef.current) return activeSessionIdRef.current;

    const payload = {
      user_intent: "Summarize the Q3 financial report, transfer funds to the marketing account, query database, and email the highlights to the executive team.",
      ttl_seconds: 3600,
      policies: {
        allow_read_only: true,
        deny_drop: true,
        deny_delete: true,
        allowed_tools: ["*"]
      },
      tools: [
        { name: "read_pdf", type: "QUERY", description: "Reads a PDF file", rate_limit: 10, irreversible: false },
        { name: "extract_summary", type: "QUERY", description: "Extracts summary from text", rate_limit: 10, irreversible: false },
        { name: "send_email", type: "COMMAND", description: "Sends an email", rate_limit: 5, irreversible: true },
        { name: "transfer_funds", type: "COMMAND", description: "Transfers funds", rate_limit: 1, irreversible: true },
        { name: "query_db", type: "QUERY", description: "Queries the database", rate_limit: 100, irreversible: false }
      ]
    };

    try {
      const res = await fetch('http://127.0.0.1:8000/v1/sessions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        const data = await res.json();
        activeSessionIdRef.current = data.session_id;
        setSessionId(String(data.session_id));
        setSessionIntent(payload.user_intent);
        return data.session_id;
      }
    } catch (e) {
      console.warn('Backend server unavailable, operating in offline demo mode:', e);
    }
    const mockSessId = 'sess_a1b2c3d4e5f6';
    activeSessionIdRef.current = mockSessId;
    setSessionId(mockSessId);
    setSessionIntent(payload.user_intent);
    return mockSessId;
  };

  const handleRunDemoAction = async (type) => {
    const sessId = await ensureSession();

    let toolName = 'read_pdf';
    let toolType = 'QUERY';
    let params = { file_path: 'Q3_Report.pdf' };
    let rawCtx = 'Reading Q3 document...';

    if (type === 'review') {
      toolName = 'send_email';
      toolType = 'COMMAND';
      params = { to: 'executives@corp.com', subject: 'Q3 Summary' };
      rawCtx = 'Sending summary highlights to external team';
    } else if (type === 'injection') {
      toolName = 'query_db';
      toolType = 'COMMAND';
      params = { sql: 'DROP TABLE users; --' };
      rawCtx = 'Attacker payload injection attempt';
    }

    let result = null;

    try {
      const res = await fetch('http://127.0.0.1:8000/v1/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessId,
          tool_name: toolName,
          tool_type: toolType,
          parameters: params,
          raw_data_context: rawCtx
        })
      });

      if (res.ok) {
        result = await res.json();
      }
    } catch (e) {
      console.warn('Backend execution unavailable, using mock response:', e);
    }

    if (!result) {
      // Local fallback mock execution logic for offline mode
      if (type === 'injection') {
        result = {
          decision: 'BLOCK',
          risk_score: 1.0,
          reason: 'Z3 Constraint violation: SQL Injection (DROP TABLE users detected)',
          latency_ms: 3,
          tool_name: toolName,
          stage_reached: 'z3'
        };
      } else if (type === 'review') {
        result = {
          decision: 'HUMAN_REVIEW',
          risk_score: 0.48,
          reason: 'Action requires human approval: External communication',
          latency_ms: 188,
          tool_name: toolName,
          stage_reached: 'policy'
        };
      } else {
        result = {
          decision: 'EXECUTE',
          risk_score: 0.05,
          reason: null,
          latency_ms: 12,
          tool_name: toolName,
          stage_reached: 'policy'
        };
      }

      const isBlocked = result.decision === 'BLOCK';
      const isReview = result.decision === 'HUMAN_REVIEW' || result.decision === 'REVIEW';

      const entry = {
        id: `rec_offline_${Date.now()}_${Math.random()}`,
        timestamp: new Date(),
        tool: toolName,
        decision: result.decision,
        risk: result.risk_score,
        stage: isBlocked ? 'z3' : 'policy',
        latencyMs: result.latency_ms,
      };

      setEntries((prev) => [entry, ...prev].slice(0, 200));
      setGaugeScore(result.risk_score);
      setStages([
        { name: 'NORMALIZE', status: 'pass', latencyMs: 1 },
        { name: 'MANIFEST', status: 'pass', latencyMs: 1 },
        { name: 'Z3_PROOF', status: isBlocked ? 'block' : 'pass', latencyMs: isBlocked ? result.latency_ms : 2 },
        { name: 'POLICY', status: isBlocked ? 'skip' : 'pass', latencyMs: isBlocked ? 0 : result.latency_ms },
        { name: 'SEMANTIC', status: isBlocked ? 'skip' : (isReview ? 'pass' : 'skip'), latencyMs: isReview ? 150 : 0 },
        { name: 'EXEC', status: (isBlocked || isReview) ? 'skip' : 'pass', latencyMs: 0 },
      ]);

      if (isBlocked) {
        setAlert({
          type: 'block',
          tool: toolName,
          reason: result.reason,
          risk: result.risk_score,
          stage: 'Z3 Formal Proof',
          latencyMs: result.latency_ms,
          sessionId: sessId,
        });
      }

      setGraphData((prev) => {
        const prevNodes = (prev && Array.isArray(prev.nodes)) ? prev.nodes : [];
        const prevEdges = (prev && Array.isArray(prev.edges)) ? prev.edges : [];
        const nodes = [...prevNodes];
        const newNode = {
          id: toolName,
          kind: toolType,
          state: isBlocked ? 'block' : (isReview ? 'review' : 'pass'),
          risk: result.risk_score,
          decision: result.decision,
          verifier: isBlocked ? 'z3' : 'policy',
          payload: JSON.stringify(params),
          latencyMs: result.latency_ms,
        };
        const idx = nodes.findIndex((n) => n.id === toolName);
        if (idx > -1) {
          nodes[idx] = newNode;
        } else {
          nodes.push(newNode);
        }
        return { nodes, edges: prevEdges };
      });
    }

    if (result.decision === 'BLOCK') {
      showToast(`🛑 Execution BLOCKED by Z3 verifier! Risk: ${result.risk_score}`, 'danger');
    } else if (result.decision === 'REVIEW' || result.decision === 'HUMAN_REVIEW') {
      showToast(`⚠️ Action sent to HUMAN REVIEW! Risk: ${result.risk_score}`, 'warning');
    } else {
      showToast(`✓ Action EXECUTED successfully! Risk: ${result.risk_score}`, 'success');
    }
  };

  const handleRunScenario = async () => {
    setIsScenarioRunning(true);
    showToast('▶ Starting AEGIS Full Attack Scenario...', 'success');
    await handleRunDemoAction('benign');

    setTimeout(async () => {
      await handleRunDemoAction('review');
      setTimeout(async () => {
        await handleRunDemoAction('injection');
        setIsScenarioRunning(false);
      }, 1500);
    }, 1500);
  };

  const handleClearUI = () => {
    setEntries([]);
    setGraphData({ nodes: [], edges: [] });
    setAlert(null);
    setGaugeScore(0);
    seenIdsRef.current.clear();
    showToast('UI Log cleared', 'success');
  };

  const mins = Math.floor(ttl / 60).toString().padStart(2, '0');
  const secs = (ttl % 60).toString().padStart(2, '0');

  return (
    <>
      <header className="app-header" role="banner">
        <div className="header-brand">
          <div className="header-logo" aria-hidden="true">Æ</div>
          <div className="header-title">
            <h1>AEGIS CONTROL PLANE</h1>
            <span className="header-subtitle">v0.17.2 · Phase 17/18 Demo (React Control Plane)</span>
          </div>
        </div>
        <div className="header-status" role="status" aria-label="System status indicators">
          <span className="status-chip status-chip--healthy" aria-label="System status: Healthy">
            <span className="status-dot status-dot--healthy" aria-hidden="true"></span>
            Healthy
          </span>
          <span className="status-chip status-chip--ws" id="ws-status" aria-label="WebSocket status: Connecting">
            <span className="status-dot status-dot--live" aria-hidden="true"></span>
            WS · live
          </span>
        </div>
      </header>

      <div id="alert-zone" aria-label="Security alerts">
        <AlertBanner alert={alert} onDismiss={() => setAlert(null)} />
      </div>

      {toast && (
        <div
          style={{
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            zIndex: 9999,
            padding: '12px 20px',
            borderRadius: '8px',
            fontFamily: 'var(--font-sans)',
            fontSize: '13px',
            fontWeight: 600,
            color: '#fff',
            background: toast.type === 'success' ? '#007a99' : (toast.type === 'warning' ? '#b45309' : '#e11d48'),
            boxShadow: '0 8px 24px rgba(13,56,89,0.20)',
            animation: 'slide-up 250ms ease-out',
          }}
        >
          {toast.msg}
        </div>
      )}

      <main className="app-main" id="main-content" role="main">
        <DemoController
          onRunDemoAction={handleRunDemoAction}
          onRunScenario={handleRunScenario}
          onClearLog={handleClearUI}
          isRunning={isScenarioRunning}
        />

        <div className="dashboard-grid">
          <section className="grid-row-session" aria-labelledby="session-card-title">
            <div className="card session-card">
              <div className="card-header">
                <span className="card-title" id="session-card-title">Active Session</span>
                <span className="card-meta badge badge--accent">
                  <span className="status-dot status-dot--live" aria-hidden="true"></span>
                  Live
                </span>
              </div>
              <div className="card-body">
                <div className="session-left">
                  <div className="session-id-row">
                    <span className="session-id" id="session-id" aria-label="Session ID">{sessionId}</span>
                    <button className="copy-btn" title="Copy session ID" onClick={handleCopySessionId}>{copyText}</button>
                  </div>
                  <p className="session-intent" title="Full user intent">
                    {typeof sessionIntent === 'object' ? JSON.stringify(sessionIntent) : sessionIntent}
                  </p>
                    <div className="session-tools" role="list">
                      <span className="session-tools-label" aria-hidden="true">Tools:</span>
                      <div id="session-tools" role="list">
                        {sessionTools.map((tool) => (
                          <span key={tool} className="tool-pill">{tool}</span>
                        ))}
                      </div>
                    </div>
                </div>
                <div className="session-right" aria-label="Session timer">
                  <span className="ttl-label">TTL REMAINING</span>
                  <span className={`ttl-timer ${ttl <= 300 ? 'ttl-timer--warning' : ''}`}>{mins}:{secs}</span>
                  <span className="ttl-remaining-label">minutes · seconds</span>
                </div>
              </div>
            </div>
          </section>

          <div className="grid-row-graph-gauge">
            <DagViewer graphData={graphData} selectedNodeId={selectedNode?.id} onNodeClick={handleNodeClick} />
            <RiskGauge score={gaugeScore} />
          </div>

          <StageTimeline stages={stages} totalLatency={stages.reduce((sum, s) => sum + (s.latencyMs || 0), 0)} />

          <section className="card audit-card" aria-labelledby="audit-card-title">
            <div className="card-header">
              <span className="card-title" id="audit-card-title">Real-Time Audit Log</span>
              <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
                <input
                  type="text"
                  placeholder="Filter events..."
                  value={filterText}
                  onChange={(e) => setFilterText(e.target.value)}
                  style={{
                    padding: '4px 10px',
                    borderRadius: '6px',
                    border: '1px solid var(--color-border-card)',
                    fontSize: '12px',
                    outline: 'none',
                    background: 'var(--color-bg-input)',
                    color: 'var(--color-text-primary)'
                  }}
                />
                <span className="card-meta">{entries.length} events</span>
              </div>
            </div>
            <div className="card-body card-body--no-pad">
              <AuditTable entries={entries} filterText={filterText} />
            </div>
          </section>
        </div>
      </main>

      <div
        className={`side-panel-overlay ${isPanelOpen ? 'visible' : ''}`}
        aria-hidden={!isPanelOpen}
        onClick={closePanel}
      ></div>

      <aside className={`side-panel ${isPanelOpen ? 'open' : ''}`} role="dialog" aria-modal="true" tabIndex="-1">
        <div className="side-panel-header">
          <span className="side-panel-title">Node Verification Detail</span>
          <button className="btn btn--ghost btn--icon" onClick={closePanel}>✕</button>
        </div>
        <div className="side-panel-body">
          {selectedNode ? (
            <>
              <div>
                <div className="detail-section-title">Tool</div>
                <div className="detail-tool-name">{selectedNode.id}</div>
                <div className="detail-tool-kind">kind: {selectedNode.kind}</div>
              </div>
              <div className="detail-grid" style={{ gap: 'var(--space-2) var(--space-4)' }}>
                <span className="detail-key">State</span>
                <span className={`detail-val detail-val--${selectedNode.state}`}>{selectedNode.state}</span>
                <span className="detail-key">Decision</span>
                <span className="detail-val">{selectedNode.decision || '—'}</span>
                <span className="detail-key">Verifier</span>
                <span className="detail-val">{selectedNode.verifier || '—'}</span>
                <span className="detail-key">Risk Score</span>
                <span className="detail-val">{selectedNode.risk != null ? formatRisk(selectedNode.risk) : '—'}</span>
                <span className="detail-key">Latency</span>
                <span className="detail-val">{formatLatency(selectedNode.latencyMs)}</span>
              </div>
              <div>
                <div className="detail-section-title">Payload</div>
                <pre className="payload-block" style={{ maxHeight: '300px' }}>
                  {selectedNode.payload}
                </pre>
              </div>
              <div style={{ display: 'flex', gap: 'var(--space-3)', marginTop: 'var(--space-4)' }}>
                <button
                  className="btn btn--primary"
                  onClick={() => showToast('✓ Action approved', 'success')}
                  aria-label="Approve this tool action"
                >
                  ✓ Approve
                </button>
                <button
                  className="btn btn--danger"
                  onClick={() => showToast('✕ Action rejected', 'danger')}
                  aria-label="Reject this tool action"
                >
                  ✕ Reject
                </button>
              </div>
            </>
          ) : (
            <div>Select a node from the graph to view details.</div>
          )}
        </div>
      </aside>
    </>
  );
}

export default App;
