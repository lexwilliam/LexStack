#!/usr/bin/env python3
"""
Design Atlas — Interactive HTML Mind-Map & Screenshot Atlas Generator
---------------------------------------------------------------------
Builds a self-contained, studio-grade interactive HTML workbench from
atlas-data.json featuring:
  1. Flow Map      — Pan/zoom architectural canvas with modules, subflows, DAG layout, SVG edges, N-platform screen cards
  2. Screens       — Collapsible multi-platform screenshot gallery with Light/Dark capture toggle
  3. Design System — Token palette (Light/Dark), typography/spacing scale, shared component adoption matrix & drift ledger
  4. Reviews       — $impeccable critique & audit scores, P0-P3 issues, and suggested follow-up commands
  5. Inspector     — Slide-out detail drawer + fullscreen side-by-side comparison lightbox

Usage:
  python3 scripts/build_atlas.py --input atlas-data.json --output design-atlas.html
  python3 scripts/build_atlas.py --input atlas-data.json --output design-atlas.html --external-images
  python3 scripts/build_atlas.py --input atlas-data.json --drift-json drift-report.json --output design-atlas.html
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="__DEFAULT_THEME__">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>__PAGE_TITLE__</title>
<style>
  :root {
    --bg: #F5F5F2;
    --chrome: #FAFAF8;
    --surface: #FFFFFF;
    --surface-subtle: #F2F2EE;
    --surface-hover: #ECECE7;
    --border: #E3E3DC;
    --border-strong: #CBCBC2;
    --text: #161614;
    --text-secondary: #52524C;
    --text-tertiary: #686860;
    --accent: #1E4D8C;
    --accent-soft: #EBF2FA;
    --accent-border: #C4D9F2;
    --pass: #166534;
    --pass-soft: #ECFDF3;
    --fail: #B42318;
    --fail-soft: #FEF2F2;
    --warn: #9A5504;
    --warn-soft: #FEF7EC;
    --canvas-dot: #D7D7CE;
    --shadow-sm: 0 1px 2px rgba(22, 22, 20, 0.05);
    --shadow-md: 0 6px 20px rgba(22, 22, 20, 0.08);
    --shadow-drawer: -6px 0 24px rgba(22, 22, 20, 0.08);
    --radius-sm: 5px;
    --radius-md: 8px;
    --radius-lg: 10px;
    --font-sans: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", system-ui, sans-serif;
    --font-mono: ui-monospace, "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    color-scheme: light;
  }

  :root[data-theme="dark"] {
    --bg: #111110;
    --chrome: #161614;
    --surface: #1B1B19;
    --surface-subtle: #222220;
    --surface-hover: #292926;
    --border: #2C2C29;
    --border-strong: #3E3E39;
    --text: #F2F2EE;
    --text-secondary: #A6A69E;
    --text-tertiary: #8F8F86;
    --accent: #7BA7E8;
    --accent-soft: #1B283C;
    --accent-border: #2D4669;
    --pass: #6EE7B7;
    --pass-soft: #0F291E;
    --fail: #FCA5A5;
    --fail-soft: #2E1313;
    --warn: #FBBF24;
    --warn-soft: #2B1F0B;
    --canvas-dot: #292925;
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.24);
    --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.36);
    --shadow-drawer: -8px 0 28px rgba(0, 0, 0, 0.44);
    color-scheme: dark;
  }

  * { box-sizing: border-box; }
  ::selection { background: var(--accent-soft); color: var(--text); }

  html, body {
    margin: 0; padding: 0;
    font-family: var(--font-sans);
    font-size: 13px;
    line-height: 1.45;
    background: var(--bg);
    color: var(--text);
    caret-color: var(--accent);
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
  }

  ::-webkit-scrollbar { width: 8px; height: 8px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 4px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--text-tertiary); }

  button, input { font: inherit; color: inherit; }
  button:focus-visible, input:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 1px;
  }

  .tnum { font-variant-numeric: tabular-nums; }
  .mono { font-family: var(--font-mono); font-size: 11.5px; }
  .icon { width: 14px; height: 14px; display: inline-block; vertical-align: -2px; flex-shrink: 0; }
  .icon-sm { width: 12px; height: 12px; }

  .app {
    display: flex;
    flex-direction: column;
    height: 820px;
    min-height: 640px;
    overflow: hidden;
    background: var(--bg);
  }

  /* Primary Top Bar — 48px Studio Chrome */
  .topbar {
    background: var(--chrome);
    border-bottom: 1px solid var(--border);
    padding: 0 16px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-shrink: 0;
    z-index: 30;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .brand-mark {
    width: 22px;
    height: 22px;
    display: grid;
    place-items: center;
    color: var(--text);
    flex-shrink: 0;
  }
  .brand-title {
    font-size: 13.5px;
    font-weight: 650;
    letter-spacing: -0.015em;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .brand-sep {
    width: 1px;
    height: 16px;
    background: var(--border);
    flex-shrink: 0;
  }
  .brand-meta {
    font-size: 12px;
    color: var(--text-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    min-width: 0;
  }
  @media (max-width: 1280px) {
    .brand-sep, .brand-meta { display: none; }
  }

  /* Primary Navigation Tabs */
  .nav-tabs {
    display: flex;
    align-items: stretch;
    height: 100%;
    gap: 2px;
  }
  .nav-tab {
    position: relative;
    border: none;
    background: transparent;
    padding: 0 12px;
    font-size: 12.5px;
    font-weight: 550;
    color: var(--text-secondary);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    white-space: nowrap;
    transition: color 0.14s ease;
  }
  .nav-tab:hover { color: var(--text); }
  .nav-tab.active { color: var(--text); font-weight: 650; }
  .nav-tab.active::after {
    content: "";
    position: absolute;
    left: 10px;
    right: 10px;
    bottom: 0;
    height: 2px;
    background: var(--text);
    border-radius: 2px 2px 0 0;
  }
  .tab-count {
    font-size: 11px;
    color: var(--text-tertiary);
    font-variant-numeric: tabular-nums;
  }

  .topbar-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }
  .search-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }
  .search-wrap .icon {
    position: absolute;
    left: 9px;
    color: var(--text-tertiary);
    pointer-events: none;
  }
  .search-input {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    border-radius: var(--radius-sm);
    padding: 5px 28px 5px 28px;
    font-size: 12px;
    width: 216px;
    transition: border-color 0.14s ease, width 0.16s ease;
  }
  .search-input::placeholder { color: var(--text-tertiary); }
  .search-input:focus { border-color: var(--accent); outline: none; }
  .kbd-hint {
    position: absolute;
    right: 7px;
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--text-tertiary);
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 0 4px;
    line-height: 15px;
    pointer-events: none;
  }

  .icon-btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-secondary);
    height: 28px;
    padding: 0 9px;
    border-radius: var(--radius-sm);
    font-size: 12px;
    font-weight: 550;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: background 0.12s, color 0.12s, border-color 0.12s;
  }
  .icon-btn:hover { background: var(--surface-hover); color: var(--text); border-color: var(--border-strong); }
  .icon-btn.active { background: var(--accent-soft); color: var(--accent); border-color: var(--accent-border); }

  /* Secondary Filter & Telemetry Sub-bar — 38px */
  .subbar {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 0 16px;
    min-height: 38px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-shrink: 0;
    z-index: 25;
  }
  .subbar-left, .subbar-right {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    padding: 5px 0;
  }

  .filter-seg {
    display: inline-flex;
    align-items: center;
    gap: 2px;
  }
  .filter-btn {
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-secondary);
    padding: 3px 8px;
    border-radius: var(--radius-sm);
    font-size: 12px;
    font-weight: 550;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: background 0.12s, color 0.12s;
  }
  .filter-btn:hover { background: var(--surface-subtle); color: var(--text); }
  .filter-btn.active {
    background: var(--surface-subtle);
    border-color: var(--border-strong);
    color: var(--text);
    font-weight: 650;
  }

  .v-divider {
    width: 1px;
    height: 16px;
    background: var(--border);
    margin: 0 2px;
  }

  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
  }
  .dot-pass { background: var(--pass); }
  .dot-fail { background: var(--fail); }
  .dot-warn { background: var(--warn); }
  .dot-accent { background: var(--accent); }
  .dot-muted { background: var(--text-tertiary); }

  .telemetry {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    font-size: 11.5px;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }
  .telemetry-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .telemetry-item strong { color: var(--text); font-weight: 650; }

  /* Workspace */
  .workspace { position: relative; flex: 1; display: flex; overflow: hidden; }

  /* Architectural Flow Map Canvas */
  .canvas-wrap {
    position: relative;
    flex: 1;
    overflow: hidden;
    cursor: grab;
    background-color: var(--bg);
    background-image: radial-gradient(var(--canvas-dot) 1px, transparent 1px);
    background-size: 20px 20px;
  }
  .canvas-wrap.dragging { cursor: grabbing; }
  .stage { position: absolute; left: 0; top: 0; transform-origin: 0 0; will-change: transform; }
  #groupsLayer { position: absolute; left: 0; top: 0; pointer-events: none; }
  svg.edges-layer { position: absolute; left: 0; top: 0; overflow: visible; pointer-events: none; }

  .module-box {
    position: absolute;
    border-radius: var(--radius-lg);
    border: 1px solid var(--border);
    background: color-mix(in srgb, var(--surface) 58%, transparent);
  }
  .module-header {
    position: absolute;
    top: 14px;
    left: 18px;
    right: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 650;
    color: var(--text);
  }
  .module-title {
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }
  .module-count {
    font-size: 11px;
    font-weight: 550;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }

  .subflow-box {
    position: absolute;
    border-radius: var(--radius-md);
    border: 1px dashed var(--border-strong);
    background: color-mix(in srgb, var(--bg) 52%, transparent);
  }
  .subflow-label {
    position: absolute;
    top: 10px;
    left: 12px;
    font-size: 11px;
    font-weight: 600;
    color: var(--text-secondary);
    letter-spacing: 0.01em;
  }

  /* Screen Node Card — Crisp 1px Border, No Side-Bar Accent */
  .node-card {
    position: absolute;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 10px;
    cursor: pointer;
    box-shadow: var(--shadow-sm);
    transition: border-color 0.14s ease, box-shadow 0.14s ease, transform 0.14s ease;
    user-select: none;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .node-card:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-md);
  }
  .node-card.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px var(--accent-soft), var(--shadow-md);
  }
  .node-card.status-failed {
    border-color: color-mix(in srgb, var(--fail) 55%, var(--border));
  }
  .node-card.dimmed { opacity: 0.16; }

  .node-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
  }
  .node-title-row {
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
  }
  .node-title {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .node-route {
    font-family: var(--font-mono);
    font-size: 10.5px;
    color: var(--text-tertiary);
    margin-top: 1px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .meta-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 10.5px;
    font-weight: 600;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--text-secondary);
    white-space: nowrap;
  }
  .badge.fail { background: var(--fail-soft); color: var(--fail); border-color: color-mix(in srgb, var(--fail) 30%, transparent); }
  .badge.warn { background: var(--warn-soft); color: var(--warn); border-color: color-mix(in srgb, var(--warn) 30%, transparent); }
  .badge.pass { background: var(--pass-soft); color: var(--pass); border-color: color-mix(in srgb, var(--pass) 30%, transparent); }
  .badge.accent { background: var(--accent-soft); color: var(--accent); border-color: var(--accent-border); }

  .shots-grid {
    display: grid;
    gap: 5px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 5px;
  }
  .shots-grid.cols-1 { grid-template-columns: 1fr; }
  .shots-grid.cols-2 { grid-template-columns: 1fr 1fr; }
  .shots-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .shot-slot {
    position: relative;
    background: var(--bg);
    border-radius: 4px;
    overflow: hidden;
    height: 158px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .shots-grid.cols-1 .shot-slot { height: 170px; }
  .shot-slot img { width: 100%; height: 100%; object-fit: contain; display: block; }
  .shot-placeholder {
    font-size: 10.5px;
    color: var(--text-tertiary);
    text-align: center;
    padding: 8px;
  }
  .plat-tag {
    position: absolute;
    bottom: 4px;
    left: 4px;
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 650;
    padding: 1px 5px;
    border-radius: 3px;
    background: rgba(22, 22, 20, 0.82);
    color: #F2F2EE;
    letter-spacing: 0.03em;
  }
  .plat-tag.fail { background: var(--fail); color: #fff; }

  .node-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 10.5px;
    color: var(--text-tertiary);
    padding-top: 2px;
    border-top: 1px solid var(--border);
  }

  /* Flow Edges */
  .edge-path { fill: none; stroke-width: 1.6; pointer-events: visibleStroke; cursor: pointer; }
  .edge-path.passed { stroke: var(--border-strong); }
  .edge-path.failed { stroke: var(--fail); stroke-dasharray: 4 3; }
  .edge-path.cross { opacity: 0.35; stroke-dasharray: 4 4; }
  .edge-path.highlighted { stroke: var(--accent) !important; opacity: 1 !important; stroke-width: 2.4; }
  .edge-path.failed.highlighted { stroke: var(--fail) !important; }
  .edge-label-bg { fill: var(--surface); stroke: var(--border); stroke-width: 1; rx: 4; }
  .edge-label-text { font-size: 9.5px; font-weight: 550; fill: var(--text-secondary); }

  /* Floating Canvas Controls */
  .canvas-controls {
    position: absolute;
    bottom: 14px;
    left: 14px;
    z-index: 15;
    display: flex;
    align-items: center;
    gap: 2px;
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 3px;
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-md);
  }
  .canvas-controls button {
    border: none;
    background: transparent;
    color: var(--text-secondary);
    height: 26px;
    min-width: 26px;
    padding: 0 7px;
    border-radius: var(--radius-sm);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
  }
  .canvas-controls button:hover { background: var(--surface-subtle); color: var(--text); }
  .canvas-controls button.toggled { background: var(--accent-soft); color: var(--accent); }
  .zoom-level {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--text-secondary);
    padding: 0 6px;
    min-width: 42px;
    text-align: center;
  }

  /* Scrollable Workbench Views */
  .page-wrap { display: none; flex: 1; overflow-y: auto; padding: 20px 24px 56px; }
  .page-wrap.active { display: block; }
  .page-inner { max-width: 1320px; margin: 0 auto; }

  /* Architectural Hairline Summary Strip (No Hero-Metric Cards) */
  .summary-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: stretch;
    border-top: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
    margin-bottom: 24px;
    background: var(--surface);
    border-radius: var(--radius-md);
    border: 1px solid var(--border);
    overflow: hidden;
  }
  .summary-cell {
    flex: 1 1 180px;
    padding: 12px 16px;
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .summary-cell:last-child { border-right: none; }
  .summary-k { font-size: 11px; font-weight: 600; color: var(--text-secondary); }
  .summary-v { font-size: 18px; font-weight: 700; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
  .summary-note { font-size: 11.5px; color: var(--text-tertiary); }

  /* Sections */
  .section-block { margin-bottom: 28px; }
  .section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 10px;
    padding-bottom: 6px;
    border-bottom: 1px solid var(--border);
  }
  .section-head h2 {
    margin: 0;
    font-size: 14px;
    font-weight: 650;
    letter-spacing: -0.01em;
  }
  .section-head .section-sub {
    font-size: 12px;
    color: var(--text-secondary);
  }

  /* Gallery */
  .jump-bar { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px; }
  .jump-btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-secondary);
    border-radius: var(--radius-sm);
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 550;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .jump-btn:hover { border-color: var(--border-strong); color: var(--text); }

  .gallery-section { margin-bottom: 20px; }
  .gallery-header {
    width: 100%;
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    background: var(--chrome);
    padding: 8px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    font-size: 12.5px;
    font-weight: 650;
    color: var(--text);
  }
  .gallery-header:hover { background: var(--surface-hover); }
  .gallery-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 12px;
    padding-top: 12px;
  }
  .gallery-section.collapsed .gallery-grid { display: none; }
  .gallery-card {
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 10px;
    background: var(--surface);
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 8px;
    transition: border-color 0.14s ease, box-shadow 0.14s ease;
  }
  .gallery-card:hover { border-color: var(--border-strong); box-shadow: var(--shadow-md); }
  .gallery-card.status-failed { border-color: color-mix(in srgb, var(--fail) 50%, var(--border)); }
  .gallery-thumb { height: 214px; }
  .inline-callout {
    font-size: 11.5px;
    line-height: 1.4;
    padding: 6px 8px;
    border-radius: var(--radius-sm);
    background: var(--warn-soft);
    color: var(--warn);
    border: 1px solid color-mix(in srgb, var(--warn) 25%, transparent);
  }

  /* Tokens & Tables */
  .swatch-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
    gap: 10px;
  }
  .swatch-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
  }
  .swatch-chip-pair {
    display: flex;
    border-radius: 5px;
    overflow: hidden;
    border: 1px solid var(--border);
    flex-shrink: 0;
  }
  .swatch-chip { width: 26px; height: 34px; }
  .swatch-meta { min-width: 0; }
  .swatch-name { font-family: var(--font-mono); font-size: 11.5px; font-weight: 600; color: var(--text); }
  .swatch-hex { font-family: var(--font-mono); font-size: 10.5px; color: var(--text-tertiary); margin-top: 1px; }
  .swatch-role { font-size: 11px; color: var(--text-secondary); margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  .table-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    overflow-x: auto;
  }
  .data-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  .data-table th {
    text-align: left;
    font-size: 11px;
    font-weight: 600;
    color: var(--text-secondary);
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    background: var(--chrome);
    white-space: nowrap;
  }
  .data-table td {
    padding: 9px 12px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  .data-table tbody tr:last-child td { border-bottom: none; }
  .data-table tbody tr:hover td { background: var(--surface-subtle); }

  .token-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    margin-top: 10px;
    font-size: 12px;
    color: var(--text-secondary);
  }
  .token-code {
    font-family: var(--font-mono);
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 4px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
  }

  .link-btn {
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--accent);
    border-radius: 4px;
    padding: 2px 7px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    margin: 2px 4px 2px 0;
    display: inline-block;
  }
  .link-btn:hover { background: var(--accent-soft); border-color: var(--accent-border); }

  /* Reviews List */
  .review-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
    gap: 12px;
  }
  .review-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 14px 16px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 10px;
    transition: border-color 0.14s ease, box-shadow 0.14s ease;
  }
  .review-item:hover { border-color: var(--border-strong); box-shadow: var(--shadow-md); }
  .cmd-code {
    font-family: var(--font-mono);
    font-size: 11px;
    padding: 1px 6px;
    border-radius: 4px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    color: var(--accent);
  }

  /* Slide-out Inspector Drawer */
  .inspector {
    width: 460px;
    max-width: 94vw;
    background: var(--surface);
    border-left: 1px solid var(--border);
    box-shadow: var(--shadow-drawer);
    display: none;
    flex-direction: column;
    z-index: 28;
    overflow-y: auto;
  }
  .inspector.open { display: flex; }
  .inspector-head {
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    position: sticky;
    top: 0;
    background: var(--surface);
    z-index: 3;
  }
  .inspector-body {
    padding: 14px 16px 32px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .compare-box {
    display: grid;
    gap: 8px;
    background: var(--surface-subtle);
    padding: 8px;
    border-radius: var(--radius-md);
    border: 1px solid var(--border);
  }
  .compare-box.cols-1 { grid-template-columns: 1fr; }
  .compare-box.cols-2 { grid-template-columns: 1fr 1fr; }
  .compare-box.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .compare-pane { display: flex; flex-direction: column; gap: 4px; align-items: center; }
  .compare-pane img {
    width: 100%;
    max-height: 290px;
    object-fit: contain;
    border-radius: 5px;
    background: var(--bg);
    border: 1px solid var(--border);
    cursor: zoom-in;
  }
  .compare-cap { font-size: 11px; font-weight: 600; color: var(--text-secondary); }

  .ins-section {
    border-top: 1px solid var(--border);
    padding-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .ins-section-title {
    font-size: 11.5px;
    font-weight: 650;
    color: var(--text);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .ins-copy { font-size: 12.5px; color: var(--text-secondary); line-height: 1.5; max-width: 68ch; }
  .ins-callout {
    padding: 8px 10px;
    border-radius: var(--radius-sm);
    font-size: 12px;
    line-height: 1.48;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
  }
  .ins-callout.warn {
    background: var(--warn-soft);
    border-color: color-mix(in srgb, var(--warn) 30%, transparent);
    color: var(--text);
  }
  .ins-callout.fail {
    background: var(--fail-soft);
    border-color: color-mix(in srgb, var(--fail) 30%, transparent);
    color: var(--text);
  }
  .issue-row {
    padding: 8px 0;
    border-bottom: 1px solid var(--border);
  }
  .issue-row:last-child { border-bottom: none; padding-bottom: 0; }
  .issue-row:first-child { padding-top: 2px; }

  /* Fullscreen Lightbox */
  .lightbox {
    position: fixed;
    inset: 0;
    background: rgba(14, 14, 13, 0.92);
    z-index: 100;
    display: none;
    flex-direction: column;
    padding: 16px 20px;
  }
  .lightbox.open { display: flex; }
  .lightbox-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #F2F2EE;
    margin-bottom: 12px;
    font-size: 13px;
  }
  .lightbox-grid { flex: 1; display: grid; gap: 16px; overflow: hidden; }
  .lightbox-grid.cols-1 { grid-template-columns: 1fr; }
  .lightbox-grid.cols-2 { grid-template-columns: 1fr 1fr; }
  .lightbox-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .lightbox-pane {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: var(--radius-md);
    padding: 12px;
    overflow: hidden;
  }
  .lightbox-pane img { max-width: 100%; max-height: 84%; object-fit: contain; border-radius: 6px; }
  .lightbox-label { color: #D4D4CE; font-size: 12px; font-weight: 600; margin-bottom: 8px; }

  @media (max-width: 820px) {
    .topbar { height: auto; padding: 8px 12px; flex-wrap: wrap; gap: 8px; }
    .brand-sep, .brand-meta, .kbd-hint { display: none; }
    .search-input { width: 160px; }
    .nav-tabs { order: 3; width: 100%; overflow-x: auto; height: 34px; border-top: 1px solid var(--border); }
    .subbar { padding: 4px 12px; }
    .page-wrap { padding: 14px 12px 40px; }
    .review-list { grid-template-columns: 1fr; }
    .inspector { position: fixed; inset: auto 0 0 0; width: 100%; max-width: 100%; height: 78%; border: 1px solid var(--border); border-radius: 12px 12px 0 0; }
    .lightbox-grid { grid-template-columns: 1fr !important; overflow-y: auto; }
  }
</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
          <rect x="2.5" y="3" width="6" height="5.5" rx="1.2"/>
          <rect x="11.5" y="3" width="6" height="5.5" rx="1.2"/>
          <rect x="7" y="11.5" width="6" height="5.5" rx="1.2"/>
          <path d="M5.5 8.5v1.5h9V8.5M10 10v1.5"/>
        </svg>
      </div>
      <div class="brand-title" id="reportTitle">Design Atlas</div>
      <span class="brand-sep" aria-hidden="true"></span>
      <div class="brand-meta" id="reportSub"></div>
    </div>

    <nav class="nav-tabs" aria-label="Atlas Views">
      <button class="nav-tab active" id="tabMindMap" onclick="setView('mindmap')">Flow Map</button>
      <button class="nav-tab" id="tabGallery" onclick="setView('gallery')">Screens <span class="tab-count" id="cntScreens"></span></button>
      <button class="nav-tab" id="tabDesign" onclick="setView('design')">Design System <span class="tab-count" id="cntDrift"></span></button>
      <button class="nav-tab" id="tabReviews" onclick="setView('reviews')">Reviews <span class="tab-count" id="cntReviews"></span></button>
    </nav>

    <div class="topbar-right">
      <div class="search-wrap">
        <svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>
        <input class="search-input" id="searchInput" type="search" placeholder="Filter screens, tokens, findings..." oninput="onSearch(this.value)" />
        <span class="kbd-hint">/</span>
      </div>
      <button class="icon-btn" id="btnThemeToggle" onclick="toggleThemeMode()" title="Toggle Light / Dark appearance and captures"></button>
    </div>
  </header>

  <div class="subbar">
    <div class="subbar-left">
      <div class="filter-seg" id="groupChips"></div>
      <span class="v-divider" aria-hidden="true"></span>
      <div class="filter-seg" id="filterChips"></div>
      <button class="filter-btn" id="btnReset" onclick="resetFilters()" style="display:none;">Clear</button>
    </div>
    <div class="subbar-right">
      <div class="telemetry" id="statsBar"></div>
    </div>
  </div>

  <main class="workspace">
    <div class="canvas-wrap" id="canvasWrap">
      <div class="stage" id="stage">
        <div id="groupsLayer"></div>
        <svg class="edges-layer" id="edgesLayer"></svg>
        <div id="nodesLayer"></div>
      </div>
      <div class="canvas-controls" id="zoomControls">
        <button onclick="zoomBy(0.84)" title="Zoom out" aria-label="Zoom out">
          <svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M3.5 8h9"/></svg>
        </button>
        <span class="zoom-level" id="zoomPct">68%</span>
        <button onclick="zoomBy(1.18)" title="Zoom in" aria-label="Zoom in">
          <svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M8 3.5v9M3.5 8h9"/></svg>
        </button>
        <span class="v-divider"></span>
        <button onclick="fitView()" title="Fit map to viewport (0)">Fit</button>
        <button id="btnLabels" onclick="toggleLabels()" title="Toggle edge labels">Labels</button>
        <button id="btnCrossLinks" onclick="toggleCrossLinks()" title="Toggle cross-module links">Cross-links</button>
      </div>
    </div>

    <div class="page-wrap" id="galleryWrap"><div class="page-inner" id="galleryInner"></div></div>
    <div class="page-wrap" id="designWrap"><div class="page-inner" id="designInner"></div></div>
    <div class="page-wrap" id="reviewsWrap"><div class="page-inner" id="reviewsInner"></div></div>

    <aside class="inspector" id="inspector" aria-label="Screen inspector">
      <div class="inspector-head">
        <div style="min-width:0;">
          <div style="font-size:14px;font-weight:650;letter-spacing:-0.01em;" id="insTitle">Screen</div>
          <div style="font-size:11.5px;color:var(--text-secondary);margin-top:2px;" id="insMeta"></div>
        </div>
        <button class="icon-btn" onclick="closeInspector()" aria-label="Close inspector" title="Close (Esc)">
          <svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
        </button>
      </div>
      <div class="inspector-body" id="insBody"></div>
    </aside>
  </main>
</div>

<div class="lightbox" id="lightbox" onclick="if(event.target===this) closeLightbox()">
  <div class="lightbox-bar">
    <strong id="lbTitle">Screen Comparison</strong>
    <button class="icon-btn" onclick="closeLightbox()" style="background:rgba(255,255,255,0.08);border-color:rgba(255,255,255,0.16);color:#F2F2EE;">
      Close
      <svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>
    </button>
  </div>
  <div class="lightbox-grid" id="lbGrid"></div>
</div>

<script>
const ATLAS_DATA = __ATLAS_JSON__;

const ICONS = {
  sun: `<svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="8" cy="8" r="3"/><path d="M8 1.8v1.4M8 12.8v1.4M1.8 8h1.4M12.8 8h1.4M3.6 3.6l1 1M11.4 11.4l1 1M12.4 3.6l-1 1M4.6 11.4l-1 1"/></svg>`,
  moon: `<svg class="icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13.2 9.9A5.4 5.4 0 0 1 6.1 2.8a5.5 5.5 0 1 0 7.1 7.1z"/></svg>`,
  chevronRight: `<svg class="icon icon-sm" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5L10.5 8 6 12.5"/></svg>`,
  chevronDown: `<svg class="icon icon-sm" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6L8 10.5 12.5 6"/></svg>`,
  expand: `<svg class="icon icon-sm" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 2.5h4v4M6.5 13.5h-4v-4M13.5 2.5L9 7M2.5 13.5L7 9"/></svg>`
};

const MODULE_DOTS = ["#2557A7", "#0F766E", "#6D4AFF", "#B45309", "#BE185D", "#3F6212", "#0369A1", "#475569"];

function esc(v) {
  return String(v == null ? "" : v)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

const PLATFORMS = ATLAS_DATA.platforms || [];
const PLATFORM_MAP = Object.fromEntries(PLATFORMS.map(p => [p.id, p]));
const NODE_W = PLATFORMS.length >= 3 ? 336 : 276;
const NODE_H = 312;
const COL_GAP = NODE_W + 136;
const ROW_GAP = NODE_H + 54;

const GROUP_ORDER = [];
const GROUP_DOT = {};
const SUBFLOW_MAP = {};

(ATLAS_DATA.groups || []).forEach((g, idx) => {
  if (!GROUP_ORDER.includes(g.name)) GROUP_ORDER.push(g.name);
  GROUP_DOT[g.name] = g.accent || MODULE_DOTS[idx % MODULE_DOTS.length];
  SUBFLOW_MAP[g.name] = g.subflows || [];
});
(ATLAS_DATA.nodes || []).forEach(n => {
  const g = n.group || "General";
  if (!GROUP_ORDER.includes(g)) {
    GROUP_DOT[g] = MODULE_DOTS[GROUP_ORDER.length % MODULE_DOTS.length];
    GROUP_ORDER.push(g);
  }
});

const state = {
  viewMode: "mindmap",
  themeMode: ATLAS_DATA.defaultTheme === "dark" ? "dark" : "light",
  groupFilter: "All",
  quickFilter: "All",
  search: "",
  showLabels: true,
  showCrossLinks: false,
  selectedId: null,
  collapsedGroups: {},
  scale: 0.68,
  panX: 28,
  panY: 20,
  positions: {},
  moduleBoxes: [],
  subBoxes: []
};

function getSubflow(n) {
  if (n.subflow) return n.subflow;
  const rules = SUBFLOW_MAP[n.group] || [];
  for (const r of rules) {
    if ((r.ids || []).includes(n.id)) return r.name;
  }
  return "Core Flow";
}

function getNodePlatformEntries(n) {
  const pmap = n.platforms || {};
  const orderedIds = PLATFORMS.map(p => p.id).filter(id => pmap[id]);
  Object.keys(pmap).forEach(id => { if (!orderedIds.includes(id)) orderedIds.push(id); });
  return orderedIds.map(id => {
    const entry = pmap[id] || {};
    const meta = PLATFORM_MAP[id] || { id, label: id.toUpperCase(), short: id.toUpperCase().slice(0, 4) };
    const dark = state.themeMode === "dark";
    const img = (dark && entry.darkImg) ? entry.darkImg : (entry.lightImg || entry.darkImg || "");
    const isDark = !!(dark && entry.darkImg);
    return { id, meta, entry, img, isDark };
  });
}

function hasDarkCapture(n) {
  return Object.values(n.platforms || {}).some(p => p && p.darkImg);
}

function driftCount(n) {
  const direct = (n.driftFindings || []).length;
  const nonShared = Object.values(n.platforms || {}).reduce((acc, p) => acc + ((p && p.nonSharedComponents) ? p.nonSharedComponents.length : 0), 0);
  return direct || nonShared;
}

function highPriorityImpeccableCount(n) {
  const imp = n.impeccable;
  if (!imp || !imp.issues) return 0;
  return imp.issues.filter(i => i.severity === "P0" || i.severity === "P1").length;
}

function parityLabel(n) {
  const p = n.parity || "consistent";
  if (p === "significant") return n.diffCategory ? `Diff: ${n.diffCategory}` : "Parity Diff";
  if (p === "minor") return "Minor Diff";
  if (p === "single_platform") return "Single Platform";
  if (p === "missing") return "Missing Platform";
  return "Aligned";
}

function statusDotClass(status) {
  if (status === "failed") return "dot-fail";
  if (status === "warning") return "dot-warn";
  if (status === "untested") return "dot-muted";
  return "dot-pass";
}

function matchesFilter(n) {
  if (state.groupFilter !== "All" && (n.group || "General") !== state.groupFilter) return false;
  if (state.quickFilter === "Significant" && n.parity !== "significant") return false;
  if (state.quickFilter === "Drift" && driftCount(n) === 0) return false;
  if (state.quickFilter === "ImpeccableP01" && highPriorityImpeccableCount(n) === 0) return false;
  if (state.quickFilter === "Failures" && n.status !== "failed") return false;
  if (state.quickFilter === "DarkVerified" && !hasDarkCapture(n)) return false;
  if (state.search) {
    const q = state.search.toLowerCase();
    const platText = Object.entries(n.platforms || {}).map(([k, v]) =>
      [k, v.notes, ...(v.sourceFiles || []), ...(v.componentsUsed || []), ...(v.nonSharedComponents || [])].join(" ")
    ).join(" ");
    const driftText = (n.driftFindings || []).map(f => [f.rule, f.message, f.file, f.expectedComponent].join(" ")).join(" ");
    const revText = n.impeccable ? [
      n.impeccable.specificityVerdict,
      ...(n.impeccable.strengths || []),
      ...(n.impeccable.issues || []).map(i => [i.severity, i.title, i.why, i.fix, i.command].join(" "))
    ].join(" ") : "";
    const hay = [n.id, n.label, n.group, getSubflow(n), n.route, n.diffCategory, n.diffNotes, n.darkModeNotes, platText, driftText, revText].join(" ").toLowerCase();
    if (!hay.includes(q)) return false;
  }
  return true;
}

function computeLayout() {
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  const positions = {};
  const moduleBoxes = [];
  const subBoxes = [];

  const SUB_PAD_X = 20, SUB_PAD_TOP = 38, SUB_PAD_BOT = 20;
  const MOD_PAD_X = 28, MOD_PAD_TOP = 54, MOD_PAD_BOT = 28;
  const SUB_GAP_X = 72, SUB_GAP_Y = 56, MOD_GAP_Y = 76;
  const MAX_MOD_W = 3600;
  const MAX_PER_COL = 3;

  let modY = 40;
  GROUP_ORDER.forEach(group => {
    const gNodes = nodes.filter(n => (n.group || "General") === group);
    if (!gNodes.length) return;
    const subOrder = (SUBFLOW_MAP[group] || []).map(r => r.name);
    gNodes.forEach(n => { const s = getSubflow(n); if (!subOrder.includes(s)) subOrder.push(s); });

    const subLayouts = [];
    subOrder.forEach(subName => {
      const sNodes = gNodes.filter(n => getSubflow(n) === subName);
      if (!sNodes.length) return;
      const sIds = new Set(sNodes.map(n => n.id));
      const depth = {};
      sNodes.forEach(n => depth[n.id] = 0);
      for (let p = 0; p < sNodes.length; p++) {
        edges.forEach(e => {
          if (sIds.has(e.from) && sIds.has(e.to) && e.from !== e.to && depth[e.to] <= depth[e.from]) {
            depth[e.to] = Math.min(depth[e.from] + 1, 6);
          }
        });
      }
      let colCursor = 0, maxRows = 1, maxCol = 0;
      const localPos = {};
      [...new Set(sNodes.map(n => depth[n.id]))].sort((a, b) => a - b).forEach(d => {
        const list = sNodes.filter(n => depth[n.id] === d);
        const subCols = Math.ceil(list.length / MAX_PER_COL);
        maxRows = Math.max(maxRows, Math.min(list.length, MAX_PER_COL));
        list.forEach((n, idx) => {
          const sc = colCursor + Math.floor(idx / MAX_PER_COL);
          const row = idx % MAX_PER_COL;
          maxCol = Math.max(maxCol, sc);
          localPos[n.id] = { dx: sc * COL_GAP, dy: row * ROW_GAP };
        });
        colCursor += subCols;
      });
      subLayouts.push({
        name: subName, nodes: sNodes, localPos,
        boxW: maxCol * COL_GAP + NODE_W + SUB_PAD_X * 2,
        boxH: (maxRows - 1) * ROW_GAP + NODE_H + SUB_PAD_TOP + SUB_PAD_BOT
      });
    });

    let curX = MOD_PAD_X, curY = MOD_PAD_TOP, rowH = 0, modW = 0;
    subLayouts.forEach(sl => {
      if (curX > MOD_PAD_X && curX + sl.boxW > MAX_MOD_W) {
        curX = MOD_PAD_X;
        curY += rowH + SUB_GAP_Y;
        rowH = 0;
      }
      const sx = 40 + curX;
      const sy = modY + curY;
      sl.nodes.forEach(n => {
        positions[n.id] = { x: sx + SUB_PAD_X + sl.localPos[n.id].dx, y: sy + SUB_PAD_TOP + sl.localPos[n.id].dy };
      });
      subBoxes.push({ group, name: sl.name, x: sx, y: sy, w: sl.boxW, h: sl.boxH, count: sl.nodes.length });
      curX += sl.boxW + SUB_GAP_X;
      rowH = Math.max(rowH, sl.boxH);
      modW = Math.max(modW, sx - 40 + sl.boxW + MOD_PAD_X);
    });
    const modH = curY + rowH + MOD_PAD_BOT;
    const passed = gNodes.filter(n => n.status === "passed").length;
    moduleBoxes.push({ group, x: 40, y: modY, w: Math.max(modW, 500), h: modH, count: gNodes.length, passed });
    modY += modH + MOD_GAP_Y;
  });

  state.positions = positions;
  state.moduleBoxes = moduleBoxes;
  state.subBoxes = subBoxes;
}

function renderShots(n, isGallery) {
  const entries = getNodePlatformEntries(n);
  const cols = Math.min(Math.max(entries.length, 1), 3);
  const slotCls = isGallery ? "shot-slot gallery-thumb" : "shot-slot";
  if (!entries.length) {
    return `<div class="shots-grid cols-1"><div class="${slotCls}"><div class="shot-placeholder">No screenshots attached</div></div></div>`;
  }
  return `<div class="shots-grid cols-${cols}">` + entries.map(({ meta, entry, img, isDark }) => {
    const failed = entry.status === "failed";
    const label = `${esc(meta.short || meta.id)}${isDark ? " · D" : ""}${failed ? " FAIL" : ""}`;
    if (!img) {
      return `<div class="${slotCls}"><div class="shot-placeholder">${esc(meta.label)}</div><span class="plat-tag ${failed ? "fail" : ""}">${label}</span></div>`;
    }
    return `<div class="${slotCls}"><img loading="lazy" src="${esc(img)}" alt="${esc(meta.label + " " + n.label)}" /><span class="plat-tag ${failed ? "fail" : ""}">${label}</span></div>`;
  }).join("") + `</div>`;
}

function renderNodeSignals(n) {
  const items = [];
  if (n.parity === "significant") items.push(`<span class="badge warn">${esc(parityLabel(n))}</span>`);
  else if (n.parity === "missing") items.push(`<span class="badge fail">Missing Platform</span>`);
  else if (n.parity === "single_platform") items.push(`<span class="badge">Single Platform</span>`);

  const dc = driftCount(n);
  if (dc > 0) items.push(`<span class="badge warn">${dc} drift</span>`);

  if (n.impeccable && n.impeccable.critiqueScore != null) {
    const hi = highPriorityImpeccableCount(n);
    items.push(`<span class="badge ${hi ? "fail" : ""}">Score ${n.impeccable.critiqueScore}/${n.impeccable.critiqueMax || 40}${hi ? ` · ${hi} P0/P1` : ""}</span>`);
  }
  if (!items.length) {
    items.push(`<span class="badge pass">Aligned</span>`);
  }
  return `<div class="meta-strip">${items.join("")}</div>`;
}

function renderChrome() {
  document.getElementById("reportTitle").textContent = ATLAS_DATA.appName || "Design Atlas";
  const platNames = PLATFORMS.map(p => p.label || p.id).join(" / ");
  document.getElementById("reportSub").textContent = ATLAS_DATA.subtitle || platNames;

  const ns = ATLAS_DATA.nodes || [];
  const passed = ns.filter(n => n.status === "passed").length;
  const failed = ns.filter(n => n.status === "failed").length;
  const diffs = ns.filter(n => n.parity === "significant").length;
  const driftPages = ns.filter(n => driftCount(n) > 0).length;
  const totalDrift = ns.reduce((s, n) => s + driftCount(n), 0) + (ATLAS_DATA.unmappedDrift || []).length;
  const reviewed = ns.filter(n => n.impeccable).length;
  const p01 = ns.reduce((s, n) => s + highPriorityImpeccableCount(n), 0);

  document.getElementById("cntScreens").textContent = ns.length;
  document.getElementById("cntDrift").textContent = totalDrift ? totalDrift : "";
  document.getElementById("cntReviews").textContent = reviewed ? `${reviewed}/${ns.length}` : "";

  const isDark = state.themeMode === "dark";
  document.getElementById("btnThemeToggle").innerHTML = (isDark ? ICONS.sun : ICONS.moon) + `<span>${isDark ? "Light" : "Dark"}</span>`;

  document.getElementById("statsBar").innerHTML = `
    <span class="telemetry-item"><span class="dot dot-pass"></span><strong>${passed}/${ns.length}</strong> pass</span>
    ${failed ? `<span class="telemetry-item"><span class="dot dot-fail"></span><strong>${failed}</strong> fail</span>` : ""}
    ${diffs ? `<span class="telemetry-item"><span class="dot dot-warn"></span><strong>${diffs}</strong> parity</span>` : ""}
    <span class="telemetry-item"><span class="dot ${totalDrift ? "dot-warn" : "dot-pass"}"></span><strong>${totalDrift}</strong> drift</span>
    ${p01 ? `<span class="telemetry-item"><span class="dot dot-fail"></span><strong>${p01}</strong> P0/P1</span>` : ""}
  `;

  const groups = ["All", ...GROUP_ORDER];
  document.getElementById("groupChips").innerHTML = groups.map(g =>
    `<button class="filter-btn ${state.groupFilter === g ? "active" : ""}" onclick="setGroupFilter(${JSON.stringify(g).replace(/"/g, "&quot;")})">${g !== "All" ? `<span class="dot" style="background:${GROUP_DOT[g] || "#64748B"}"></span>` : ""}${esc(g)}</button>`
  ).join("");

  const qOpts = [
    ["All", "All issues", ""],
    ["Failures", `Failed (${failed})`, failed ? "dot-fail" : ""],
    ["Significant", `Parity (${diffs})`, diffs ? "dot-warn" : ""],
    ["Drift", `Drift (${driftPages})`, driftPages ? "dot-warn" : ""],
    ["ImpeccableP01", `P0/P1 (${ns.filter(n => highPriorityImpeccableCount(n) > 0).length})`, p01 ? "dot-fail" : ""]
  ];
  document.getElementById("filterChips").innerHTML = qOpts.map(([k, lbl, dotCls]) =>
    `<button class="filter-btn ${state.quickFilter === k ? "active" : ""}" onclick="setQuickFilter('${k}')">${dotCls ? `<span class="dot ${dotCls}"></span>` : ""}${esc(lbl)}</button>`
  ).join("");

  const hasFilter = state.groupFilter !== "All" || state.quickFilter !== "All" || !!state.search;
  document.getElementById("btnReset").style.display = hasFilter ? "inline-flex" : "none";
}

function renderMindMap() {
  const gLayer = document.getElementById("groupsLayer");
  const eLayer = document.getElementById("edgesLayer");
  const nLayer = document.getElementById("nodesLayer");

  let maxX = 1200, maxY = 1000;
  state.moduleBoxes.forEach(m => { maxX = Math.max(maxX, m.x + m.w + 120); maxY = Math.max(maxY, m.y + m.h + 120); });
  eLayer.setAttribute("width", maxX);
  eLayer.setAttribute("height", maxY);

  gLayer.innerHTML = state.moduleBoxes.map(m => {
    const dot = GROUP_DOT[m.group] || "#475569";
    return `<div class="module-box" style="left:${m.x}px;top:${m.y}px;width:${m.w}px;height:${m.h}px;">
      <div class="module-header">
        <span class="module-title"><span class="dot" style="width:7px;height:7px;background:${dot}"></span>${esc(m.group)}</span>
        <span class="module-count">${m.passed}/${m.count} passed</span>
      </div>
    </div>`;
  }).join("") + state.subBoxes.map(s =>
    `<div class="subflow-box" style="left:${s.x}px;top:${s.y}px;width:${s.w}px;height:${s.h}px;">
      <div class="subflow-label">${esc(s.name)} <span class="tnum" style="opacity:0.7">(${s.count})</span></div>
    </div>`
  ).join("");

  const subOf = Object.fromEntries((ATLAS_DATA.nodes || []).map(n => [n.id, (n.group || "General") + "::" + getSubflow(n)]));
  const edgeStroke = getComputedStyle(document.documentElement).getPropertyValue("--border-strong").trim() || "#999";
  const failStroke = getComputedStyle(document.documentElement).getPropertyValue("--fail").trim() || "#B42318";
  const accentStroke = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#1E4D8C";

  let svgHtml = `<defs>
    <marker id="arrPass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1.5 L9,5 L0,8.5 z" fill="${edgeStroke}"/></marker>
    <marker id="arrHi" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1.5 L9,5 L0,8.5 z" fill="${accentStroke}"/></marker>
    <marker id="arrFail" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1.5 L9,5 L0,8.5 z" fill="${failStroke}"/></marker>
  </defs>`;

  (ATLAS_DATA.edges || []).forEach(e => {
    const p1 = state.positions[e.from], p2 = state.positions[e.to];
    if (!p1 || !p2) return;
    const cross = subOf[e.from] !== subOf[e.to];
    if (cross && !state.showCrossLinks && state.selectedId !== e.from && state.selectedId !== e.to) return;
    let path;
    let lx, ly;
    if (p2.x >= p1.x + NODE_W - 8) {
      const x1 = p1.x + NODE_W, y1 = p1.y + NODE_H / 2;
      const x2 = p2.x, y2 = p2.y + NODE_H / 2;
      const cx = (x1 + x2) / 2;
      path = `M${x1},${y1} C${cx},${y1} ${cx},${y2} ${x2},${y2}`;
      lx = (x1 + x2) / 2; ly = (y1 + y2) / 2 - 8;
    } else if (p2.y >= p1.y + NODE_H - 8) {
      const x1 = p1.x + NODE_W / 2, y1 = p1.y + NODE_H;
      const x2 = p2.x + NODE_W / 2, y2 = p2.y;
      const cy = (y1 + y2) / 2;
      path = `M${x1},${y1} C${x1},${cy} ${x2},${cy} ${x2},${y2}`;
      lx = (x1 + x2) / 2; ly = (y1 + y2) / 2;
    } else {
      const x1 = p1.x + NODE_W / 2, y1 = p1.y + NODE_H;
      const x2 = p2.x + NODE_W / 2, y2 = p2.y + NODE_H;
      const cy = Math.max(y1, y2) + 64;
      path = `M${x1},${y1} C${x1},${cy} ${x2},${cy} ${x2},${y2}`;
      lx = (x1 + x2) / 2; ly = cy - 6;
    }
    const hi = state.selectedId && (state.selectedId === e.from || state.selectedId === e.to);
    const isFail = e.status === "failed";
    const cls = `edge-path ${isFail ? "failed" : "passed"} ${cross ? "cross" : ""} ${hi ? "highlighted" : ""}`;
    const marker = isFail ? "arrFail" : (hi ? "arrHi" : "arrPass");
    svgHtml += `<path class="${cls}" d="${path}" marker-end="url(#${marker})" />`;
    if (state.showLabels && e.scenario && !cross) {
      const text = e.scenario.length > 21 ? e.scenario.slice(0, 20) + "…" : e.scenario;
      const w = Math.min(122, text.length * 5.3 + 14);
      svgHtml += `<rect class="edge-label-bg" x="${lx - w / 2}" y="${ly - 11}" width="${w}" height="16"></rect>
                  <text class="edge-label-text" x="${lx}" y="${ly}" text-anchor="middle">${esc(text)}</text>`;
    }
  });
  eLayer.innerHTML = svgHtml;

  nLayer.innerHTML = (ATLAS_DATA.nodes || []).map(n => {
    const pos = state.positions[n.id];
    if (!pos) return "";
    const vis = matchesFilter(n);
    const plats = getNodePlatformEntries(n).map(p => p.meta.short || p.id).join(" · ");
    const cls = [
      "node-card",
      "status-" + (n.status || "passed"),
      state.selectedId === n.id ? "selected" : "",
      !vis ? "dimmed" : ""
    ].join(" ");
    return `<div class="${cls}" style="width:${NODE_W}px;left:${pos.x}px;top:${pos.y}px;" onclick="selectNode('${esc(n.id)}')">
      <div class="node-head">
        <div style="min-width:0;">
          <div class="node-title-row">
            <span class="dot ${statusDotClass(n.status)}"></span>
            <span class="node-title">${esc(n.label)}</span>
          </div>
          <div class="node-route">${esc(n.route || n.id)}</div>
        </div>
        <span class="mono" style="color:var(--text-tertiary);flex-shrink:0;">${esc(plats)}</span>
      </div>
      ${renderShots(n, false)}
      ${renderNodeSignals(n)}
    </div>`;
  }).join("");
}

function renderGallery() {
  const wrap = document.getElementById("galleryInner");
  const filtered = (ATLAS_DATA.nodes || []).filter(matchesFilter);

  let barHtml = `<div class="jump-bar">`;
  GROUP_ORDER.forEach(g => {
    const list = filtered.filter(n => (n.group || "General") === g);
    if (!list.length) return;
    const issues = list.filter(n => n.status === "failed" || n.parity === "significant" || driftCount(n) > 0).length;
    barHtml += `<button class="jump-btn" onclick="jumpToGalleryGroup(${JSON.stringify(g).replace(/"/g, "&quot;")})">
      <span class="dot" style="background:${GROUP_DOT[g] || "#64748B"}"></span>
      <span>${esc(g)}</span>
      <span class="tnum" style="color:var(--text-tertiary)">${list.length}</span>
      ${issues ? `<span class="badge warn" style="padding:0 5px;">${issues}</span>` : ""}
    </button>`;
  });
  barHtml += `</div>`;

  let bodyHtml = "";
  GROUP_ORDER.forEach(g => {
    const list = filtered.filter(n => (n.group || "General") === g);
    if (!list.length) return;
    const collapsed = !!state.collapsedGroups[g];
    const passed = list.filter(x => x.status === "passed").length;
    bodyHtml += `<section class="gallery-section ${collapsed ? "collapsed" : ""}" id="gal_${g.replace(/\W+/g, "_")}">
      <button class="gallery-header" onclick="toggleGalleryGroup(${JSON.stringify(g).replace(/"/g, "&quot;")})">
        <span style="display:inline-flex;align-items:center;gap:7px;">
          ${collapsed ? ICONS.chevronRight : ICONS.chevronDown}
          <span class="dot" style="background:${GROUP_DOT[g] || "#64748B"}"></span>
          ${esc(g)}
          <span class="tnum" style="color:var(--text-tertiary);font-weight:500;">${list.length} screens</span>
        </span>
        <span class="tnum" style="font-size:11.5px;color:var(--text-secondary);font-weight:550;">${passed}/${list.length} passed</span>
      </button>
      <div class="gallery-grid">
        ${list.map(n => `
          <div class="gallery-card status-${esc(n.status || "passed")}" onclick="selectNode('${esc(n.id)}')">
            <div class="node-head">
              <div style="min-width:0;">
                <div class="node-title-row">
                  <span class="dot ${statusDotClass(n.status)}"></span>
                  <span class="node-title">${esc(n.label)}</span>
                </div>
                <div class="node-route">${esc(getSubflow(n))} · ${esc(n.route || n.id)}</div>
              </div>
            </div>
            ${renderShots(n, true)}
            ${renderNodeSignals(n)}
            ${n.parity === "significant" && n.diffNotes ? `<div class="inline-callout">${esc(n.diffNotes)}</div>` : ""}
          </div>
        `).join("")}
      </div>
    </section>`;
  });

  wrap.innerHTML = barHtml + (bodyHtml || `<div class="ins-callout">No screens match the current filter. Clear filters to view all pages.</div>`);
}

function renderDesignSystem() {
  const wrap = document.getElementById("designInner");
  const ds = ATLAS_DATA.designSystem || {};
  const tokens = ds.tokens || {};
  const nodes = ATLAS_DATA.nodes || [];

  const allDrift = [];
  nodes.forEach(n => {
    (n.driftFindings || []).forEach(f => allDrift.push({ ...f, nodeId: n.id, nodeLabel: n.label }));
  });
  (ATLAS_DATA.unmappedDrift || []).forEach(f => allDrift.push({ ...f, nodeId: null, nodeLabel: "Repo-level" }));
  const filteredDrift = allDrift.filter(f => {
    if (!state.search) return true;
    const q = state.search.toLowerCase();
    return [f.nodeLabel, f.platform, f.severity, f.rule, f.message, f.file, f.expectedComponent].join(" ").toLowerCase().includes(q);
  });

  const components = ds.components || [];
  const totalBypassed = components.reduce((s, c) => s + (c.bypassedPages || []).length, 0);
  const p01Drift = allDrift.filter(d => d.severity === "P0" || d.severity === "P1").length;

  let html = `<div class="summary-strip">
    <div class="summary-cell">
      <span class="summary-k">System</span>
      <span class="summary-v" style="font-size:15px;">${esc(ds.name || "Design System")}${ds.version ? ` <span class="mono" style="color:var(--text-tertiary)">v${esc(ds.version)}</span>` : ""}</span>
      <span class="summary-note">${(ds.sourceDocs || []).map(esc).join(" · ") || "Extracted tokens & components"}</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Shared Components</span>
      <span class="summary-v">${components.length}</span>
      <span class="summary-note">${totalBypassed ? `${totalBypassed} page bypass(es)` : "Zero tracked bypasses"}</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Drift Findings</span>
      <span class="summary-v" style="color:${allDrift.length ? "var(--warn)" : "var(--pass)"}">${allDrift.length}</span>
      <span class="summary-note">${p01Drift} P0/P1 · ${allDrift.length - p01Drift} P2/P3</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Platforms</span>
      <span class="summary-v">${PLATFORMS.length}</span>
      <span class="summary-note">${PLATFORMS.map(p => esc(p.label || p.id)).join(", ")}</span>
    </div>
  </div>`;

  if (ds.summary) {
    html += `<div class="section-block"><div class="section-head"><h2>System Notes</h2></div><p class="ins-copy" style="margin:0;">${esc(ds.summary)}</p></div>`;
  }

  if ((tokens.colors || []).length) {
    html += `<div class="section-block"><div class="section-head"><h2>Color Tokens</h2><span class="section-sub">Light / Dark semantic pairs</span></div><div class="swatch-grid">` +
      tokens.colors.map(c => `<div class="swatch-row">
        <div class="swatch-chip-pair">
          <div class="swatch-chip" style="background:${esc(c.light)}" title="Light: ${esc(c.light)}"></div>
          ${c.dark ? `<div class="swatch-chip" style="background:${esc(c.dark)}" title="Dark: ${esc(c.dark)}"></div>` : ""}
        </div>
        <div class="swatch-meta">
          <div class="swatch-name">${esc(c.name)}</div>
          <div class="swatch-hex">${esc(c.light)}${c.dark ? " / " + esc(c.dark) : ""}</div>
          ${c.role ? `<div class="swatch-role">${esc(c.role)}</div>` : ""}
        </div>
      </div>`).join("") + `</div></div>`;
  }

  if ((tokens.typography || []).length || (tokens.spacing || []).length || (tokens.radius || []).length) {
    html += `<div class="section-block"><div class="section-head"><h2>Typography &amp; Scale</h2></div>`;
    if ((tokens.typography || []).length) {
      html += `<div class="table-wrap"><table class="data-table"><thead><tr><th>Role</th><th>Family</th><th>Size / Leading</th><th>Weight</th><th>Usage</th></tr></thead><tbody>` +
        tokens.typography.map(t => `<tr><td><strong>${esc(t.name)}</strong></td><td class="mono">${esc(t.family)}</td><td class="mono">${esc(t.size)}</td><td class="mono">${esc(t.weight)}</td><td style="color:var(--text-secondary)">${esc(t.usage || "")}</td></tr>`).join("") +
        `</tbody></table></div>`;
    }
    if ((tokens.spacing || []).length) {
      html += `<div class="token-line"><span>Spacing</span>${tokens.spacing.map(s => `<span class="token-code">${esc(s)}</span>`).join("")}</div>`;
    }
    if ((tokens.radius || []).length) {
      html += `<div class="token-line"><span>Radius</span>${tokens.radius.map(r => `<span class="token-code">${esc(r)}</span>`).join("")}</div>`;
    }
    html += `</div>`;
  }

  if (components.length) {
    html += `<div class="section-block"><div class="section-head"><h2>Shared Component Adoption</h2><span class="section-sub">Canonical primitives vs. bypassed pages</span></div>
      <div class="table-wrap"><table class="data-table"><thead><tr><th>Component</th><th>Kind</th><th>Implementations</th><th>Adopted</th><th>Bypassed Pages</th></tr></thead><tbody>` +
      components.map(c => {
        const impls = Object.entries(c.platforms || {}).map(([k, v]) => `<div><span class="mono" style="color:var(--text-tertiary)">${esc(k)}</span> <span class="mono">${esc(v)}</span></div>`).join("");
        const bypassed = (c.bypassedPages || []).length
          ? c.bypassedPages.map(pid => `<button class="link-btn" onclick="selectNode('${esc(pid)}')">${esc(pid)}</button>`).join("")
          : `<span class="badge pass">Compliant</span>`;
        return `<tr>
          <td><strong>${esc(c.name)}</strong>${c.notes ? `<div style="font-size:11.5px;color:var(--text-secondary);margin-top:2px;">${esc(c.notes)}</div>` : ""}</td>
          <td style="color:var(--text-secondary)">${esc(c.category || "Component")}</td>
          <td>${impls || "—"}</td>
          <td class="tnum"><strong>${c.adoptedPages != null ? c.adoptedPages : "—"}</strong></td>
          <td>${bypassed}</td>
        </tr>`;
      }).join("") + `</tbody></table></div></div>`;
  }

  html += `<div class="section-block"><div class="section-head"><h2>Drift Ledger</h2><span class="section-sub tnum">${filteredDrift.length} finding(s)</span></div>`;
  if (!filteredDrift.length) {
    html += `<div class="ins-callout">No drift findings recorded for the active filter.</div>`;
  } else {
    html += `<div class="table-wrap"><table class="data-table"><thead><tr><th>Sev</th><th>Page</th><th>Platform</th><th>Rule</th><th>Issue &amp; Expected Replacement</th><th>Location</th></tr></thead><tbody>` +
      filteredDrift.map(f => {
        const sevCls = (f.severity === "P0" || f.severity === "P1") ? "fail" : (f.severity === "P2" ? "warn" : "");
        return `<tr>
          <td><span class="badge ${sevCls}">${esc(f.severity || "P2")}</span></td>
          <td>${f.nodeId ? `<button class="link-btn" onclick="selectNode('${esc(f.nodeId)}')">${esc(f.nodeLabel)}</button>` : esc(f.nodeLabel)}</td>
          <td class="mono">${esc(f.platform || "—")}</td>
          <td class="mono">${esc(f.rule || "")}</td>
          <td>${esc(f.message || "")}${f.expectedComponent ? `<div style="margin-top:3px;font-size:11.5px;color:var(--pass);">Use <span class="mono">${esc(f.expectedComponent)}</span></div>` : ""}</td>
          <td class="mono" style="color:var(--text-secondary)">${esc(f.file || "")}${f.line ? ":" + f.line : ""}</td>
        </tr>`;
      }).join("") + `</tbody></table></div>`;
  }
  html += `</div>`;

  wrap.innerHTML = html;
}

function renderReviews() {
  const wrap = document.getElementById("reviewsInner");
  const allNodes = (ATLAS_DATA.nodes || []).filter(matchesFilter);
  const reviewed = allNodes.filter(n => n.impeccable);

  const cScores = reviewed.filter(n => n.impeccable.critiqueScore != null);
  const aScores = reviewed.filter(n => n.impeccable.auditScore != null);
  const avgCritique = cScores.length
    ? Math.round(cScores.reduce((s, n) => s + (n.impeccable.critiqueScore / (n.impeccable.critiqueMax || 40)) * 100, 0) / cScores.length)
    : null;
  const avgAudit = aScores.length
    ? Math.round(aScores.reduce((s, n) => s + (n.impeccable.auditScore / (n.impeccable.auditMax || 20)) * 100, 0) / aScores.length)
    : null;

  const allIssues = reviewed.flatMap(n => (n.impeccable.issues || []).map(i => ({ ...i, nodeId: n.id, nodeLabel: n.label })));
  const p0 = allIssues.filter(i => i.severity === "P0").length;
  const p1 = allIssues.filter(i => i.severity === "P1").length;
  const p2 = allIssues.filter(i => i.severity === "P2").length;

  let html = `<div class="summary-strip">
    <div class="summary-cell">
      <span class="summary-k">Coverage</span>
      <span class="summary-v">${reviewed.length} / ${allNodes.length}</span>
      <span class="summary-note">Screens with $impeccable review</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Avg Critique</span>
      <span class="summary-v">${avgCritique != null ? avgCritique + "%" : "—"}</span>
      <span class="summary-note">Nielsen 10 heuristics</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Avg Audit</span>
      <span class="summary-v">${avgAudit != null ? avgAudit + "%" : "—"}</span>
      <span class="summary-note">A11y, Perf, Theming, Conformance</span>
    </div>
    <div class="summary-cell">
      <span class="summary-k">Priority Issues</span>
      <span class="summary-v" style="color:${(p0 + p1) ? "var(--fail)" : "var(--pass)"}">${allIssues.length}</span>
      <span class="summary-note">P0: ${p0} · P1: ${p1} · P2: ${p2}</span>
    </div>
  </div>`;

  if (!reviewed.length) {
    html += `<div class="ins-callout">No $impeccable reviews match the current filter.</div>`;
  } else {
    html += `<div class="review-list">` + reviewed.map(n => {
      const imp = n.impeccable;
      const issues = imp.issues || [];
      return `<div class="review-item" onclick="selectNode('${esc(n.id)}')">
        <div class="node-head">
          <div>
            <div class="node-title-row">
              <span class="dot ${statusDotClass(n.status)}"></span>
              <span style="font-size:13.5px;font-weight:650;">${esc(n.label)}</span>
            </div>
            <div class="node-route">${esc(n.group || "General")} · ${esc(getSubflow(n))}</div>
          </div>
          <span class="badge">${esc(imp.method || "review")}</span>
        </div>
        <div class="meta-strip">
          ${imp.critiqueScore != null ? `<span class="badge accent">Critique ${imp.critiqueScore}/${imp.critiqueMax || 40}</span>` : ""}
          ${imp.auditScore != null ? `<span class="badge">Audit ${imp.auditScore}/${imp.auditMax || 20}</span>` : ""}
        </div>
        ${imp.specificityVerdict ? `<div class="ins-copy">${esc(imp.specificityVerdict)}</div>` : ""}
        ${issues.length ? `<div>` + issues.slice(0, 3).map(i => {
          const sevCls = (i.severity === "P0" || i.severity === "P1") ? "fail" : "warn";
          return `<div class="issue-row">
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:3px;">
              <span class="badge ${sevCls}">${esc(i.severity || "P2")}</span>
              <strong style="font-size:12.5px;">${esc(i.title)}</strong>
              ${i.command ? `<span class="cmd-code">${esc(i.command)}</span>` : ""}
            </div>
            <div style="font-size:12px;color:var(--text-secondary);">${esc(i.fix || i.why || "")}</div>
          </div>`;
        }).join("") + `</div>` : `<div style="font-size:12px;color:var(--pass);font-weight:600;">No priority issues flagged.</div>`}
      </div>`;
    }).join("") + `</div>`;
  }
  wrap.innerHTML = html;
}

function selectNode(id) {
  state.selectedId = id;
  const n = (ATLAS_DATA.nodes || []).find(x => x.id === id);
  if (!n) return;
  document.getElementById("inspector").classList.add("open");
  document.getElementById("insTitle").textContent = n.label;
  document.getElementById("insMeta").textContent = `${n.group || "General"} · ${getSubflow(n)} · ${n.route || n.id}`;

  const entries = getNodePlatformEntries(n);
  const cols = Math.min(Math.max(entries.length, 1), 3);
  let body = renderNodeSignals(n);

  body += `<div class="compare-box cols-${cols}" onclick="openLightbox('${esc(n.id)}')" title="Click to open side-by-side lightbox">`;
  entries.forEach(({ meta, entry, img, isDark }) => {
    body += `<div class="compare-pane">
      <div class="compare-cap">${esc(meta.short || meta.id)} · ${isDark ? "Dark" : "Light"}</div>
      ${img ? `<img src="${esc(img)}" alt="${esc(meta.label)}" />` : `<div class="shot-placeholder">No capture</div>`}
    </div>`;
  });
  body += `</div>`;

  if (n.diffNotes) {
    body += `<div class="ins-section">
      <div class="ins-section-title"><span>Cross-Platform Parity</span><span class="badge ${n.parity === "significant" ? "warn" : ""}">${esc(parityLabel(n))}</span></div>
      <div class="ins-callout ${n.parity === "significant" ? "warn" : ""}">${esc(n.diffNotes)}</div>
    </div>`;
  }

  if (n.darkModeNotes) {
    body += `<div class="ins-section">
      <div class="ins-section-title"><span>Dark Mode QA</span><span class="badge">${esc(n.darkModeStatus || "verified")}</span></div>
      <div class="ins-copy">${esc(n.darkModeNotes)}</div>
    </div>`;
  }

  entries.forEach(({ meta, entry }) => {
    const used = (entry.componentsUsed || []).map(c => `<span class="token-code">${esc(c)}</span>`).join(" ");
    const nonShared = (entry.nonSharedComponents || []).map(c => `<span class="badge warn">${esc(c)}</span>`).join(" ");
    const files = (entry.sourceFiles || []).map(f => `<div class="mono" style="color:var(--text-tertiary)">${esc(f)}</div>`).join("");
    if (entry.notes || used || nonShared || files) {
      body += `<div class="ins-section">
        <div class="ins-section-title"><span>${esc(meta.label)}</span><span class="badge ${entry.status === "failed" ? "fail" : (entry.status === "warning" ? "warn" : "pass")}">${esc(entry.status || "passed")}</span></div>
        ${entry.notes ? `<div class="ins-copy">${esc(entry.notes)}</div>` : ""}
        ${used ? `<div class="token-line" style="margin-top:2px;"><span>Shared</span>${used}</div>` : ""}
        ${nonShared ? `<div class="token-line" style="margin-top:2px;"><span>Non-shared</span>${nonShared}</div>` : ""}
        ${files ? `<div style="margin-top:2px;">${files}</div>` : ""}
      </div>`;
    }
  });

  if ((n.driftFindings || []).length) {
    body += `<div class="ins-section">
      <div class="ins-section-title"><span>Component &amp; Token Drift</span><span class="badge warn tnum">${n.driftFindings.length}</span></div>` +
      n.driftFindings.map(f => {
        const sevCls = (f.severity === "P0" || f.severity === "P1") ? "fail" : "warn";
        return `<div class="issue-row">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <span class="badge ${sevCls}">${esc(f.severity || "P2")}</span>
            <span class="mono" style="font-weight:600;">${esc(f.rule)}</span>
            <span class="mono" style="color:var(--text-tertiary)">${esc(f.platform || "")}</span>
          </div>
          <div class="ins-copy" style="margin-top:3px;">${esc(f.message)}</div>
          ${f.expectedComponent ? `<div style="font-size:11.5px;color:var(--pass);margin-top:2px;">Use <span class="mono">${esc(f.expectedComponent)}</span></div>` : ""}
          ${f.file ? `<div class="mono" style="color:var(--text-tertiary);margin-top:2px;">${esc(f.file)}${f.line ? ":" + f.line : ""}</div>` : ""}
        </div>`;
      }).join("") + `</div>`;
  }

  if (n.impeccable) {
    const imp = n.impeccable;
    body += `<div class="ins-section">
      <div class="ins-section-title">
        <span>$impeccable Review</span>
        <span class="meta-strip">
          ${imp.critiqueScore != null ? `<span class="badge accent">${imp.critiqueScore}/${imp.critiqueMax || 40}</span>` : ""}
          ${imp.auditScore != null ? `<span class="badge">${imp.auditScore}/${imp.auditMax || 20}</span>` : ""}
        </span>
      </div>
      ${imp.specificityVerdict ? `<div class="ins-copy">${esc(imp.specificityVerdict)}</div>` : ""}
      ${(imp.strengths || []).length ? `<div class="ins-copy"><strong>Strengths:</strong><ul style="margin:4px 0 0 18px;padding:0;">${imp.strengths.map(s => `<li>${esc(s)}</li>`).join("")}</ul></div>` : ""}
      ${(imp.issues || []).map(i => {
        const sevCls = (i.severity === "P0" || i.severity === "P1") ? "fail" : "warn";
        return `<div class="issue-row">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <span class="badge ${sevCls}">${esc(i.severity || "P2")}</span>
            <strong>${esc(i.title)}</strong>
            ${i.command ? `<span class="cmd-code">${esc(i.command)}</span>` : ""}
          </div>
          ${i.why ? `<div class="ins-copy" style="margin-top:3px;">${esc(i.why)}</div>` : ""}
          ${i.fix ? `<div style="font-size:12px;color:var(--text);margin-top:3px;"><strong>Fix:</strong> ${esc(i.fix)}</div>` : ""}
        </div>`;
      }).join("")}
      ${(imp.personaRedFlags || []).length ? `<div class="ins-callout warn" style="margin-top:4px;"><strong>Persona Red Flags</strong><ul style="margin:4px 0 0 18px;padding:0;">${imp.personaRedFlags.map(r => `<li>${esc(r)}</li>`).join("")}</ul></div>` : ""}
    </div>`;
  }

  document.getElementById("insBody").innerHTML = body;
  if (state.viewMode === "mindmap") renderMindMap();
}

function closeInspector() {
  state.selectedId = null;
  document.getElementById("inspector").classList.remove("open");
  if (state.viewMode === "mindmap") renderMindMap();
}

function openLightbox(id) {
  const n = (ATLAS_DATA.nodes || []).find(x => x.id === id);
  if (!n) return;
  const entries = getNodePlatformEntries(n).filter(e => e.img);
  if (!entries.length) return;
  const cols = Math.min(entries.length, 3);
  document.getElementById("lbTitle").textContent = `${n.label} — ${parityLabel(n)} · ${state.themeMode === "dark" ? "Dark Mode" : "Light Mode"}`;
  const grid = document.getElementById("lbGrid");
  grid.className = "lightbox-grid cols-" + cols;
  grid.innerHTML = entries.map(({ meta, entry, img, isDark }) =>
    `<div class="lightbox-pane"><div class="lightbox-label">${esc(meta.label)} · ${isDark ? "Dark" : "Light"} (${esc(entry.status || n.status || "passed")})</div><img src="${esc(img)}" /></div>`
  ).join("");
  document.getElementById("lightbox").classList.add("open");
}
function closeLightbox() { document.getElementById("lightbox").classList.remove("open"); }

function applyTransform() {
  document.getElementById("stage").style.transform = `translate(${state.panX}px, ${state.panY}px) scale(${state.scale})`;
  document.getElementById("zoomPct").textContent = Math.round(state.scale * 100) + "%";
}
function zoomBy(f) {
  state.scale = Math.min(1.6, Math.max(0.18, state.scale * f));
  applyTransform();
}
function fitView() {
  const wrap = document.getElementById("canvasWrap");
  const w = wrap.clientWidth || 1200, h = wrap.clientHeight || 680;
  const targets = (ATLAS_DATA.nodes || []).filter(matchesFilter).map(n => state.positions[n.id]).filter(Boolean);
  if (!targets.length) return;
  const minX = Math.min(...targets.map(p => p.x)) - 80;
  const minY = Math.min(...targets.map(p => p.y)) - 96;
  const maxX = Math.max(...targets.map(p => p.x + NODE_W)) + 80;
  const maxY = Math.max(...targets.map(p => p.y + NODE_H)) + 80;
  const sc = Math.min(w / (maxX - minX), h / (maxY - minY), 0.92);
  state.scale = Math.max(0.18, sc);
  state.panX = (w - (maxX - minX) * state.scale) / 2 - minX * state.scale;
  state.panY = (h - (maxY - minY) * state.scale) / 2 - minY * state.scale;
  applyTransform();
}

function setThemeMode(mode) {
  state.themeMode = mode;
  document.documentElement.setAttribute("data-theme", mode);
  refresh();
  if (state.selectedId) selectNode(state.selectedId);
}
function toggleThemeMode() {
  setThemeMode(state.themeMode === "dark" ? "light" : "dark");
}

function setView(m) {
  state.viewMode = m;
  document.getElementById("tabMindMap").classList.toggle("active", m === "mindmap");
  document.getElementById("tabGallery").classList.toggle("active", m === "gallery");
  document.getElementById("tabDesign").classList.toggle("active", m === "design");
  document.getElementById("tabReviews").classList.toggle("active", m === "reviews");
  document.getElementById("canvasWrap").style.display = m === "mindmap" ? "block" : "none";
  document.getElementById("galleryWrap").classList.toggle("active", m === "gallery");
  document.getElementById("designWrap").classList.toggle("active", m === "design");
  document.getElementById("reviewsWrap").classList.toggle("active", m === "reviews");
  refresh();
}

function setGroupFilter(g) { state.groupFilter = g; refresh(); }
function setQuickFilter(k) { state.quickFilter = k; refresh(); }
function onSearch(v) { state.search = v.trim(); refresh(); }
function toggleLabels() {
  state.showLabels = !state.showLabels;
  document.getElementById("btnLabels").classList.toggle("toggled", state.showLabels);
  if (state.viewMode === "mindmap") renderMindMap();
}
function toggleCrossLinks() {
  state.showCrossLinks = !state.showCrossLinks;
  document.getElementById("btnCrossLinks").classList.toggle("toggled", state.showCrossLinks);
  if (state.viewMode === "mindmap") renderMindMap();
}
function toggleGalleryGroup(g) { state.collapsedGroups[g] = !state.collapsedGroups[g]; renderGallery(); }
function jumpToGalleryGroup(g) {
  state.collapsedGroups[g] = false;
  renderGallery();
  const el = document.getElementById("gal_" + g.replace(/\W+/g, "_"));
  if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
}
function resetFilters() {
  state.groupFilter = "All";
  state.quickFilter = "All";
  state.search = "";
  document.getElementById("searchInput").value = "";
  refresh();
  if (state.viewMode === "mindmap") fitView();
}
function refresh() {
  renderChrome();
  if (state.viewMode === "mindmap") renderMindMap();
  else if (state.viewMode === "gallery") renderGallery();
  else if (state.viewMode === "design") renderDesignSystem();
  else if (state.viewMode === "reviews") renderReviews();
}

(function initInteractions() {
  const wrap = document.getElementById("canvasWrap");
  let dragging = false, sx = 0, sy = 0;
  wrap.addEventListener("pointerdown", e => {
    if (e.target.closest(".node-card") || e.target.closest(".canvas-controls")) return;
    dragging = true; sx = e.clientX - state.panX; sy = e.clientY - state.panY;
    wrap.classList.add("dragging");
  });
  window.addEventListener("pointermove", e => {
    if (!dragging) return;
    state.panX = e.clientX - sx; state.panY = e.clientY - sy; applyTransform();
  });
  window.addEventListener("pointerup", () => { dragging = false; wrap.classList.remove("dragging"); });
  wrap.addEventListener("wheel", e => {
    if (e.target.closest(".inspector")) return;
    e.preventDefault();
    if (e.ctrlKey) {
      const factor = e.deltaY < 0 ? 1.06 : 0.94;
      const rect = wrap.getBoundingClientRect();
      const mx = e.clientX - rect.left, my = e.clientY - rect.top;
      const prev = state.scale;
      state.scale = Math.min(1.6, Math.max(0.18, state.scale * factor));
      state.panX = mx - (mx - state.panX) * (state.scale / prev);
      state.panY = my - (my - state.panY) * (state.scale / prev);
    } else {
      state.panX -= e.deltaX;
      state.panY -= e.deltaY;
    }
    applyTransform();
  }, { passive: false });

  window.addEventListener("keydown", e => {
    if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") {
      if (e.key === "Escape") e.target.blur();
      return;
    }
    if (e.key === "/") { e.preventDefault(); document.getElementById("searchInput").focus(); }
    else if (e.key === "Escape") {
      if (document.getElementById("lightbox").classList.contains("open")) closeLightbox();
      else if (state.selectedId) closeInspector();
    }
    else if (e.key === "1") setView("mindmap");
    else if (e.key === "2") setView("gallery");
    else if (e.key === "3") setView("design");
    else if (e.key === "4") setView("reviews");
    else if (e.key === "0" && state.viewMode === "mindmap") fitView();
  });
})();

function syncViewportHeight() {
  try {
    if (window.self === window.top && window.innerHeight >= 480) {
      document.querySelector(".app").style.height = window.innerHeight + "px";
    }
  } catch (_) {}
}
syncViewportHeight();
window.addEventListener("resize", syncViewportHeight);

document.getElementById("btnLabels").classList.toggle("toggled", state.showLabels);
computeLayout();
if (window.innerWidth <= 820) setView("gallery");
setThemeMode(state.themeMode);
if (state.viewMode === "mindmap") fitView();
</script>
</body>
</html>
"""


def encode_image(img_ref: str, base_dir: Path, external_dir: Path | None, max_px: int, quality: int) -> str:
    if not img_ref or img_ref.startswith(("data:", "http://", "https://")):
        return img_ref
    p = Path(img_ref)
    if not p.is_absolute():
        p = (base_dir / p).resolve()
    if not p.is_file():
        return img_ref

    if external_dir is not None:
        external_dir.mkdir(parents=True, exist_ok=True)
        dest_name = f"{abs(hash(str(p))) % 10**8}_{p.name}"
        dest = external_dir / dest_name
        if not dest.exists():
            shutil.copy2(p, dest)
        return f"{external_dir.name}/{dest_name}"

    if shutil.which("sips") and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".heic", ".tiff", ".bmp"):
        with tempfile.TemporaryDirectory(prefix="design-atlas-img-") as tmp:
            out_jpg = Path(tmp) / "shot.jpg"
            res = subprocess.run(
                ["sips", "-Z", str(max_px), "-s", "format", "jpeg", "-s", "formatOptions", str(quality), str(p), "--out", str(out_jpg)],
                capture_output=True, check=False,
            )
            if res.returncode == 0 and out_jpg.is_file():
                b64 = base64.b64encode(out_jpg.read_bytes()).decode("ascii")
                return f"data:image/jpeg;base64,{b64}"

    mime, _ = mimetypes.guess_type(str(p))
    mime = mime or "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def normalize_data(data: dict[str, Any], base_dir: Path, external_dir: Path | None, max_px: int, quality: int) -> dict[str, Any]:
    nodes = data.get("nodes", [])
    platforms = list(data.get("platforms", []))
    known_ids = {p["id"] for p in platforms}

    for n in nodes:
        pmap = n.setdefault("platforms", {})
        if not pmap and any(k in n for k in ("androidImg", "iosImg", "androidDarkImg", "iosDarkImg", "androidNotes", "iosNotes")):
            if n.get("androidImg") or n.get("androidDarkImg") or n.get("androidNotes"):
                pmap["android"] = {
                    "status": n.get("androidStatus", n.get("status", "passed")),
                    "lightImg": n.get("androidImg", ""),
                    "darkImg": n.get("androidDarkImg", ""),
                    "notes": n.get("androidNotes", ""),
                }
            if n.get("iosImg") or n.get("iosDarkImg") or n.get("iosNotes"):
                pmap["ios"] = {
                    "status": n.get("iosStatus", n.get("status", "passed")),
                    "lightImg": n.get("iosImg", ""),
                    "darkImg": n.get("iosDarkImg", ""),
                    "notes": n.get("iosNotes", ""),
                }
            if n.get("parity") in ("android_only", "ios_only"):
                n["parity"] = "single_platform"

        for pid, entry in pmap.items():
            if pid not in known_ids:
                known_ids.add(pid)
                platforms.append({
                    "id": pid,
                    "label": pid.upper() if len(pid) <= 3 else pid.replace("-", " ").title(),
                    "short": pid.upper()[:4],
                })
            if isinstance(entry, dict):
                if entry.get("lightImg"):
                    entry["lightImg"] = encode_image(entry["lightImg"], base_dir, external_dir, max_px, quality)
                if entry.get("darkImg"):
                    entry["darkImg"] = encode_image(entry["darkImg"], base_dir, external_dir, max_px, quality)

    data["platforms"] = platforms
    data.setdefault("generatedAt", datetime.now(timezone.utc).isoformat())
    return data


def merge_drift_report(data: dict[str, Any], drift_path: Path) -> None:
    drift = json.loads(drift_path.read_text(encoding="utf-8"))
    findings = drift.get("findings", [])
    if not findings:
        return

    file_to_node: dict[tuple[str, str], dict[str, Any]] = {}
    for n in data.get("nodes", []):
        for pid, pentry in (n.get("platforms") or {}).items():
            for sf in (pentry.get("sourceFiles") or []):
                file_to_node[(pid, sf.replace("\\", "/"))] = n

    unmapped = list(data.get("unmappedDrift", []))
    for f in findings:
        key = (f.get("platform", ""), str(f.get("file", "")).replace("\\", "/"))
        target_node = file_to_node.get(key)
        item = {
            "severity": f.get("severity", "P2"),
            "platform": f.get("platform", ""),
            "rule": f.get("rule", ""),
            "message": f.get("message", ""),
            "file": f.get("file", ""),
            "line": f.get("line", 0),
            "expectedComponent": f.get("expectedComponent", ""),
        }
        if target_node is not None:
            target_node.setdefault("driftFindings", []).append(item)
        else:
            unmapped.append(item)
    if unmapped:
        data["unmappedDrift"] = unmapped


def main() -> None:
    parser = argparse.ArgumentParser(description="Build interactive HTML Design Atlas from atlas-data.json.")
    parser.add_argument("--input", "-i", type=Path, required=True, help="Path to atlas-data.json")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output HTML file path")
    parser.add_argument("--drift-json", type=Path, default=None, help="Optional drift-report.json from audit_drift.py to merge")
    parser.add_argument("--external-images", action="store_true", help="Copy images into <output-stem>_shots/ instead of embedding base64")
    parser.add_argument("--max-px", type=int, default=960, help="Max image dimension when compressing embedded JPEGs (default: 960)")
    parser.add_argument("--quality", type=int, default=78, help="JPEG compression quality 1-100 (default: 78)")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(args.input.read_text(encoding="utf-8"))
    if args.drift_json and args.drift_json.is_file():
        merge_drift_report(data, args.drift_json)

    external_dir = (args.output.parent / f"{args.output.stem}_shots") if args.external_images else None
    data = normalize_data(data, args.input.parent, external_dir, args.max_px, args.quality)

    default_theme = "dark" if data.get("defaultTheme") == "dark" else "light"
    title = str(data.get("appName") or "Design Atlas").replace("<", "&lt;").replace(">", "&gt;")
    safe_json = json.dumps(data, ensure_ascii=True).replace("</", "<\\/")

    html = (
        HTML_TEMPLATE
        .replace("__DEFAULT_THEME__", default_theme)
        .replace("__PAGE_TITLE__", title)
        .replace("__ATLAS_JSON__", safe_json)
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    size_kb = args.output.stat().st_size / 1024.0
    print(f"Built Design Atlas HTML -> {args.output} ({size_kb:.1f} KB, {len(data.get('nodes', []))} pages, {len(data.get('edges', []))} edges)")


if __name__ == "__main__":
    main()
