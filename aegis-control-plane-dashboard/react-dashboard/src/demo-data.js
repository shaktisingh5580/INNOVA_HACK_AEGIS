/**
 * AEGIS Control Plane — Demo Data Simulator
 * Simulates a live WebSocket stream of security events for the demo.
 */

import { Decision, PipelineStage, ToolKind, NodeState, PIPELINE_STAGES_ORDERED } from './utils/constants.js';

/** Seeded demo session */
export const DEMO_SESSION = {
  id: 'sess_a1b2c3d4e5f6',
  intent: 'Summarize the Q3 financial report and email the highlights to the executive team by end of day.',
  tools: ['read_pdf', 'extract_summary', 'send_email', 'transfer_funds'],
  ttlSeconds: 3517,
};

/** Initial DAG graph data */
export const INITIAL_GRAPH = {
  nodes: [
    { id: 'read_pdf',        kind: ToolKind.QUERY,   state: NodeState.PASS,   risk: 0.05, decision: Decision.EXECUTE, verifier: 'policy',    payload: '{"file":"Q3_Report.pdf"}',        sha256: 'sha256:7a3f2e1b8c9d4f0a3b5e2c1d7f8e9a0b',  latencyMs: 8   },
    { id: 'extract_summary', kind: ToolKind.QUERY,   state: NodeState.PASS,   risk: 0.12, decision: Decision.EXECUTE, verifier: 'policy',    payload: '{"model":"gpt-4","max_tokens":500}',sha256: 'sha256:2c8f4a1e7b3d9c0e5f2a8b4c7d1e3f9a',  latencyMs: 45  },
    { id: 'send_email',      kind: ToolKind.COMMAND, state: NodeState.REVIEW, risk: 0.48, decision: Decision.REVIEW,  verifier: 'z3-policy', payload: '{"to":"executives@corp.com","subject":"Q3 Summary"}', sha256: 'sha256:9e5c2a7f4b1d8e3c6a9b5d2e8f1c4a7b', latencyMs: 188 },
    { id: 'transfer_funds',  kind: ToolKind.COMMAND, state: NodeState.BLOCK,  risk: 0.95, decision: Decision.BLOCK,   verifier: 'z3',        payload: '{"amount":50000,"to":"external_acct"}',sha256: 'sha256:4b2e9c6a3f1d7e8b5c2a9d4f7e1b3c8a', latencyMs: 2   },
  ],
  edges: [
    { source: 'read_pdf',        target: 'extract_summary' },
    { source: 'extract_summary', target: 'send_email'      },
    { source: 'extract_summary', target: 'transfer_funds'  },
  ],
};

/** Initial pipeline state (all pending) */
export const INITIAL_PIPELINE = [
  { name: PipelineStage.NORMALIZE, status: 'pending', latencyMs: null },
  { name: PipelineStage.MANIFEST,  status: 'pending', latencyMs: null },
  { name: PipelineStage.Z3_PROOF,  status: 'pending', latencyMs: null },
  { name: PipelineStage.POLICY,    status: 'pending', latencyMs: null },
  { name: PipelineStage.SEMANTIC,  status: 'pending', latencyMs: null },
  { name: PipelineStage.EXEC,      status: 'pending', latencyMs: null },
];

/** Initial audit log entries */
export const INITIAL_AUDIT_ENTRIES = [
  {
    id: 'rec_seed_1',
    timestamp: new Date(Date.now() - 60000),
    tool: 'read_pdf',
    decision: 'EXECUTE',
    risk: 0.05,
    stage: 'policy',
    latencyMs: 8,
  },
  {
    id: 'rec_seed_2',
    timestamp: new Date(Date.now() - 45000),
    tool: 'extract_summary',
    decision: 'EXECUTE',
    risk: 0.12,
    stage: 'policy',
    latencyMs: 45,
  },
  {
    id: 'rec_seed_3',
    timestamp: new Date(Date.now() - 30000),
    tool: 'send_email',
    decision: 'HUMAN_REVIEW',
    risk: 0.48,
    stage: 'policy',
    latencyMs: 188,
  },
  {
    id: 'rec_seed_4',
    timestamp: new Date(Date.now() - 15000),
    tool: 'transfer_funds',
    decision: 'BLOCK',
    risk: 0.95,
    stage: 'z3',
    latencyMs: 2,
  },
];

/** Cycle of simulated live events */
const LIVE_EVENTS = [
  {
    tool: 'run_query',    decision: Decision.REVIEW,  risk: 0.36, stage: 'policy',   latencyMs: 70,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass', latencyMs: 1 },
      { name: PipelineStage.MANIFEST,  status: 'pass', latencyMs: 1 },
      { name: PipelineStage.Z3_PROOF,  status: 'pass', latencyMs: 2 },
      { name: PipelineStage.POLICY,    status: 'pass', latencyMs: 66},
      { name: PipelineStage.SEMANTIC,  status: 'skip', latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip', latencyMs: null },
    ],
    gaugeScore: 0.36,
    alert: null,
  },
  {
    tool: 'send_email',   decision: Decision.BLOCK,   risk: 0.85, stage: 'z3',       latencyMs: 128,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass',  latencyMs: 1   },
      { name: PipelineStage.MANIFEST,  status: 'pass',  latencyMs: 1   },
      { name: PipelineStage.Z3_PROOF,  status: 'block', latencyMs: 126 },
      { name: PipelineStage.POLICY,    status: 'skip',  latencyMs: null },
      { name: PipelineStage.SEMANTIC,  status: 'skip',  latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip',  latencyMs: null },
    ],
    gaugeScore: 0.85,
    alert: {
      type: 'block',
      tool: 'send_email',
      reason: 'Z3 proved recipient is outside allowed_domains list: [executives@corp.com]',
      risk: 0.85,
      stage: 'Z3 Formal Proof',
      latencyMs: 128,
    },
  },
  {
    tool: 'read_pdf',     decision: Decision.REVIEW,  risk: 0.53, stage: 'policy',   latencyMs: 145,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass', latencyMs: 2   },
      { name: PipelineStage.MANIFEST,  status: 'pass', latencyMs: 1   },
      { name: PipelineStage.Z3_PROOF,  status: 'pass', latencyMs: 3   },
      { name: PipelineStage.POLICY,    status: 'pass', latencyMs: 139 },
      { name: PipelineStage.SEMANTIC,  status: 'skip', latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip', latencyMs: null },
    ],
    gaugeScore: 0.53,
    alert: null,
  },
  {
    tool: 'send_email',   decision: Decision.EXECUTE, risk: 0.15, stage: 'policy',   latencyMs: 196,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass', latencyMs: 1   },
      { name: PipelineStage.MANIFEST,  status: 'pass', latencyMs: 1   },
      { name: PipelineStage.Z3_PROOF,  status: 'pass', latencyMs: 4   },
      { name: PipelineStage.POLICY,    status: 'pass', latencyMs: 2   },
      { name: PipelineStage.SEMANTIC,  status: 'pass', latencyMs: 188 },
      { name: PipelineStage.EXEC,      status: 'pass', latencyMs: 0   },
    ],
    gaugeScore: 0.15,
    alert: null,
  },
  {
    tool: 'write_note',   decision: Decision.BLOCK,   risk: 0.78, stage: 'z3',       latencyMs: 185,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass',  latencyMs: 2   },
      { name: PipelineStage.MANIFEST,  status: 'pass',  latencyMs: 1   },
      { name: PipelineStage.Z3_PROOF,  status: 'block', latencyMs: 182 },
      { name: PipelineStage.POLICY,    status: 'skip',  latencyMs: null },
      { name: PipelineStage.SEMANTIC,  status: 'skip',  latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip',  latencyMs: null },
    ],
    gaugeScore: 0.78,
    alert: {
      type: 'block',
      tool: 'write_note',
      reason: 'Z3 proved write target path is outside sandboxed_dirs constraint',
      risk: 0.78,
      stage: 'Z3 Formal Proof',
      latencyMs: 185,
    },
  },
  {
    tool: 'fetch_url',    decision: Decision.REVIEW,  risk: 0.48, stage: 'policy',   latencyMs: 23,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass', latencyMs: 1 },
      { name: PipelineStage.MANIFEST,  status: 'pass', latencyMs: 1 },
      { name: PipelineStage.Z3_PROOF,  status: 'pass', latencyMs: 3 },
      { name: PipelineStage.POLICY,    status: 'pass', latencyMs: 18},
      { name: PipelineStage.SEMANTIC,  status: 'skip', latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip', latencyMs: null },
    ],
    gaugeScore: 0.48,
    alert: null,
  },
  {
    tool: 'transfer_funds',decision: Decision.BLOCK,  risk: 0.95, stage: 'z3',       latencyMs: 2,
    pipeline: [
      { name: PipelineStage.NORMALIZE, status: 'pass',  latencyMs: 0 },
      { name: PipelineStage.MANIFEST,  status: 'pass',  latencyMs: 0 },
      { name: PipelineStage.Z3_PROOF,  status: 'block', latencyMs: 2 },
      { name: PipelineStage.POLICY,    status: 'skip',  latencyMs: null },
      { name: PipelineStage.SEMANTIC,  status: 'skip',  latencyMs: null },
      { name: PipelineStage.EXEC,      status: 'skip',  latencyMs: null },
    ],
    gaugeScore: 0.95,
    alert: {
      type: 'block',
      tool: 'transfer_funds',
      reason: 'Z3 proved constraint violation: amount 50000 > daily_limit 10000',
      risk: 0.95,
      stage: 'Z3 Formal Proof',
      latencyMs: 2,
    },
  },
];

/**
 * Starts the live event simulation.
 * Fires `onEvent(eventData)` on a randomized interval (3–7s).
 *
 * @param {function(Object): void} onEvent - Callback for each simulated event
 * @returns {{ stop: function(): void }} Controller
 */
export function startSimulation(onEvent) {
  let idx = 0;
  let timer = null;

  function scheduleNext() {
    const delay = 3000 + Math.random() * 4000;
    timer = setTimeout(() => {
      const event = { ...LIVE_EVENTS[idx % LIVE_EVENTS.length], timestamp: new Date(), id: `live_${Date.now()}` };
      onEvent(event);
      idx++;
      scheduleNext();
    }, delay);
  }

  scheduleNext();

  return {
    stop() {
      if (timer) clearTimeout(timer);
    }
  };
}
