import React, { useEffect, useState } from 'react';
import { getRiskColor, getRiskLabel, formatRisk } from '../utils/formatters.js';

const CX = 100, CY = 100, R = 80;

function scoreToAngle(score) {
  const clamped = Math.max(0, Math.min(1, score));
  return -180 + clamped * 180;
}

function polarToCartesian(angleDeg, radius) {
  const rad = (angleDeg * Math.PI) / 180;
  return {
    x: CX + radius * Math.cos(rad),
    y: CY + radius * Math.sin(rad),
  };
}

function arcPath(startAngle, endAngle, radius) {
  const start = polarToCartesian(startAngle, radius);
  const end = polarToCartesian(endAngle, radius);
  const large = endAngle - startAngle > 180 ? 1 : 0;
  return `M ${start.x} ${start.y} A ${radius} ${radius} 0 ${large} 1 ${end.x} ${end.y}`;
}

export default function RiskGauge({ score = 0 }) {
  const [currentScore, setCurrentScore] = useState(0);

  useEffect(() => {
    setCurrentScore(score);
  }, [score]);

  const targetAngle = scoreToAngle(currentScore);
  const color = getRiskColor(currentScore);
  const label = getRiskLabel(currentScore);
  
  const rotationDeg = targetAngle - (-180);

  const zoneLabelData = [
    { angle: -155, text: 'LOW', color: '#0369a1' },
    { angle: -90, text: 'MED', color: '#92400e' },
    { angle: -28, text: 'HIGH', color: '#991b1b' },
  ];

  const ticks = [];
  for (let i = 0; i <= 10; i++) {
    const angle = -180 + i * 18;
    const inner = polarToCartesian(angle, R - 10);
    const outer = polarToCartesian(angle, R - 2);
    ticks.push({ inner, outer, key: i, major: i % 5 === 0 });
  }

  return (
    <div className="card gauge-card">
      <div className="card-header">
        <h2 className="card-title">RISK GAUGE</h2>
        <span className="card-subtitle">current action</span>
      </div>
      <div className="card-body">
        <div className="gauge-container">
          <svg viewBox="0 0 200 120" aria-label="Risk score gauge" role="img" className="gauge-svg">
            <defs>
              <linearGradient id="gaugeGrad" gradientUnits="userSpaceOnUse" x1="20" y1="100" x2="180" y2="100">
                <stop offset="0%" stopColor="#0ea5e9" />
                <stop offset="25%" stopColor="#06b6d4" />
                <stop offset="50%" stopColor="#eab308" />
                <stop offset="75%" stopColor="#f97316" />
                <stop offset="100%" stopColor="#dc2626" />
              </linearGradient>
            </defs>

            <path
              d={arcPath(-180, 0, R)}
              fill="none"
              stroke="rgba(13, 56, 89, 0.12)"
              strokeWidth="18"
              strokeLinecap="round"
            />
            <path
              d={arcPath(-180, 0, R)}
              fill="none"
              stroke="url(#gaugeGrad)"
              strokeWidth="16"
              strokeLinecap="round"
              opacity="1"
            />

            {zoneLabelData.map(({ angle, text, color }, idx) => {
              const pos = polarToCartesian(angle, R + 20);
              return (
                <text
                  key={idx}
                  x={pos.x}
                  y={pos.y}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize="8.5"
                  fontFamily="Plus Jakarta Sans, Inter, sans-serif"
                  fontWeight="700"
                  letterSpacing="0.8"
                  fill={color}
                  opacity="1"
                >
                  {text}
                </text>
              );
            })}

            {ticks.map((t) => (
              <line
                key={t.key}
                x1={t.inner.x}
                y1={t.inner.y}
                x2={t.outer.x}
                y2={t.outer.y}
                stroke="rgba(255, 255, 255, 0.85)"
                strokeWidth={t.major ? '2' : '1'}
              />
            ))}

            <g
              className="gauge-needle"
              aria-hidden="true"
              style={{
                transform: `rotate(${rotationDeg}deg)`,
                transformOrigin: `${CX}px ${CY}px`,
                transition: 'transform 700ms cubic-bezier(0.34, 1.56, 0.64, 1)',
              }}
            >
              <line
                x1={CX}
                y1={CY}
                x2={CX - R + 14}
                y2={CY}
                stroke="#0d3859"
                strokeWidth="2.5"
                strokeLinecap="round"
              />
              <circle
                cx={CX}
                cy={CY}
                r="5"
                fill="#0d3859"
                stroke="rgba(255,255,255,0.7)"
                strokeWidth="1.5"
              />
            </g>
          </svg>
        </div>

        <div className="gauge-score" aria-live="polite" aria-label="Current risk score">
          <div
            className="gauge-score-value"
            style={{
              color: color,
              textShadow: `0 0 20px ${color}60, 0 0 40px ${color}25`,
            }}
          >
            {formatRisk(currentScore)}
          </div>
          <div
            className="gauge-score-label"
            style={{ color: color }}
          >
            {label}
          </div>
        </div>

        <div className="gauge-legend" aria-hidden="true">
          <span className="gauge-legend-item">
            <span className="gauge-legend-dot" style={{ background: '#0ea5e9' }}></span>
            0.00–0.29
          </span>
          <span className="gauge-legend-item">
            <span className="gauge-legend-dot" style={{ background: '#eab308' }}></span>
            0.30–0.74
          </span>
          <span className="gauge-legend-item">
            <span className="gauge-legend-dot" style={{ background: '#dc2626' }}></span>
            0.75–1.00
          </span>
        </div>
      </div>
    </div>
  );
}
