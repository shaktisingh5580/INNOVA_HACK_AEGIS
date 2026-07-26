import React, { useEffect, useState } from 'react';
import { formatRisk, formatLatency } from '../utils/formatters.js';

const ICONS = { block: '🛑', drift: '⚡', review: '⚠️' };
const TITLES = { block: 'BLOCKED', drift: 'DRIFT DETECTED', review: 'REVIEW REQUIRED' };

export default function AlertBanner({ alert, onDismiss }) {
  const [isVisible, setIsVisible] = useState(false);
  const [isAnimatingOut, setIsAnimatingOut] = useState(false);

  useEffect(() => {
    if (alert) {
      setIsVisible(true);
      setIsAnimatingOut(false);
      
      const timer = setTimeout(() => {
        handleDismiss();
      }, 12000);
      return () => clearTimeout(timer);
    } else {
      setIsVisible(false);
    }
  }, [alert]);

  const handleDismiss = () => {
    setIsAnimatingOut(true);
    setTimeout(() => {
      setIsVisible(false);
      if (onDismiss) onDismiss();
    }, 280);
  };

  if (!isVisible || !alert) return null;

  const icon = ICONS[alert.type] || '🛑';
  const title = TITLES[alert.type] || 'ALERT';

  const style = isAnimatingOut
    ? { opacity: 0, transform: 'translateY(-16px)', transition: 'opacity 250ms ease-in, transform 250ms ease-in' }
    : {};

  return (
    <div
      className="alert-banner anim-slide-down"
      role="alertdialog"
      aria-modal="false"
      aria-label={`${title}: ${alert.tool} — ${alert.reason}`}
      style={style}
    >
      <div className="alert-icon" aria-hidden="true">{icon}</div>
      <div className="alert-content">
        <div className="alert-title">
          {title}: <em>{alert.tool}</em> attempt intercepted
        </div>
        <div className="alert-reason">{alert.reason}</div>
        <div className="alert-meta">
          <span className="alert-meta-item">
            <strong>Risk:</strong> <span style={{ color: '#e11d48' }}>{formatRisk(alert.risk)}</span>
          </span>
          <span className="alert-meta-item">
            <strong>Stage:</strong> {alert.stage}
          </span>
          {alert.latencyMs != null && (
            <span className="alert-meta-item">
              <strong>Latency:</strong> {formatLatency(alert.latencyMs)}
            </span>
          )}
          {alert.sessionId && (
            <span className="alert-meta-item">
              <strong>Session:</strong> {alert.sessionId}
            </span>
          )}
        </div>
      </div>
      <div className="alert-dismiss">
        <button
          className="btn btn--ghost btn--sm"
          aria-label="Dismiss alert"
          tabIndex="0"
          onClick={handleDismiss}
        >
          Dismiss
        </button>
      </div>
    </div>
  );
}
