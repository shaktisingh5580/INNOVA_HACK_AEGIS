import React, { useState, useMemo } from 'react';
import {
  formatTime,
  formatRisk,
  formatLatency,
  getRiskClass,
  getDecisionClass,
} from '../utils/formatters.js';

const DECISION_ICON = {
  EXECUTE: '',
  REVIEW: '⚠',
  BLOCK: '🛑',
};

const COLUMNS = [
  { key: 'timestamp', label: 'TIME', cls: 'col-time' },
  { key: 'tool', label: 'TOOL', cls: 'col-tool' },
  { key: 'decision', label: 'DECISION', cls: 'col-decision' },
  { key: 'risk', label: 'RISK', cls: 'col-risk' },
  { key: 'stage', label: 'STAGE', cls: 'col-stage' },
  { key: 'latencyMs', label: 'LATENCY', cls: 'col-latency' },
];

export default function AuditTable({ entries = [], filterText = '' }) {
  const [sortCol, setSortCol] = useState('timestamp');
  const [sortAsc, setSortAsc] = useState(false);

  const handleSort = (key) => {
    if (sortCol === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortCol(key);
      setSortAsc(key !== 'timestamp');
    }
  };

  const sortedAndFiltered = useMemo(() => {
    let filtered = [...entries];

    if (filterText) {
      const q = filterText.toLowerCase();
      filtered = filtered.filter(
        (e) =>
          (e.tool && String(e.tool).toLowerCase().includes(q)) ||
          (e.decision && String(e.decision).toLowerCase().includes(q)) ||
          (e.stage && String(e.stage).toLowerCase().includes(q))
      );
    }

    filtered.sort((a, b) => {
      let av = a[sortCol];
      let bv = b[sortCol];
      if (sortCol === 'timestamp') {
        av = +new Date(av);
        bv = +new Date(bv);
      }
      if (av < bv) return sortAsc ? -1 : 1;
      if (av > bv) return sortAsc ? 1 : -1;
      return 0;
    });

    return filtered;
  }, [entries, filterText, sortCol, sortAsc]);

  return (
    <div className="audit-table-wrapper" aria-live="polite" aria-label="Real-time audit log" aria-relevant="additions">
      <table className="audit-table" role="table" aria-label="Security audit events">
        <thead role="rowgroup">
          <tr role="row">
            {COLUMNS.map((col) => {
              const isActive = sortCol === col.key;
              return (
                <th
                  key={col.key}
                  role="columnheader"
                  scope="col"
                  tabIndex="0"
                  aria-label={`Sort by ${col.label}`}
                  className={isActive ? 'sort-active' : ''}
                  onClick={() => handleSort(col.key)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      handleSort(col.key);
                    }
                  }}
                >
                  {col.label} <span className="sort-icon" aria-hidden="true">{isActive ? (sortAsc ? '↑' : '↓') : '↕'}</span>
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody role="rowgroup">
          {sortedAndFiltered.map((entry) => {
            const decClass = getDecisionClass(entry.decision);
            const riskClass = getRiskClass(entry.risk);
            const icon = DECISION_ICON[entry.decision] || '';
            const key = entry.id || `${entry.timestamp}-${entry.tool}`;

            return (
              <tr key={key} role="row" tabIndex="0" className="anim-row-enter">
                <td className="col-time" role="cell">
                  <span>{formatTime(entry.timestamp)}</span>
                </td>
                <td className="col-tool" role="cell">{entry.tool}</td>
                <td className="col-decision" role="cell">
                  <span className={`badge badge--${decClass}`} aria-label={`Decision: ${entry.decision}`}>
                    {icon && <span aria-hidden="true">{icon} </span>}
                    {entry.decision}
                  </span>
                </td>
                <td className="col-risk" role="cell">
                  <span className={`risk-value--${riskClass}`} aria-label={`Risk score ${formatRisk(entry.risk)}`}>
                    {formatRisk(entry.risk)}
                  </span>
                </td>
                <td className="col-stage" role="cell">{entry.stage}</td>
                <td className="col-latency" role="cell">{formatLatency(entry.latencyMs)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
