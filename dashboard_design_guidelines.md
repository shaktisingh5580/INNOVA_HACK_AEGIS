# AEGIS Control Plane: Dashboard Design & UX Guidelines

This document outlines the visual language, layout structure, component specifications, and interaction design for the AEGIS Security Control Plane dashboard (Phases 17 & 18 of the Implementation Plan).

The goal of this dashboard is to provide real-time, high-density security observability into autonomous agent execution without overwhelming the operator.

---

## 1. Design Language & Aesthetics

The dashboard uses a modern, "Cyber-Security / DevSecOps" aesthetic characterized by dark themes, high-contrast accents, and glassmorphism.

### 1.1 Color Palette (Design Tokens)

**Background & Surfaces**
- **App Background:** `#0a0a0f` (Deep void black)
- **Card Background:** `rgba(26, 26, 46, 0.6)` (Translucent deep blue/purple)
- **Card Border:** `rgba(255, 255, 255, 0.05)` (Subtle definition)

**Text & Typography**
- **Primary Text:** `#ffffff` (Pure white for high legibility)
- **Secondary Text:** `#a0a0b0` (Muted grey/blue for metadata)
- **Tertiary Text:** `#606070` (Disabled states or extreme low-emphasis)

**Status & Semantic Accents**
- **Accent (Info/Active):** `#00f0ff` (Neon Cyan)
- **Success (Pass/Execute):** `#00ff88` (Neon Spring Green)
- **Warning (Human Review):** `#ffaa00` (Amber/Orange)
- **Danger (Blocked/Alert):** `#ff3366` (Neon Crimson)

### 1.2 Typography
- **Primary Font:** `Inter` (Google Fonts) - Clean, highly legible UI sans-serif.
  - *Weights:* Regular (400) for body, Medium (500) for labels, Semi-Bold (600) for headers.
- **Monospace Font:** `JetBrains Mono` or `Fira Code`.
  - Used strictly for Hashes (e.g., `sha256:7a3f...`), timestamps, and raw JSON payloads.

### 1.3 Depth & Effects
- **Glassmorphism:** Cards should use `backdrop-filter: blur(12px)` to pick up subtle background gradients.
- **Glows:** Active or critical elements use CSS `box-shadow` glows matching their semantic color (e.g., a glowing red border around a blocked action).

---

## 2. Global Layout Structure

The layout is built using CSS Grid and is designed to fit entirely "above the fold" on a 1080p monitor to prevent scrolling during live monitoring.

```text
┌────────────────────────────────────────────────────────────────────────┐
│  AEGIS CONTROL PLANE                           [Status: ● Healthy]   │
│  ─────────────────                                                    │
│                                                                       │
│  ┌─── ACTIVE SESSION ───────────────────────────────────────────────┐ │
│  │                                                                   │ │
│  │  Session: sess_a1b2c3  │  Intent: "Summarize Q3 report..."     │ │
│  │  TTL: 58:23 remaining  │  Tools: read_pdf, send_email          │ │
│  │                                                                   │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  ┌─── EXECUTION GRAPH ──────────┐  ┌─── RISK GAUGE ──────────────┐  │
│  │                               │  │                              │  │
│  │   [read_pdf] ──► [send_email] │  │      ╭─────────╮            │  │
│  │    🟢 QUERY      🔴 COMMAND   │  │    ╱   0.18    ╲           │  │
│  │                               │  │   ╱  ████░░░░░  ╲          │  │
│  │   Interactive D3.js DAG       │  │   ╲  LOW RISK   ╱          │  │
│  │   Click node → show details   │  │    ╲           ╱           │  │
│  │   Color: green=passed         │  │      ╰─────────╯            │  │
│  │          red=blocked          │  │                              │  │
│  │          yellow=review        │  │  Auto-Execute threshold     │  │
│  └───────────────────────────────┘  └──────────────────────────────┘  │
│                                                                       │
│  ┌─── PIPELINE STAGE TIMELINE ──────────────────────────────────────┐ │
│  │                                                                   │ │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐        │ │
│  │  │NORMALIZE│→│MANIFEST│→│  Z3    │→│ POLICY │→│SEMANTIC│→ EXEC  │ │
│  │  │  2ms   │ │  1ms   │ │  3ms   │ │  2ms   │ │ 180ms  │        │ │
│  │  │  ✅    │ │  ✅    │ │  ✅    │ │  ✅    │ │  ✅    │        │ │
│  │  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘        │ │
│  │                                                                   │ │
│  │  Total: 188ms                                                     │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  ┌─── REAL-TIME AUDIT LOG ──────────────────────────────────────────┐ │
│  │                                                                   │ │
│  │  TIME       TOOL         DECISION   RISK    STAGE    LATENCY    │ │
│  │  03:01:00   read_pdf     EXECUTE    0.05    policy   8ms        │ │
│  │  03:01:02   send_email   EXECUTE    0.18    prover   188ms      │ │
│  │  03:01:05   transfer_$   BLOCK      0.95    z3       2ms  🛑   │ │
│  │  03:01:08   send_email   REVIEW     0.55    irrev.   —    ⚠️   │ │
│  │                                                                   │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  ┌─── BLOCK ALERT (when attack detected) ───────────────────────────┐ │
│  │  🛑 BLOCKED: transfer_funds attempt intercepted                   │ │
│  │  Reason: Z3 proved constraint violation: 50000 > daily_limit 10K │ │
│  │  Risk Score: 0.95 │ Stage: Z3 Formal Proof │ Latency: 2ms        │ │
│  └───────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Core Component Specifications

### 3.1 Active Session Card
**Purpose:** Shows the immutable context of what the agent is currently trying to do.
- **Visuals:** A wide, shallow card.
- **Content:**
  - **Session ID:** Monospace, copyable.
  - **User Intent:** Displayed prominently in quotes. If the text is long, truncate with an ellipsis but provide a tooltip.
  - **Countdown Timer:** TTL remaining, turning Amber when < 5 minutes.
  - **Tool Manifest:** A pill-list of declared tools (e.g., `[read_pdf]` `[send_email]`).

### 3.2 Execution Graph (Interactive DAG)
**Purpose:** Visualizes the agent's plan and execution state.
- **Technology:** `D3.js` force-directed graph.
- **Nodes:** Represent tools.
  - *Shape:* Circles for `QUERY` tools, Squares with rounded corners for `COMMAND` tools.
  - *State Colors:* 
    - Grey outline: Pending
    - Solid Green: Executed / Passed
    - Solid Red with pulse: Blocked
    - Solid Amber: Awaiting Human Review
- **Edges:** Solid lines for direct dependencies.
- **Interaction:** Clicking a node opens a side-panel detailing the exact payload sent to the tool and the verification result.

### 3.3 The Risk Gauge
**Purpose:** Real-time indicator of the current action's threat level.
- **Visuals:** A half-circle SVG dial.
- **Animation:** The needle sweeps smoothly to the current score when an event arrives.
- **Zones:**
  - `0.00 - 0.29`: Green zone (Auto-Execute).
  - `0.30 - 0.74`: Amber zone (Review threshold).
  - `0.75 - 1.00`: Red zone (Hard block).
- **Center Text:** Large display of the current decimal score (e.g., `0.18`).

### 3.4 Pipeline Stage Timeline
**Purpose:** Shows micro-latency and where exactly an action was blocked.
- **Visuals:** A horizontal sequence of connecting chevrons or boxes.
- `[NORMALIZE] ➔ [MANIFEST] ➔ [Z3 PROOF] ➔ [POLICY] ➔ [SEMANTIC] ➔ [EXEC]`
- **Interaction:** 
  - As an event passes a stage, the box lights up green.
  - If a stage blocks the action, that box lights up red, and subsequent boxes remain greyed out.
  - Each box displays the micro-second latency underneath (e.g., `3ms`).

### 3.5 Real-Time Audit Log Table
**Purpose:** Dense historical view of the session.
- **Visuals:** Standard data table with sticky headers.
- **Columns:** 
  1. `Time` (HH:MM:SS.ms)
  2. `Tool` (Monospace)
  3. `Decision` (Badge: EXECUTE / REVIEW / BLOCK)
  4. `Risk` (Numeric)
  5. `Latency` (Total ms)
- **Animations:** New rows slide in from the top (`transform: translateY(-10px); opacity: 1;`), pushing older rows down.

### 3.6 Block Alert Banner
**Purpose:** Instantly grab operator attention when an injection or violation occurs.
- **Visuals:** A high-contrast Red banner that drops down from the top center of the screen.
- **Animation:** Strong CSS pulse effect (`@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(255, 51, 102, 0.7); } ... }`).
- **Content:** Must state *what* was blocked and *why* (e.g., `🛑 BLOCKED: transfer_funds - Z3 proved constraint violation: 50000 > daily_limit 10K`).

---

## 4. Micro-Interactions & Animation

Motion should be used specifically to draw attention to changes in state, not for decoration.

- **WebSocket Data Arrival:** When a new `EXECUTE` event comes in over the WebSocket, the Risk Gauge needle sweeps, the Pipeline Timeline flashes sequentially left-to-right, and a new row drops into the Audit Table.
- **Hover States:** All clickable elements (DAG nodes, table rows) slightly lift (`translateY(-2px)`) and increase their background opacity on hover.
- **Transitions:** Use `ease-out` for entering elements (fast response) and `ease-in` for exiting elements. Standard transition time: `200ms`.

---

## 5. Accessibility (WCAG 2.1 AA)

AEGIS is an enterprise tool and must be strictly accessible, verified via `axe-core` in CI (Phase 18).

1. **Contrast:** The specific hex codes chosen (`#ffffff` on `#1a1a2e`) easily pass the 4.5:1 contrast ratio requirement.
2. **Color Independence:** Never use color alone to convey meaning.
   - Example: A blocked node isn't just red; it also has a `🛑` icon or a specific border dash pattern.
   - The Risk Gauge has explicit text labels ("LOW RISK", "BLOCKED") alongside the color zones.
3. **Keyboard Navigation:** 
   - Every interactive element (DAG nodes, table filters) must have a visible `:focus-visible` ring (use the `#00f0ff` cyan).
   - Entire dashboard must be navigable via `Tab`.
4. **Live Regions:**
   - The Block Alert Banner must use `aria-live="assertive"` so screen readers immediately announce when a threat is intercepted.
   - The Real-Time Audit log should use `aria-live="polite"` for new rows.

---

## 6. Implementation Specifications (Phases 17 & 18)

### 6.1 File Structure

**Phase 17 (Static UI & Design System):**
| File | Lines | Purpose |
|------|-------|---------|
| `dashboard/index.html` | ~80 | HTML shell, semantic structure |
| `dashboard/css/tokens.css` | ~80 | Design tokens (all custom properties) |
| `dashboard/css/layout.css` | ~100 | Grid system, responsive breakpoints |
| `dashboard/css/components.css` | ~150 | Card, badge, button, gauge, table |
| `dashboard/css/animations.css` | ~60 | Transitions, pulse, glow, slide-in |
| `dashboard/js/utils/constants.js` | ~40 | Enums, colors, thresholds |
| `dashboard/js/utils/formatters.js` | ~50 | Date/risk/status formatters |
| `dashboard/js/api.js` | ~60 | AEGIS API client (fetch wrapper) |

**Phase 18 (Interactive Components & Real-time):**
| File | Lines | Purpose |
|------|-------|---------|
| `dashboard/js/app.js` | ~80 | Application shell, init, routing |
| `dashboard/js/websocket.js` | ~70 | WebSocket client, reconnect logic |
| `dashboard/js/components/dag-viewer.js` | ~150 | D3.js force-directed graph |
| `dashboard/js/components/risk-gauge.js` | ~100 | SVG animated gauge |
| `dashboard/js/components/stage-timeline.js` | ~80 | Pipeline stage visualization |
| `dashboard/js/components/audit-table.js` | ~90 | Sortable, filterable audit log |
| `dashboard/js/components/prover-panel.js` | ~70 | Semantic prover result cards |
| `dashboard/js/components/alert-banner.js` | ~60 | Animated block/drift alerts |
| `aegis/api/router_dashboard.py` | ~60 | WebSocket endpoint |
| `dashboard/tests/e2e/dashboard.spec.js` | ~120 | Playwright + axe-core tests |

### 6.2 Component JSDoc Standard
Every JS component must have a comprehensive JSDoc block to meet the engineering standard:
```javascript
/**
 * Renders an interactive force-directed DAG of the execution graph.
 * Nodes are colored by status (green=passed, red=blocked, yellow=review).
 * Click a node to see its verification details in a side panel.
 *
 * @param {HTMLElement} container - DOM element to render into
 * @param {Object} graphData - ExecutionGraph from session API
 * @param {Object} graphData.nodes - Array of GraphNode objects
 * @param {Object} graphData.edges - Array of GraphEdge objects
 * @returns {Object} D3 simulation instance for external control
 */
export function renderDAG(container, graphData) { ... }
```

### 6.3 Test Specifications & Gates

**Phase 17 Gate:**
- Dashboard loads in browser without JS errors. All sections visible. Dark theme applied. Responsive to 768px.

**Phase 18 Test Script (`dashboard/tests/e2e/dashboard.spec.js`):**
```
TESTS (Playwright + axe-core):
  ✓ Dashboard loads within 3 seconds
  ✓ Session card displays session ID and intent
  ✓ DAG viewer renders nodes for each tool
  ✓ Risk gauge displays current score
  ✓ Stage timeline shows all pipeline stages
  ✓ Audit table populates with records
  ✓ WebSocket receives and displays real-time events
  ✓ Block alert banner appears on BLOCK event
  ✓ WCAG scan: 0 violations (axe-core) — every E2E flow
  ✓ All interactive elements have unique IDs
  ✓ All images have alt text
  ✓ Color contrast ratio ≥ 4.5:1
  ✓ Keyboard navigation works for all controls
```

**Phase 18 Gate:**
`npx playwright test dashboard/tests/e2e/ && echo "All WCAG scans passed"` → PASS
