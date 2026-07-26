/**
 * AEGIS Control Plane — Formatters
 * Phase 17: Utility functions for formatting data for display.
 */

import { Decision, RiskThreshold } from './constants.js';

/**
 * Formats a Date object or timestamp to HH:MM:SS.mmm
 * @param {Date|number} dateOrMs - Date object or epoch ms
 * @returns {string} Formatted time string e.g. "03:01:02.340"
 */
export function formatTime(dateOrMs) {
  if (!dateOrMs) return '—';
  const d = dateOrMs instanceof Date ? dateOrMs : new Date(dateOrMs);
  if (isNaN(d.getTime())) return '—';
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  const ss = String(d.getSeconds()).padStart(2, '0');
  const ms = String(d.getMilliseconds()).padStart(3, '0');
  return `${hh}:${mm}:${ss}.${ms}`;
}

/**
 * Formats a risk score float to a display string with 2 decimal places.
 * @param {number} score - Risk score between 0.0 and 1.0
 * @returns {string} e.g. "0.18"
 */
export function formatRisk(score) {
  return Number(score).toFixed(2);
}

/**
 * Formats a latency number in milliseconds to display string.
 * @param {number|null} ms - Latency in milliseconds, or null/undefined
 * @returns {string} e.g. "188ms" or "—"
 */
export function formatLatency(ms) {
  if (ms === null || ms === undefined || ms === '') return '—';
  const num = Number(ms);
  if (isNaN(num)) return '—';
  if (num >= 1000) return `${(num / 1000).toFixed(1)}s`;
  return `${Math.round(num)}ms`;
}

/**
 * Formats seconds into MM:SS countdown string.
 * @param {number} totalSeconds - Remaining seconds
 * @returns {string} e.g. "58:23"
 */
export function formatCountdown(totalSeconds) {
  const s = Math.max(0, Math.floor(totalSeconds));
  const mins = Math.floor(s / 60);
  const secs = s % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

/**
 * Returns a CSS class suffix based on the risk score value.
 * @param {number} score - Risk score between 0.0 and 1.0
 * @returns {'low'|'medium'|'high'} CSS class suffix
 */
export function getRiskClass(score) {
  if (score <= RiskThreshold.AUTO_EXECUTE) return 'low';
  if (score <= RiskThreshold.REVIEW)       return 'medium';
  return 'high';
}

/**
 * Returns a human-readable label for the risk zone.
 * @param {number} score - Risk score between 0.0 and 1.0
 * @returns {string} Zone label
 */
export function getRiskLabel(score) {
  if (score <= RiskThreshold.AUTO_EXECUTE) return 'LOW RISK · AUTO-EXECUTE';
  if (score <= RiskThreshold.REVIEW)       return 'MODERATE · REVIEW';
  return 'HIGH RISK · BLOCKED';
}

/**
 * Returns the semantic color hex for a risk score.
 * @param {number} score
 * @returns {string} CSS color hex
 */
export function getRiskColor(score) {
  if (score <= RiskThreshold.AUTO_EXECUTE) return '#0ea5e9';  /* Sky blue — low */
  if (score <= RiskThreshold.REVIEW)       return '#d97706';  /* Amber — review */
  return '#dc2626';                                           /* Vivid red — blocked */
}

/**
 * Returns a CSS class suffix based on a decision string.
 * @param {string} decision - One of Decision enum values
 * @returns {string} CSS modifier class
 */
export function getDecisionClass(decision) {
  return (decision || '').toLowerCase();
}

/**
 * Truncates a string to maxLength with ellipsis.
 * @param {string} str - Input string
 * @param {number} [maxLength=80] - Maximum character count
 * @returns {string} Truncated string
 */
export function truncate(str, maxLength = 80) {
  if (!str) return '';
  if (str.length <= maxLength) return str;
  return str.slice(0, maxLength - 1) + '…';
}

/**
 * Escapes a string for safe HTML insertion.
 * @param {string} str
 * @returns {string}
 */
export function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

/**
 * Formats a sha256 hash for compact display (first 8 + last 4 chars).
 * @param {string} hash - Full sha256 hash possibly prefixed with "sha256:"
 * @returns {string} e.g. "sha256:7a3f…4b2e"
 */
export function formatHash(hash) {
  if (!hash) return '—';
  const clean = hash.replace(/^sha256:/, '');
  if (clean.length <= 16) return hash;
  return `sha256:${clean.slice(0, 8)}…${clean.slice(-4)}`;
}
