/**
 * AEGIS Control Plane — Constants & Enums
 * Phase 17: Shared constants used across all components.
 */

/** @enum {string} Decision outcomes for tool execution */
export const Decision = Object.freeze({
  EXECUTE: 'EXECUTE',
  REVIEW:  'REVIEW',
  BLOCK:   'BLOCK',
  PENDING: 'PENDING',
});

/** @enum {string} Pipeline stage names in order */
export const PipelineStage = Object.freeze({
  NORMALIZE: 'NORMALIZE',
  MANIFEST:  'MANIFEST',
  Z3_PROOF:  'Z3 PROOF',
  POLICY:    'POLICY',
  SEMANTIC:  'SEMANTIC',
  EXEC:      'EXEC',
});

/** Ordered list of pipeline stages for display */
export const PIPELINE_STAGES_ORDERED = [
  PipelineStage.NORMALIZE,
  PipelineStage.MANIFEST,
  PipelineStage.Z3_PROOF,
  PipelineStage.POLICY,
  PipelineStage.SEMANTIC,
  PipelineStage.EXEC,
];

/** @enum {string} DAG node tool types */
export const ToolKind = Object.freeze({
  QUERY:   'QUERY',
  COMMAND: 'COMMAND',
});

/** @enum {string} DAG node execution state */
export const NodeState = Object.freeze({
  PENDING:  'pending',
  PASS:     'pass',
  BLOCK:    'block',
  REVIEW:   'review',
});

/** Risk score zone thresholds */
export const RiskThreshold = Object.freeze({
  AUTO_EXECUTE: 0.29,
  REVIEW:       0.74,
  BLOCK:        1.00,
});

/** Semantic color values mapped to decision states */
export const DecisionColor = Object.freeze({
  [Decision.EXECUTE]: '#00ff88',
  [Decision.REVIEW]:  '#ffaa00',
  [Decision.BLOCK]:   '#ff3366',
  [Decision.PENDING]: '#606070',
});

/** Risk zone colors for the gauge */
export const RiskZoneColor = Object.freeze({
  LOW:    '#00ff88',
  MEDIUM: '#ffaa00',
  HIGH:   '#ff3366',
});

/** WebSocket reconnect settings */
export const WS_CONFIG = Object.freeze({
  MAX_RETRIES:   5,
  RETRY_DELAY_MS: 2000,
  PING_INTERVAL_MS: 30000,
});

/** Audit log max visible rows */
export const AUDIT_MAX_ROWS = 200;

/** Session default TTL in seconds (60 minutes) */
export const SESSION_DEFAULT_TTL_SECONDS = 3600;

/** TTL warning threshold in seconds (5 minutes) */
export const TTL_WARNING_THRESHOLD_SECONDS = 300;
