import React, { useState, useEffect } from 'react';
import { PIPELINE_STAGES_ORDERED } from '../utils/constants.js';
import { formatLatency } from '../utils/formatters.js';

function stageIcon(status) {
  switch (status) {
    case 'pass': return '✓';
    case 'block': return '✕';
    case 'active': return '◉';
    case 'skip': return '—';
    default: return '○';
  }
}

function stageAriaLabel(name, status, latencyMs) {
  const latency = latencyMs != null ? `, latency ${latencyMs}ms` : '';
  return `${name} stage: ${status}${latency}`;
}

const StageItem = ({ name, status, latencyMs }) => {
  const [flash, setFlash] = useState(false);
  const [prevStatus, setPrevStatus] = useState(status);

  useEffect(() => {
    if (status !== prevStatus && (status === 'pass' || status === 'block')) {
      setFlash(true);
    }
    setPrevStatus(status);
  }, [status, prevStatus]);

  return (
    <div
      className={`pipeline-stage pipeline-stage--${status} ${flash ? 'anim-stage-flash' : ''}`}
      role="listitem"
      aria-label={stageAriaLabel(name, status, latencyMs)}
      tabIndex="0"
      onAnimationEnd={() => setFlash(false)}
    >
      <div className="pipeline-stage-name">
        <span className="stage-icon" aria-hidden="true">{stageIcon(status)}</span>
        <span>{name}</span>
      </div>
      <div className="pipeline-stage-latency">
        {latencyMs != null ? formatLatency(latencyMs) : '—'}
      </div>
    </div>
  );
};

export default function StageTimeline({ stages = [], totalLatency = 0 }) {
  const stagesMap = new Map(stages.map((s) => [s.name, s]));

  return (
    <div className="card pipeline-card">
      <div className="card-header">
        <h2 className="card-title">PIPELINE STAGE TIMELINE</h2>
        <span className="card-subtitle" id="timeline-total-latency">
          total {totalLatency}ms
        </span>
      </div>
      <div className="card-body">
        <div className="pipeline-stages" role="list" aria-label="Pipeline stages">
          {PIPELINE_STAGES_ORDERED.map((stageName, index) => {
            const stageData = stagesMap.get(stageName) || { status: 'pending', latencyMs: null };
            return (
              <React.Fragment key={stageName}>
                <StageItem name={stageName} status={stageData.status} latencyMs={stageData.latencyMs} />
                {index < PIPELINE_STAGES_ORDERED.length - 1 && (
                  <div className="pipeline-stage-arrow" aria-hidden="true">›</div>
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </div>
  );
}
