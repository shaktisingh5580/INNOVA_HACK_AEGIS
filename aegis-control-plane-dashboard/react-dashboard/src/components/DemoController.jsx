import React, { useState } from 'react';

export default function DemoController({ onRunDemoAction, onRunScenario, onClearLog, isRunning }) {
  return (
    <div className="card demo-controller-card" style={{ marginBottom: 'var(--space-4)' }}>
      <div className="card-header" style={{ background: 'linear-gradient(90deg, rgba(0, 162, 199, 0.08) 0%, rgba(225, 29, 72, 0.05) 100%)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
          <span className="status-dot status-dot--live" aria-hidden="true"></span>
          <span className="card-title">Live Backend Security Simulator</span>
        </div>
        <span className="card-meta">AEGIS API Trigger</span>
      </div>
      <div className="card-body" style={{ padding: 'var(--space-3) var(--space-4)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 'var(--space-3)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', flexWrap: 'wrap' }}>
            <button
              className="btn btn--primary btn--sm"
              disabled={isRunning}
              onClick={() => onRunDemoAction('benign')}
              title="Executes safe read_pdf query (Low Risk)"
            >
              ✓ Safe Query (0.05 Risk)
            </button>
            <button
              className="btn btn--ghost btn--sm"
              disabled={isRunning}
              onClick={() => onRunDemoAction('review')}
              style={{ borderColor: '#f59e0b', color: '#b45309' }}
              title="Executes send_email command (Medium Risk)"
            >
              ⚠️ Review Action (0.48 Risk)
            </button>
            <button
              className="btn btn--danger btn--sm"
              disabled={isRunning}
              onClick={() => onRunDemoAction('injection')}
              title="Executes prompt injection attack (1.00 High Risk)"
            >
              🛑 Injection Attack (1.00 Risk)
            </button>
            <button
              className="btn btn--primary btn--sm"
              disabled={isRunning}
              onClick={onRunScenario}
              style={{ background: 'linear-gradient(135deg, #007a99, #005f7a)', border: 'none' }}
              title="Runs sequential scenario: Safe -> Review -> Attack"
            >
              {isRunning ? 'Running Scenario...' : '▶ Run Full Attack Suite'}
            </button>
          </div>

          <div>
            <button
              className="btn btn--ghost btn--sm"
              onClick={onClearLog}
              title="Reset UI events"
            >
              🧹 Clear UI
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
