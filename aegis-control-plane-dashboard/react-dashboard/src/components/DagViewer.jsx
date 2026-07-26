import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';

const NODE_R = 22;
const NODE_W = 52;
const NODE_H = 38;
const NODE_RX = 8;

const STATE_FILL = {
  pass: '#00a2c7',
  block: '#e11d48',
  review: '#f59e0b',
  pending: '#e0f0f6',
};
const STATE_STROKE = {
  pass: '#007a99',
  block: '#be185d',
  review: '#b45309',
  pending: '#84a2b5',
};
const STATE_FILL_OPACITY = {
  pass: 0.15,
  block: 0.12,
  review: 0.14,
  pending: 0.50,
};

export default function DagViewer({ graphData, selectedNodeId, onNodeClick }) {
  const containerRef = useRef(null);
  const simulationRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || !graphData || !graphData.nodes.length) return;

    const container = containerRef.current;
    const width = container.clientWidth || 400;
    const height = container.clientHeight || 280;

    // Clear old SVG
    d3.select(container).selectAll('*').remove();
    if (simulationRef.current) simulationRef.current.stop();

    const svg = d3
      .select(container)
      .append('svg')
      .attr('id', 'dag-svg')
      .attr('width', '100%')
      .attr('height', '100%')
      .attr('viewBox', `0 0 ${width} ${height}`)
      .attr('aria-label', 'Execution graph — tool dependency DAG')
      .attr('role', 'img');

    const defs = svg.append('defs');
    defs
      .append('marker')
      .attr('id', 'arrowhead')
      .attr('viewBox', '0 -5 10 10')
      .attr('refX', 28)
      .attr('refY', 0)
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .attr('orient', 'auto')
      .append('path')
      .attr('d', 'M0,-5L10,0L0,5')
      .attr('fill', 'rgba(13,56,89,0.35)');

    const pattern = defs
      .append('pattern')
      .attr('id', 'grid')
      .attr('width', 24)
      .attr('height', 24)
      .attr('patternUnits', 'userSpaceOnUse');
    pattern
      .append('path')
      .attr('d', 'M 24 0 L 0 0 0 24')
      .attr('fill', 'none')
      .attr('stroke', 'rgba(0,162,199,0.08)')
      .attr('stroke-width', '0.5');

    svg.append('rect').attr('width', '100%').attr('height', '100%').attr('fill', 'url(#grid)');

    const g = svg.append('g').attr('class', 'dag-group');

    svg.call(
      d3
        .zoom()
        .scaleExtent([0.5, 2.5])
        .on('zoom', (event) => g.attr('transform', event.transform))
    );

    const nodes = (graphData && Array.isArray(graphData.nodes)) ? graphData.nodes.map((n) => ({ ...n })) : [];
    const links = (graphData && Array.isArray(graphData.edges)) ? graphData.edges.map((e) => ({ ...e })) : [];

    const simulation = d3
      .forceSimulation(nodes)
      .force('link', d3.forceLink(links).id((d) => d.id).distance(110).strength(0.8))
      .force('charge', d3.forceManyBody().strength(-280))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(50));
    
    simulationRef.current = simulation;

    const linkSel = g
      .selectAll('.dag-link')
      .data(links)
      .enter()
      .append('path')
      .attr('class', 'dag-link')
      .attr('marker-end', 'url(#arrowhead)');

    const nodeSel = g
      .selectAll('.dag-node')
      .data(nodes)
      .enter()
      .append('g')
      .attr('class', (d) => `dag-node ${selectedNodeId === d.id ? 'selected' : ''}`)
      .attr('role', 'button')
      .attr('tabIndex', '0')
      .attr('aria-label', (d) => `${d.id} — ${d.state}, kind: ${d.kind}`)
      .call(
        d3
          .drag()
          .on('start', (event, d) => {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
          })
          .on('drag', (event, d) => {
            d.fx = event.x;
            d.fy = event.y;
          })
          .on('end', (event, d) => {
            if (!event.active) simulation.alphaTarget(0);
            // Keep node pinned where pulled
            d.fx = event.x;
            d.fy = event.y;
          })
      );

    nodeSel.each(function (d) {
      const sel = d3.select(this);
      const fill = STATE_FILL[d.state] || STATE_FILL['pending'];
      const stroke = STATE_STROKE[d.state] || STATE_STROKE['pending'];
      const fillOp = STATE_FILL_OPACITY[d.state] ?? 0.05;

      const isSelected = selectedNodeId === d.id;

      // Selection box outline (matches black rounded rectangle in screenshot)
      if (isSelected) {
        sel
          .append('rect')
          .attr('x', -NODE_W / 2 - 6)
          .attr('y', -NODE_H / 2 - 6)
          .attr('width', NODE_W + 12)
          .attr('height', NODE_H + 34)
          .attr('rx', 10)
          .attr('fill', 'none')
          .attr('stroke', '#0d172a')
          .attr('stroke-width', '2.5')
          .attr('class', 'selection-outline');
      }

      if (d.kind === 'QUERY') {
        sel
          .append('circle')
          .attr('r', NODE_R)
          .attr('fill', fill)
          .attr('fill-opacity', fillOp)
          .attr('stroke', stroke)
          .attr('stroke-width', d.state === 'block' ? 2.5 : 1.8);
      } else {
        sel
          .append('rect')
          .attr('x', -NODE_W / 2)
          .attr('y', -NODE_H / 2)
          .attr('width', NODE_W)
          .attr('height', NODE_H)
          .attr('rx', NODE_RX)
          .attr('fill', fill)
          .attr('fill-opacity', fillOp)
          .attr('stroke', stroke)
          .attr('stroke-width', d.state === 'block' ? 2.5 : 1.8);
      }

      const stateIcon = { pass: '✓', block: '✕', review: '!', pending: '○' };
      sel
        .append('text')
        .attr('class', 'dag-node-label')
        .attr('dy', '-4')
        .text(stateIcon[d.state] || '○')
        .attr('fill', stroke)
        .attr('font-size', '10')
        .attr('font-weight', '700');

      sel
        .append('text')
        .attr('class', 'dag-node-label')
        .attr('dy', d.kind === 'QUERY' ? NODE_R + 14 : NODE_H / 2 + 14)
        .text(d.id)
        .attr('fill', '#0d3859')
        .attr('font-size', '11');

      sel
        .append('text')
        .attr('class', 'dag-node-kind')
        .attr('dy', d.kind === 'QUERY' ? NODE_R + 24 : NODE_H / 2 + 24)
        .text(d.kind)
        .attr('fill', 'rgba(13,56,89,0.35)')
        .attr('font-size', '8');

      if (d.state === 'block') {
        const pulseEl =
          d.kind === 'QUERY'
            ? sel
                .insert('circle', ':first-child')
                .attr('r', NODE_R + 7)
                .attr('fill', 'none')
                .attr('stroke', '#e11d48')
                .attr('stroke-width', '1.5')
                .attr('opacity', 0)
                .style('pointer-events', 'none')
            : sel
                .insert('rect', ':first-child')
                .attr('x', -NODE_W / 2 - 7)
                .attr('y', -NODE_H / 2 - 7)
                .attr('width', NODE_W + 14)
                .attr('height', NODE_H + 14)
                .attr('rx', NODE_RX + 4)
                .attr('fill', 'none')
                .attr('stroke', '#e11d48')
                .attr('stroke-width', '1.5')
                .attr('opacity', 0)
                .style('pointer-events', 'none');

        (function pulseFn() {
          pulseEl
            .attr('opacity', 0.8)
            .transition()
            .duration(1200)
            .attr('opacity', 0)
            .on('end', pulseFn);
        })();
      }
    });

    nodeSel
      .on('click', (event, d) => {
        event.stopPropagation();
        if (onNodeClick) onNodeClick(d);
      })
      .on('keydown', (event, d) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          if (onNodeClick) onNodeClick(d);
        }
      });

    simulation.on('tick', () => {
      linkSel.attr('d', (d) => {
        if (!d || !d.source || !d.target) return '';
        const sx = typeof d.source.x === 'number' && !isNaN(d.source.x) ? d.source.x : width / 2;
        const sy = typeof d.source.y === 'number' && !isNaN(d.source.y) ? d.source.y : height / 2;
        const tx = typeof d.target.x === 'number' && !isNaN(d.target.x) ? d.target.x : width / 2;
        const ty = typeof d.target.y === 'number' && !isNaN(d.target.y) ? d.target.y : height / 2;
        const dx = tx - sx;
        const dy = ty - sy;
        const dr = Math.sqrt(dx * dx + dy * dy) * 1.5;
        if (isNaN(dr) || dr === 0) return `M${sx},${sy} L${tx},${ty}`;
        return `M${sx},${sy} A${dr},${dr} 0 0,1 ${tx},${ty}`;
      });
      nodeSel.attr('transform', (d) => {
        const x = typeof d.x === 'number' && !isNaN(d.x) ? d.x : width / 2;
        const y = typeof d.y === 'number' && !isNaN(d.y) ? d.y : height / 2;
        return `translate(${x},${y})`;
      });
    });

    return () => {
      simulation.on('tick', null);
      simulation.stop();
    };
  }, [graphData, selectedNodeId, onNodeClick]);

  return (
    <div className="card graph-card">
      <div className="card-header">
        <h2 className="card-title">EXECUTION GRAPH</h2>
        <span className="card-subtitle">
          {graphData && Array.isArray(graphData.nodes) && Array.isArray(graphData.edges)
            ? `${graphData.nodes.length} nodes · ${graphData.edges.length} edges`
            : '0 nodes · 0 edges'}
        </span>
      </div>
      <div className="card-body">
        <div id="dag-container" ref={containerRef} style={{ width: '100%', height: '100%', position: 'relative' }}></div>
      </div>
    </div>
  );
}
