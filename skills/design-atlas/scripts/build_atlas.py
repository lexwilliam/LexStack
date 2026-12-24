#!/usr/bin/env python3
"""
Design Atlas — Interactive HTML Mind-Map & Screenshot Atlas Generator
---------------------------------------------------------------------
Builds a self-contained interactive HTML report from atlas-data.json featuring:
  1. Interactive Pan/Zoom Flow Mind-Map (modules, subflows, DAG layout, SVG edges, N-platform cards)
  2. Filterable Multi-Platform Screenshots Gallery (Light & Dark mode toggle)
  3. Design System & Component Consistency / Drift Dashboard (tokens, shared catalog, drift ledger)
  4. $impeccable Reviews Dashboard (Critique / Audit scores, P0-P3 issues, suggested commands)
  5. Slide-out Screen Inspector & Fullscreen Side-by-Side Lightbox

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
    --bg: #F4F6FB;
    --surface: #FFFFFF;
    --surface-muted: #EFF3FA;
    --surface-subtle: #F8FAFD;
    --border: #DCE3F1;
    --border-strong: #C3CFE6;
    --text: #0F172A;
    --text-muted: #52627E;
    --primary: #1E3A8A;
    --primary-soft: #E8EEFF;
    --green: #0E7C47;
    --green-soft: #DCFCE7;
    --red: #B42318;
    --red-soft: #FEE4E2;
    --amber: #B45309;
    --amber-soft: #FEF3C7;
    --orange: #C2410C;
    --orange-soft: #FFEDD5;
    --purple: #6D28D9;
    --purple-soft: #F3E8FF;
    --cyan: #0E7490;
    --cyan-soft: #CFFAFE;
    --shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
    --dot: #CBD5E1;
  }
  :root[data-theme="dark"] {
    --bg: #0B0E14;
    --surface: #151B24;
    --surface-muted: #1D2532;
    --surface-subtle: #11161E;
    --border: #2B3547;
    --border-strong: #3E4C65;
    --text: #F8FAFC;
    --text-muted: #9AA9C2;
    --primary: #8DABDA;
    --primary-soft: #22305C;
    --green: #6EE7B7;
    --green-soft: #064E3B;
    --red: #FCA5A5;
    --red-soft: #450A0A;
    --amber: #FCD34D;
    --amber-soft: #422006;
    --orange: #FDBA74;
    --orange-soft: #431407;
    --purple: #D8B4FE;
    --purple-soft: #2E1065;
    --cyan: #67E8F9;
    --cyan-soft: #083344;
    --shadow: 0 12px 32px rgba(0, 0, 0, 0.48);
    --dot: #263142;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text);
    -webkit-font-smoothing: antialiased;
  }

  .app { display: flex; flex-direction: column; height: 820px; min-height: 680px; overflow: hidden; }
  .topbar {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 11px 18px;
    display: flex; flex-direction: column; gap: 9px;
    z-index: 30;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
  }
  .header-row {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .brand-badge {
    width: 36px; height: 36px; border-radius: 10px;
    background: linear-gradient(135deg, #1E3A8A, #4F46E5);
    color: #fff; font-weight: 800; font-size: 12px; letter-spacing: 0.03em;
    display: grid; place-items: center; flex-shrink: 0;
  }
  .brand-title { font-size: 15.5px; font-weight: 800; letter-spacing: -0.02em; }
  .brand-sub { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

  .stats { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .stat-pill {
    padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
    border: 1px solid var(--border); background: var(--surface-muted); color: var(--text);
    display: inline-flex; align-items: center; gap: 5px;
  }
  .stat-pill.pass { background: var(--green-soft); color: var(--green); border-color: color-mix(in srgb, var(--green) 35%, transparent); }
  .stat-pill.fail { background: var(--red-soft); color: var(--red); border-color: color-mix(in srgb, var(--red) 35%, transparent); }
  .stat-pill.diff { background: var(--orange-soft); color: var(--orange); border-color: color-mix(in srgb, var(--orange) 35%, transparent); }
  .stat-pill.drift { background: var(--amber-soft); color: var(--amber); border-color: color-mix(in srgb, var(--amber) 35%, transparent); }
  .stat-pill.review { background: var(--purple-soft); color: var(--purple); border-color: color-mix(in srgb, var(--purple) 35%, transparent); }
  .stat-pill.info { background: var(--primary-soft); color: var(--primary); border-color: color-mix(in srgb, var(--primary) 35%, transparent); }

  .controls-row { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
  .view-switch {
    display: inline-flex; background: var(--surface-muted); border: 1px solid var(--border);
    border-radius: 10px; padding: 3px; gap: 2px;
  }
  .view-btn {
    border: none; background: transparent; padding: 6px 11px; border-radius: 7px;
    font-size: 12px; font-weight: 700; color: var(--text-muted); cursor: pointer;
    transition: background 0.12s, color 0.12s;
  }
  .view-btn:hover { color: var(--text); }
  .view-btn.active { background: var(--primary); color: #fff; }
  :root[data-theme="dark"] .view-btn.active { color: #0F172A; }

  .search-input {
    border: 1px solid var(--border); background: var(--surface-muted); color: var(--text);
    border-radius: 9px; padding: 7px 11px; font-size: 12.5px; min-width: 210px; outline: none;
  }
  .search-input:focus { border-color: var(--primary); background: var(--surface); }

  .chip-group { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
  .chip {
    border: 1px solid var(--border); background: var(--surface); color: var(--text-muted);
    padding: 5px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; cursor: pointer;
  }
  .chip:hover { border-color: var(--border-strong); color: var(--text); }
  .chip.active { background: var(--primary); color: #fff; border-color: var(--primary); }
  :root[data-theme="dark"] .chip.active { color: #0F172A; }
  .chip.diff-chip.active { background: var(--orange); border-color: var(--orange); color: #fff; }
  .chip.drift-chip.active { background: var(--amber); border-color: var(--amber); color: #fff; }
  .chip.fail-chip.active { background: var(--red); border-color: var(--red); color: #fff; }
  .chip.review-chip.active { background: var(--purple); border-color: var(--purple); color: #fff; }

  .btn {
    border: 1px solid var(--border); background: var(--surface); color: var(--text);
    padding: 6px 10px; border-radius: 9px; font-size: 12px; font-weight: 700; cursor: pointer;
  }
  .btn:hover { border-color: var(--border-strong); }
  .btn.toggled { background: var(--primary-soft); color: var(--primary); border-color: var(--primary); }

  .workspace { position: relative; flex: 1; display: flex; overflow: hidden; }

  /* Mind-map Canvas */
  .canvas-wrap {
    position: relative; flex: 1; overflow: hidden; cursor: grab;
    background-image: radial-gradient(var(--dot) 1px, transparent 1px);
    background-size: 22px 22px;
  }
  .canvas-wrap.dragging { cursor: grabbing; }
  .stage { position: absolute; left: 0; top: 0; transform-origin: 0 0; will-change: transform; }
  #groupsLayer { position: absolute; left: 0; top: 0; pointer-events: none; }
  svg.edges-layer { position: absolute; left: 0; top: 0; overflow: visible; pointer-events: none; }

  .module-box {
    position: absolute; border-radius: 26px; border: 2px solid; box-shadow: 0 6px 22px rgba(15, 23, 42, 0.04);
  }
  .module-badge {
    position: absolute; top: 15px; left: 20px;
    padding: 5px 13px; border-radius: 999px; color: #fff;
    font-size: 12.5px; font-weight: 800; letter-spacing: 0.01em;
    display: inline-flex; align-items: center; gap: 8px;
  }
  .subflow-box {
    position: absolute; border-radius: 16px; border: 1.5px dashed;
    background: rgba(255, 255, 255, 0.68);
  }
  :root[data-theme="dark"] .subflow-box { background: rgba(21, 27, 36, 0.72); }
  .subflow-label {
    position: absolute; top: 10px; left: 14px;
    font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
    padding: 2px 8px; border-radius: 6px; background: var(--surface); border: 1px solid;
  }

  /* Screen Node Card */
  .node-card {
    position: absolute;
    background: var(--surface);
    border: 2px solid var(--border);
    border-radius: 15px;
    padding: 9px;
    cursor: pointer;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.08);
    transition: transform 0.12s ease, box-shadow 0.12s ease;
    user-select: none;
  }
  .node-card:hover { transform: translateY(-2px); box-shadow: 0 12px 26px rgba(15, 23, 42, 0.14); }
  .node-card.selected { border-color: var(--primary) !important; box-shadow: 0 0 0 4px color-mix(in srgb, var(--primary) 22%, transparent); }
  .node-card.status-passed { border-top: 4px solid var(--green); }
  .node-card.status-warning { border-top: 4px solid var(--amber); }
  .node-card.status-untested { border-top: 4px solid var(--text-muted); }
  .node-card.status-failed { border-color: var(--red); border-top: 4px solid var(--red); background: color-mix(in srgb, var(--red-soft) 35%, var(--surface)); }
  .node-card.parity-significant { border-color: var(--orange); }
  .node-card.dimmed { opacity: 0.14; }

  .node-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 6px; margin-bottom: 5px; }
  .node-title { font-size: 12px; font-weight: 800; line-height: 1.25; color: var(--text); }
  .node-group { font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--primary); margin-top: 1px; }

  .status-pill {
    font-size: 9px; font-weight: 800; padding: 2px 6px; border-radius: 999px;
    text-transform: uppercase; flex-shrink: 0;
  }
  .status-pill.passed { background: var(--green-soft); color: var(--green); }
  .status-pill.failed { background: var(--red-soft); color: var(--red); }
  .status-pill.warning { background: var(--amber-soft); color: var(--amber); }
  .status-pill.untested { background: var(--surface-muted); color: var(--text-muted); }

  .tag-row { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 6px; }
  .tag {
    font-size: 9.5px; font-weight: 800; padding: 2px 6px; border-radius: 6px;
    display: inline-flex; align-items: center; gap: 3px; border: 1px solid transparent;
  }
  .tag.parity-significant { background: var(--orange-soft); color: var(--orange); border-color: color-mix(in srgb, var(--orange) 40%, transparent); }
  .tag.parity-minor { background: var(--amber-soft); color: var(--amber); border-color: color-mix(in srgb, var(--amber) 35%, transparent); }
  .tag.parity-consistent { background: var(--primary-soft); color: var(--primary); border-color: color-mix(in srgb, var(--primary) 30%, transparent); }
  .tag.parity-single_platform { background: var(--cyan-soft); color: var(--cyan); border-color: color-mix(in srgb, var(--cyan) 35%, transparent); }
  .tag.parity-missing { background: var(--red-soft); color: var(--red); border-color: color-mix(in srgb, var(--red) 40%, transparent); }
  .tag.drift-tag { background: var(--amber-soft); color: var(--amber); border-color: color-mix(in srgb, var(--amber) 40%, transparent); }
  .tag.review-tag { background: var(--purple-soft); color: var(--purple); border-color: color-mix(in srgb, var(--purple) 35%, transparent); }
  .tag.dark-tag { background: #19184A; color: #DAE7F3; border-color: #33479B; }
  .tag.sev-P0 { background: var(--red); color: #fff; }
  .tag.sev-P1 { background: var(--orange-soft); color: var(--orange); border-color: var(--orange); }
  .tag.sev-P2 { background: var(--amber-soft); color: var(--amber); border-color: var(--amber); }
  .tag.sev-P3 { background: var(--surface-muted); color: var(--text-muted); border-color: var(--border); }

  .shots-grid {
    display: grid; gap: 5px;
    background: var(--surface-muted); border: 1px solid var(--border);
    border-radius: 10px; padding: 5px;
  }
  .shots-grid.cols-1 { grid-template-columns: 1fr; }
  .shots-grid.cols-2 { grid-template-columns: 1fr 1fr; }
  .shots-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .shot-slot {
    position: relative; background: var(--surface-subtle); border-radius: 7px; overflow: hidden;
    height: 152px; display: flex; align-items: center; justify-content: center;
  }
  .shots-grid.cols-1 .shot-slot { height: 162px; }
  .shot-slot img { width: 100%; height: 100%; object-fit: contain; display: block; }
  .shot-placeholder {
    font-size: 10px; font-weight: 700; color: var(--text-muted); text-align: center; padding: 8px;
  }
  .plat-badge {
    position: absolute; bottom: 4px; left: 4px; font-size: 8.5px; font-weight: 800;
    padding: 2px 5px; border-radius: 5px; background: rgba(15, 23, 42, 0.84); color: #fff;
    letter-spacing: 0.03em;
  }
  .plat-badge.fail { background: rgba(180, 35, 24, 0.92); }
  .node-foot {
    display: flex; justify-content: space-between; align-items: center; margin-top: 6px;
    font-size: 9.5px; color: var(--text-muted); font-family: ui-monospace, Menlo, monospace;
  }

  .edge-path { fill: none; stroke-width: 2.2; pointer-events: visibleStroke; cursor: pointer; }
  .edge-path.passed { stroke: #16A34A; opacity: 0.56; }
  .edge-path.failed { stroke: #DC2626; stroke-dasharray: 5 4; opacity: 0.9; }
  .edge-path.cross { opacity: 0.14; stroke-dasharray: 4 4; }
  .edge-path.highlighted { opacity: 1 !important; stroke-width: 3.4; }
  .edge-label-bg { fill: var(--surface); stroke: var(--border); stroke-width: 1; rx: 5; }
  .edge-label-text { font-size: 9.5px; font-weight: 700; fill: var(--text-muted); }

  .zoom-controls {
    position: absolute; bottom: 16px; left: 16px; z-index: 15;
    display: flex; gap: 4px; background: var(--surface); border: 1px solid var(--border);
    padding: 4px; border-radius: 10px; box-shadow: var(--shadow);
  }
  .zoom-controls button {
    border: none; background: var(--surface-muted); color: var(--text);
    width: 30px; height: 30px; border-radius: 7px; font-weight: 800; cursor: pointer;
  }
  .zoom-level { font-size: 12px; font-weight: 700; padding: 0 8px; display: flex; align-items: center; }

  /* Scrollable Pages (Gallery, Design System, Impeccable Reviews) */
  .page-wrap { display: none; flex: 1; overflow-y: auto; padding: 16px 20px 48px; }
  .page-wrap.active { display: block; }

  .module-pills-bar { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
  .module-jump-pill {
    border: 1px solid var(--border); background: var(--surface); color: var(--text); border-radius: 999px;
    padding: 5px 11px; font-size: 11.5px; font-weight: 700; cursor: pointer;
    display: inline-flex; align-items: center; gap: 6px;
  }
  .gallery-section {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    margin-bottom: 14px; overflow: hidden;
  }
  .gallery-section-header {
    width: 100%; border: none; background: var(--surface-muted); padding: 11px 16px;
    display: flex; justify-content: space-between; align-items: center; cursor: pointer;
    font-size: 13px; font-weight: 800; color: var(--text);
  }
  .gallery-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 12px; padding: 14px;
  }
  .gallery-section.collapsed .gallery-grid { display: none; }
  .gallery-card {
    border: 1.5px solid var(--border); border-radius: 14px; padding: 10px;
    background: var(--surface); cursor: pointer; display: flex; flex-direction: column; gap: 7px;
  }
  .gallery-card:hover { border-color: var(--primary); }
  .gallery-card.parity-significant { border-color: var(--orange); }
  .gallery-card.status-failed { border-color: var(--red); }
  .gallery-thumb { height: 220px; }
  .gallery-note {
    font-size: 11.5px; color: var(--orange); background: var(--orange-soft);
    padding: 6px 8px; border-radius: 8px; line-height: 1.38; font-weight: 600;
  }

  /* Design System & Reviews Dashboard */
  .dash-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 16px; }
  .kpi-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
  }
  .kpi-label { font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); }
  .kpi-val { font-size: 26px; font-weight: 800; margin-top: 4px; letter-spacing: -0.02em; }
  .kpi-sub { font-size: 12px; color: var(--text-muted); margin-top: 3px; }

  .card-panel {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 16px 18px; margin-bottom: 16px;
  }
  .card-panel h2 { margin: 0 0 10px; font-size: 15px; font-weight: 800; letter-spacing: -0.01em; }
  .card-panel p.sub { margin: 0 0 12px; font-size: 12.5px; color: var(--text-muted); }

  .swatch-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; }
  .swatch-card {
    border: 1px solid var(--border); border-radius: 12px; overflow: hidden; background: var(--surface-subtle);
  }
  .swatch-pair { display: grid; grid-template-columns: 1fr 1fr; height: 48px; }
  .swatch-pair.single { grid-template-columns: 1fr; }
  .swatch-half { display: flex; align-items: flex-end; padding: 4px 6px; font-size: 9.5px; font-weight: 800; font-family: ui-monospace, Menlo, monospace; }
  .swatch-meta { padding: 8px 10px; }
  .swatch-name { font-size: 12px; font-weight: 800; font-family: ui-monospace, Menlo, monospace; }
  .swatch-role { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

  .data-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  .data-table th {
    text-align: left; font-size: 11px; font-weight: 800; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--text-muted);
    padding: 8px 10px; border-bottom: 1px solid var(--border); background: var(--surface-muted);
  }
  .data-table td { padding: 9px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
  .data-table tr:last-child td { border-bottom: none; }
  .mono { font-family: ui-monospace, Menlo, monospace; font-size: 11.5px; }
  .link-btn {
    border: 1px solid var(--border); background: var(--surface-muted); color: var(--primary);
    border-radius: 6px; padding: 2px 7px; font-size: 11px; font-weight: 700; cursor: pointer;
    margin: 2px 3px 2px 0; display: inline-block;
  }
  .link-btn:hover { background: var(--primary-soft); border-color: var(--primary); }

  .review-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; }
  .review-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 15px;
    padding: 14px 16px; display: flex; flex-direction: column; gap: 10px; cursor: pointer;
  }
  .review-card:hover { border-color: var(--primary); }
  .cmd-pill {
    display: inline-block; font-family: ui-monospace, Menlo, monospace; font-size: 11px; font-weight: 700;
    background: var(--purple-soft); color: var(--purple); padding: 2px 7px; border-radius: 6px;
  }

  /* Inspector Drawer */
  .inspector {
    width: 470px; max-width: 95vw; background: var(--surface);
    border-left: 1px solid var(--border); box-shadow: -8px 0 28px rgba(15, 23, 42, 0.1);
    display: none; flex-direction: column; z-index: 25; overflow-y: auto;
  }
  .inspector.open { display: flex; }
  .inspector-head {
    padding: 14px 16px; border-bottom: 1px solid var(--border);
    display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;
    position: sticky; top: 0; background: var(--surface); z-index: 3;
  }
  .inspector-body { padding: 14px 16px 32px; display: flex; flex-direction: column; gap: 12px; }
  .compare-box {
    display: grid; gap: 8px;
    background: var(--surface-muted); padding: 8px; border-radius: 12px; border: 1px solid var(--border);
  }
  .compare-box.cols-1 { grid-template-columns: 1fr; }
  .compare-box.cols-2 { grid-template-columns: 1fr 1fr; }
  .compare-box.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .compare-pane { display: flex; flex-direction: column; gap: 5px; align-items: center; }
  .compare-pane img {
    width: 100%; max-height: 310px; object-fit: contain; border-radius: 8px;
    background: #0F172A; cursor: zoom-in;
  }
  .compare-cap { font-size: 11px; font-weight: 800; color: var(--text-muted); }

  .note-box {
    background: var(--surface-muted); border: 1px solid var(--border);
    border-radius: 10px; padding: 10px 12px; font-size: 12.5px; line-height: 1.48;
  }
  .note-box.diff { background: var(--orange-soft); border-color: color-mix(in srgb, var(--orange) 45%, transparent); }
  .note-box.drift { background: var(--amber-soft); border-color: color-mix(in srgb, var(--amber) 45%, transparent); }
  .note-box.review { background: var(--purple-soft); border-color: color-mix(in srgb, var(--purple) 40%, transparent); }
  .note-box.dark-note { background: var(--primary-soft); border-color: color-mix(in srgb, var(--primary) 45%, transparent); }
  .note-title { font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 5px; opacity: 0.85; }
  .issue-item {
    border-top: 1px solid color-mix(in srgb, var(--border) 70%, transparent);
    padding-top: 8px; margin-top: 8px;
  }
  .issue-item:first-child { border-top: none; padding-top: 0; margin-top: 0; }

  /* Fullscreen Lightbox */
  .lightbox {
    position: fixed; inset: 0; background: rgba(7, 10, 18, 0.94); z-index: 100;
    display: none; flex-direction: column; padding: 16px;
  }
  .lightbox.open { display: flex; }
  .lightbox-bar { display: flex; justify-content: space-between; align-items: center; color: #fff; margin-bottom: 12px; }
  .lightbox-grid { flex: 1; display: grid; gap: 16px; overflow: hidden; }
  .lightbox-grid.cols-1 { grid-template-columns: 1fr; }
  .lightbox-grid.cols-2 { grid-template-columns: 1fr 1fr; }
  .lightbox-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
  .lightbox-pane {
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background: rgba(255, 255, 255, 0.04); border-radius: 12px; padding: 10px; overflow: hidden;
  }
  .lightbox-pane img { max-width: 100%; max-height: 82%; object-fit: contain; border-radius: 10px; }
  .lightbox-label { color: #E2E8F0; font-size: 12px; font-weight: 800; margin-bottom: 6px; }

  @media (max-width: 720px) {
    .topbar { padding: 8px 10px; gap: 7px; }
    .brand-sub { display: none; }
    .search-input { width: 100%; min-width: 0; }
    .chip-group { flex-wrap: nowrap; overflow-x: auto; max-width: 100%; padding-bottom: 2px; }
    .chip { white-space: nowrap; }
    .inspector { position: fixed; inset: auto 0 0 0; width: 100%; max-width: 100%; height: 78%; border-radius: 18px 18px 0 0; }
    .lightbox-grid { grid-template-columns: 1fr !important; overflow-y: auto; }
    .review-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="header-row">
      <div class="brand">
        <div class="brand-badge">DA</div>
        <div>
          <div class="brand-title" id="reportTitle">Design Atlas</div>
          <div class="brand-sub" id="reportSub"></div>
        </div>
      </div>
      <div class="stats" id="statsBar"></div>
    </div>
    <div class="controls-row">
      <div class="view-switch">
        <button class="view-btn active" id="btnMindMap" onclick="setView('mindmap')">Mind-Map</button>
        <button class="view-btn" id="btnGallery" onclick="setView('gallery')">Screenshots</button>
        <button class="view-btn" id="btnDesignSystem" onclick="setView('design')">Design System &amp; Drift</button>
        <button class="view-btn" id="btnReviews" onclick="setView('reviews')">$impeccable Reviews</button>
      </div>
      <div class="view-switch" title="Switch report appearance and Light/Dark captures">
        <button class="view-btn" id="btnThemeLight" onclick="setThemeMode('light')">Light</button>
        <button class="view-btn" id="btnThemeDark" onclick="setThemeMode('dark')">Dark</button>
      </div>
      <input class="search-input" id="searchInput" type="search" placeholder="Search screen, component, drift, review..." oninput="onSearch(this.value)" />
      <div class="chip-group" id="groupChips"></div>
      <div class="chip-group" id="filterChips"></div>
      <button class="btn" id="btnLabels" onclick="toggleLabels()">Labels</button>
      <button class="btn" id="btnCrossLinks" onclick="toggleCrossLinks()">Cross Links</button>
      <button class="btn" onclick="fitView()">Fit View</button>
      <button class="btn" onclick="resetFilters()">Reset</button>
    </div>
  </header>

  <main class="workspace">
    <div class="canvas-wrap" id="canvasWrap">
      <div class="stage" id="stage">
        <div id="groupsLayer"></div>
        <svg class="edges-layer" id="edgesLayer"></svg>
        <div id="nodesLayer"></div>
      </div>
      <div class="zoom-controls" id="zoomControls">
        <button onclick="zoomBy(0.84)">−</button>
        <span class="zoom-level" id="zoomPct">68%</span>
        <button onclick="zoomBy(1.18)">+</button>
      </div>
    </div>

    <div class="page-wrap" id="galleryWrap"></div>
    <div class="page-wrap" id="designWrap"></div>
    <div class="page-wrap" id="reviewsWrap"></div>

    <aside class="inspector" id="inspector">
      <div class="inspector-head">
        <div>
          <div style="font-size:15px;font-weight:800;" id="insTitle">Screen</div>
          <div style="font-size:11.5px;color:var(--text-muted);margin-top:2px;" id="insMeta"></div>
        </div>
        <button class="btn" onclick="closeInspector()">✕</button>
      </div>
      <div class="inspector-body" id="insBody"></div>
    </aside>
  </main>
</div>

<div class="lightbox" id="lightbox" onclick="if(event.target===this) closeLightbox()">
  <div class="lightbox-bar">
    <strong id="lbTitle">Screen Compare</strong>
    <button class="btn" onclick="closeLightbox()">Close ✕</button>
  </div>
  <div class="lightbox-grid" id="lbGrid"></div>
</div>

<script>
const ATLAS_DATA = __ATLAS_JSON__;

const ACCENT_PALETTE = [
  { accent: "#3B5BDB", fill: "rgba(232,238,255,0.52)", border: "#B7C8FA" },
  { accent: "#0284C7", fill: "rgba(224,242,254,0.52)", border: "#9ED9FA" },
  { accent: "#0F766E", fill: "rgba(204,251,241,0.44)", border: "#8DE5D5" },
  { accent: "#6D28D9", fill: "rgba(243,232,255,0.48)", border: "#D4B6FC" },
  { accent: "#B45309", fill: "rgba(254,243,199,0.50)", border: "#F4CE74" },
  { accent: "#BE185D", fill: "rgba(252,231,243,0.48)", border: "#F9A8D4" },
  { accent: "#15803D", fill: "rgba(220,252,231,0.48)", border: "#86EFAC" },
  { accent: "#4338CA", fill: "rgba(238,242,255,0.50)", border: "#C7D2FE" }
];

function esc(v) {
  return String(v == null ? "" : v)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function hexContrastText(hex) {
  const m = String(hex || "").trim().match(/^#([0-9a-f]{6})$/i);
  if (!m) return "#FFFFFF";
  const r = parseInt(m[1].slice(0, 2), 16);
  const g = parseInt(m[1].slice(2, 4), 16);
  const b = parseInt(m[1].slice(4, 6), 16);
  return (0.299 * r + 0.587 * g + 0.114 * b) > 155 ? "#0F172A" : "#FFFFFF";
}

const PLATFORMS = ATLAS_DATA.platforms || [];
const PLATFORM_MAP = Object.fromEntries(PLATFORMS.map(p => [p.id, p]));
const NODE_W = PLATFORMS.length >= 3 ? 336 : 276;
const NODE_H = 328;
const COL_GAP = NODE_W + 136;
const ROW_GAP = NODE_H + 56;

const GROUP_ORDER = [];
const GROUP_THEMES = {};
const SUBFLOW_MAP = {};

(ATLAS_DATA.groups || []).forEach((g, idx) => {
  if (!GROUP_ORDER.includes(g.name)) GROUP_ORDER.push(g.name);
  const pal = ACCENT_PALETTE[idx % ACCENT_PALETTE.length];
  GROUP_THEMES[g.name] = {
    accent: g.accent || pal.accent,
    fill: g.fill || pal.fill,
    border: g.border || pal.border
  };
  SUBFLOW_MAP[g.name] = g.subflows || [];
});
(ATLAS_DATA.nodes || []).forEach(n => {
  const g = n.group || "General";
  if (!GROUP_ORDER.includes(g)) {
    const pal = ACCENT_PALETTE[GROUP_ORDER.length % ACCENT_PALETTE.length];
    GROUP_ORDER.push(g);
    GROUP_THEMES[g] = pal;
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
  if (p === "significant") return "DIFF · " + (n.diffCategory || "Parity");
  if (p === "minor") return "Minor Diff";
  if (p === "single_platform") return "Single Platform";
  if (p === "missing") return "Missing Platform";
  return "Consistent UI";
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

  const SUB_PAD_X = 24, SUB_PAD_TOP = 50, SUB_PAD_BOT = 24;
  const MOD_PAD_X = 40, MOD_PAD_TOP = 76, MOD_PAD_BOT = 40;
  const SUB_GAP_X = 88, SUB_GAP_Y = 70, MOD_GAP_Y = 104;
  const MAX_MOD_W = 3600;
  const MAX_PER_COL = 3;

  let modY = 50;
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
      const sx = 50 + curX;
      const sy = modY + curY;
      sl.nodes.forEach(n => {
        positions[n.id] = { x: sx + SUB_PAD_X + sl.localPos[n.id].dx, y: sy + SUB_PAD_TOP + sl.localPos[n.id].dy };
      });
      subBoxes.push({ group, name: sl.name, x: sx, y: sy, w: sl.boxW, h: sl.boxH, count: sl.nodes.length });
      curX += sl.boxW + SUB_GAP_X;
      rowH = Math.max(rowH, sl.boxH);
      modW = Math.max(modW, sx - 50 + sl.boxW + MOD_PAD_X);
    });
    const modH = curY + rowH + MOD_PAD_BOT;
    const passed = gNodes.filter(n => n.status === "passed").length;
    moduleBoxes.push({ group, x: 50, y: modY, w: Math.max(modW, 520), h: modH, count: gNodes.length, passed });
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
    const badge = `${esc(meta.short || meta.id)}${isDark ? " DARK" : ""}${failed ? " FAIL" : ""}`;
    if (!img) {
      return `<div class="${slotCls}"><div class="shot-placeholder">${esc(meta.label)}<br/>No capture</div><span class="plat-badge ${failed ? "fail" : ""}">${badge}</span></div>`;
    }
    return `<div class="${slotCls}"><img loading="lazy" src="${esc(img)}" alt="${esc(meta.label + " " + n.label)}" /><span class="plat-badge ${failed ? "fail" : ""}">${badge}</span></div>`;
  }).join("") + `</div>`;
}

function renderNodeTags(n) {
  const parts = [];
  parts.push(`<span class="tag parity-${esc(n.parity || "consistent")}">${esc(parityLabel(n))}</span>`);
  const dc = driftCount(n);
  if (dc > 0) parts.push(`<span class="tag drift-tag">Drift: ${dc}</span>`);
  if (n.impeccable && n.impeccable.critiqueScore != null) {
    const max = n.impeccable.critiqueMax || 40;
    const hi = highPriorityImpeccableCount(n);
    parts.push(`<span class="tag review-tag">★ ${n.impeccable.critiqueScore}/${max}${hi ? " · " + hi + " P0/P1" : ""}</span>`);
  }
  if (hasDarkCapture(n)) parts.push(`<span class="tag dark-tag">Dark</span>`);
  return `<div class="tag-row">${parts.join("")}</div>`;
}

function renderHeader() {
  document.getElementById("reportTitle").textContent = ATLAS_DATA.appName || "Design Atlas";
  const platNames = PLATFORMS.map(p => p.label || p.id).join(" · ");
  document.getElementById("reportSub").textContent = ATLAS_DATA.subtitle || (platNames ? `Platforms: ${platNames}` : "Multi-Platform Design System, Visual QA & $impeccable Review");

  const ns = ATLAS_DATA.nodes || [];
  const passed = ns.filter(n => n.status === "passed").length;
  const failed = ns.filter(n => n.status === "failed").length;
  const diffs = ns.filter(n => n.parity === "significant").length;
  const driftPages = ns.filter(n => driftCount(n) > 0).length;
  const totalDrift = ns.reduce((s, n) => s + driftCount(n), 0) + (ATLAS_DATA.unmappedDrift || []).length;
  const reviewed = ns.filter(n => n.impeccable).length;
  const p01 = ns.reduce((s, n) => s + highPriorityImpeccableCount(n), 0);
  const darkCnt = ns.filter(hasDarkCapture).length;

  document.getElementById("statsBar").innerHTML = `
    <span class="stat-pill">Pages: ${ns.length}</span>
    <span class="stat-pill pass">● Passed: ${passed}</span>
    ${failed ? `<span class="stat-pill fail">✕ Failed: ${failed}</span>` : ""}
    ${diffs ? `<span class="stat-pill diff">⚠ Parity Diffs: ${diffs}</span>` : ""}
    <span class="stat-pill drift">◆ Drift: ${totalDrift} (${driftPages} pages)</span>
    <span class="stat-pill review">★ $impeccable: ${reviewed}/${ns.length}${p01 ? ` · ${p01} P0/P1` : ""}</span>
    ${darkCnt ? `<span class="stat-pill info">☾ Dark: ${darkCnt}</span>` : ""}
  `;

  const groups = ["All", ...GROUP_ORDER];
  document.getElementById("groupChips").innerHTML = groups.map(g =>
    `<button class="chip ${state.groupFilter === g ? "active" : ""}" onclick="setGroupFilter(${JSON.stringify(g).replace(/"/g, "&quot;")})">${esc(g)}</button>`
  ).join("");

  const qOpts = [
    ["All", "All"],
    ["Significant", `Parity Diff (${diffs})`],
    ["Drift", `Component Drift (${driftPages})`],
    ["ImpeccableP01", `Impeccable P0/P1 (${ns.filter(n => highPriorityImpeccableCount(n) > 0).length})`],
    ["Failures", `Failures (${failed})`],
    ["DarkVerified", `Dark (${darkCnt})`]
  ];
  document.getElementById("filterChips").innerHTML = qOpts.map(([k, lbl]) => {
    const extra = k === "Significant" ? "diff-chip" : k === "Drift" ? "drift-chip" : k === "Failures" ? "fail-chip" : k === "ImpeccableP01" ? "review-chip" : "";
    return `<button class="chip ${extra} ${state.quickFilter === k ? "active" : ""}" onclick="setQuickFilter('${k}')">${esc(lbl)}</button>`;
  }).join("");
}

function renderMindMap() {
  const gLayer = document.getElementById("groupsLayer");
  const eLayer = document.getElementById("edgesLayer");
  const nLayer = document.getElementById("nodesLayer");

  let maxX = 1200, maxY = 1000;
  state.moduleBoxes.forEach(m => { maxX = Math.max(maxX, m.x + m.w + 120); maxY = Math.max(maxY, m.y + m.h + 120); });
  eLayer.setAttribute("width", maxX);
  eLayer.setAttribute("height", maxY);

  const isDarkUi = state.themeMode === "dark";
  gLayer.innerHTML = state.moduleBoxes.map(m => {
    const th = GROUP_THEMES[m.group] || ACCENT_PALETTE[0];
    const fill = isDarkUi ? "rgba(21,27,36,0.62)" : th.fill;
    const border = isDarkUi ? "#2B3547" : th.border;
    return `<div class="module-box" style="left:${m.x}px;top:${m.y}px;width:${m.w}px;height:${m.h}px;background:${fill};border-color:${border};">
      <div class="module-badge" style="background:${th.accent};">${esc(m.group)} · ${m.passed}/${m.count} passed</div>
    </div>`;
  }).join("") + state.subBoxes.map(s => {
    const th = GROUP_THEMES[s.group] || ACCENT_PALETTE[0];
    const border = isDarkUi ? "#334155" : th.border;
    const labelColor = isDarkUi ? "#CBD5E1" : th.accent;
    return `<div class="subflow-box" style="left:${s.x}px;top:${s.y}px;width:${s.w}px;height:${s.h}px;border-color:${border};">
      <div class="subflow-label" style="border-color:${border};color:${labelColor};">${esc(s.name)} (${s.count})</div>
    </div>`;
  }).join("");

  const subOf = Object.fromEntries((ATLAS_DATA.nodes || []).map(n => [n.id, (n.group || "General") + "::" + getSubflow(n)]));
  let svgHtml = `<defs>
    <marker id="arrPass" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#16A34A"/></marker>
    <marker id="arrFail" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#DC2626"/></marker>
  </defs>`;

  (ATLAS_DATA.edges || []).forEach(e => {
    const p1 = state.positions[e.from], p2 = state.positions[e.to];
    if (!p1 || !p2) return;
    const cross = subOf[e.from] !== subOf[e.to];
    if (cross && !state.showCrossLinks && state.selectedId !== e.from && state.selectedId !== e.to) return;
    const x1 = p1.x + NODE_W, y1 = p1.y + NODE_H / 2;
    const x2 = p2.x, y2 = p2.y + NODE_H / 2;
    const cx = (x1 + x2) / 2;
    const path = x1 <= x2
      ? `M${x1},${y1} C${cx},${y1} ${cx},${y2} ${x2},${y2}`
      : `M${p1.x + NODE_W / 2},${p1.y + NODE_H} C${p1.x + NODE_W / 2},${Math.max(y1, y2) + 84} ${p2.x + NODE_W / 2},${Math.max(y1, y2) + 84} ${p2.x + NODE_W / 2},${p2.y + NODE_H}`;
    const hi = state.selectedId && (state.selectedId === e.from || state.selectedId === e.to);
    const cls = `edge-path ${e.status === "failed" ? "failed" : "passed"} ${cross ? "cross" : ""} ${hi ? "highlighted" : ""}`;
    svgHtml += `<path class="${cls}" d="${path}" marker-end="url(#${e.status === "failed" ? "arrFail" : "arrPass"})" />`;
    if (state.showLabels && e.scenario && !cross) {
      const lx = (x1 + x2) / 2, ly = (y1 + y2) / 2 - 8;
      const text = e.scenario.length > 22 ? e.scenario.slice(0, 21) + "…" : e.scenario;
      const w = Math.min(124, text.length * 5.4 + 14);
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
      "parity-" + (n.parity || "consistent"),
      state.selectedId === n.id ? "selected" : "",
      !vis ? "dimmed" : ""
    ].join(" ");
    return `<div class="${cls}" style="width:${NODE_W}px;left:${pos.x}px;top:${pos.y}px;" onclick="selectNode('${esc(n.id)}')">
      <div class="node-head">
        <div>
          <div class="node-title">${esc(n.label)}</div>
          <div class="node-group">${esc(n.group || "General")}</div>
        </div>
        <span class="status-pill ${esc(n.status || "passed")}">${esc(n.status || "passed")}</span>
      </div>
      ${renderNodeTags(n)}
      ${renderShots(n, false)}
      <div class="node-foot"><span>${esc(n.route || n.id)}</span><span>${esc(plats)}</span></div>
    </div>`;
  }).join("");
}

function renderGallery() {
  const wrap = document.getElementById("galleryWrap");
  const filtered = (ATLAS_DATA.nodes || []).filter(matchesFilter);
  let barHtml = `<div class="module-pills-bar">`;
  GROUP_ORDER.forEach(g => {
    const list = filtered.filter(n => (n.group || "General") === g);
    if (!list.length) return;
    const diffs = list.filter(n => n.parity === "significant").length;
    const drifts = list.filter(n => driftCount(n) > 0).length;
    const fails = list.filter(n => n.status === "failed").length;
    barHtml += `<button class="module-jump-pill" onclick="jumpToGalleryGroup(${JSON.stringify(g).replace(/"/g, "&quot;")})">${esc(g)} (${list.length})${diffs ? `<span style="color:var(--orange)">⚠${diffs}</span>` : ""}${drifts ? `<span style="color:var(--amber)">◆${drifts}</span>` : ""}${fails ? `<span style="color:var(--red)">✕${fails}</span>` : ""}</button>`;
  });
  barHtml += `</div>`;

  let bodyHtml = "";
  GROUP_ORDER.forEach(g => {
    const list = filtered.filter(n => (n.group || "General") === g);
    if (!list.length) return;
    const collapsed = !!state.collapsedGroups[g];
    const diffs = list.filter(n => n.parity === "significant").length;
    bodyHtml += `<section class="gallery-section ${collapsed ? "collapsed" : ""}" id="gal_${g.replace(/\W+/g, "_")}">
      <button class="gallery-section-header" onclick="toggleGalleryGroup(${JSON.stringify(g).replace(/"/g, "&quot;")})">
        <span>${collapsed ? "▶" : "▼"} ${esc(g)} (${list.length})${diffs ? ` · <span style="color:var(--orange)">${diffs} Parity Diffs</span>` : ""}</span>
        <span style="font-size:11px;color:var(--text-muted)">${list.filter(x => x.status === "passed").length} passed</span>
      </button>
      <div class="gallery-grid">
        ${list.map(n => `
          <div class="gallery-card status-${esc(n.status || "passed")} parity-${esc(n.parity || "consistent")}" onclick="selectNode('${esc(n.id)}')">
            <div class="node-head">
              <div><div class="node-title">${esc(n.label)}</div><div class="node-group">${esc(getSubflow(n))}</div></div>
              <span class="status-pill ${esc(n.status || "passed")}">${esc(n.status || "passed")}</span>
            </div>
            ${renderNodeTags(n)}
            ${renderShots(n, true)}
            ${n.parity === "significant" && n.diffNotes ? `<div class="gallery-note">${esc(n.diffNotes)}</div>` : ""}
          </div>
        `).join("")}
      </div>
    </section>`;
  });
  wrap.innerHTML = barHtml + (bodyHtml || `<div class="card-panel"><p class="sub">No screens match the active filters.</p></div>`);
}

function renderDesignSystem() {
  const wrap = document.getElementById("designWrap");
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

  let html = `<div class="dash-grid">
    <div class="kpi-card">
      <div class="kpi-label">Design System</div>
      <div class="kpi-val" style="font-size:20px;">${esc(ds.name || "Documented System")}</div>
      <div class="kpi-sub">${esc(ds.version ? "v" + ds.version : "")} ${(ds.sourceDocs || []).map(esc).join(" · ")}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Canonical Components</div>
      <div class="kpi-val">${components.length}</div>
      <div class="kpi-sub">${totalBypassed ? `${totalBypassed} page bypass(es) tracked` : "All tracked pages compliant"}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Total Drift Findings</div>
      <div class="kpi-val" style="color:${allDrift.length ? "var(--amber)" : "var(--green)"}">${allDrift.length}</div>
      <div class="kpi-sub">P0/P1: ${allDrift.filter(d => d.severity === "P0" || d.severity === "P1").length} · P2/P3: ${allDrift.filter(d => d.severity === "P2" || d.severity === "P3").length}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Platforms Covered</div>
      <div class="kpi-val">${PLATFORMS.length}</div>
      <div class="kpi-sub">${PLATFORMS.map(p => esc(p.label || p.id)).join(", ")}</div>
    </div>
  </div>`;

  if (ds.summary) {
    html += `<div class="card-panel"><h2>System Principles &amp; Summary</h2><p class="sub" style="margin:0;color:var(--text);">${esc(ds.summary)}</p></div>`;
  }

  if ((tokens.colors || []).length) {
    html += `<div class="card-panel"><h2>Color Tokens (Light / Dark)</h2><div class="swatch-grid">` +
      tokens.colors.map(c => {
        const hasDark = !!c.dark;
        return `<div class="swatch-card">
          <div class="swatch-pair ${hasDark ? "" : "single"}">
            <div class="swatch-half" style="background:${esc(c.light)};color:${hexContrastText(c.light)};">${esc(c.light)}</div>
            ${hasDark ? `<div class="swatch-half" style="background:${esc(c.dark)};color:${hexContrastText(c.dark)};">${esc(c.dark)}</div>` : ""}
          </div>
          <div class="swatch-meta">
            <div class="swatch-name">${esc(c.name)}</div>
            <div class="swatch-role">${esc(c.role || "")}</div>
          </div>
        </div>`;
      }).join("") + `</div></div>`;
  }

  if ((tokens.typography || []).length || (tokens.spacing || []).length || (tokens.radius || []).length) {
    html += `<div class="card-panel"><h2>Typography, Spacing &amp; Shape Scale</h2>`;
    if ((tokens.typography || []).length) {
      html += `<table class="data-table"><thead><tr><th>Role</th><th>Family</th><th>Size / Line</th><th>Weight</th><th>Usage</th></tr></thead><tbody>` +
        tokens.typography.map(t => `<tr><td><strong>${esc(t.name)}</strong></td><td class="mono">${esc(t.family)}</td><td class="mono">${esc(t.size)}</td><td class="mono">${esc(t.weight)}</td><td>${esc(t.usage || "")}</td></tr>`).join("") +
        `</tbody></table>`;
    }
    if ((tokens.spacing || []).length) {
      html += `<div style="margin-top:12px;"><span class="note-title">Spacing: </span>${tokens.spacing.map(s => `<span class="stat-pill" style="margin:2px 4px 2px 0;">${esc(s)}</span>`).join("")}</div>`;
    }
    if ((tokens.radius || []).length) {
      html += `<div style="margin-top:8px;"><span class="note-title">Radius: </span>${tokens.radius.map(r => `<span class="stat-pill" style="margin:2px 4px 2px 0;">${esc(r)}</span>`).join("")}</div>`;
    }
    html += `</div>`;
  }

  if (components.length) {
    html += `<div class="card-panel"><h2>Shared Component Adoption Matrix</h2>
      <p class="sub">Tracks canonical design-system primitives/composites and flags pages bypassing them with custom or legacy duplicates.</p>
      <table class="data-table"><thead><tr><th>Component</th><th>Category</th><th>Platform Implementations</th><th>Adopted</th><th>Bypassed Pages</th></tr></thead><tbody>` +
      components.map(c => {
        const impls = Object.entries(c.platforms || {}).map(([k, v]) => `<div><strong>${esc(k)}:</strong> <span class="mono">${esc(v)}</span></div>`).join("");
        const bypassed = (c.bypassedPages || []).length
          ? c.bypassedPages.map(pid => `<button class="link-btn" onclick="selectNode('${esc(pid)}')">${esc(pid)}</button>`).join("")
          : `<span class="status-pill passed">0 bypasses</span>`;
        return `<tr>
          <td><strong>${esc(c.name)}</strong>${c.notes ? `<div style="font-size:11.5px;color:var(--text-muted);margin-top:2px;">${esc(c.notes)}</div>` : ""}</td>
          <td>${esc(c.category || "Component")}</td>
          <td>${impls || "—"}</td>
          <td><strong>${c.adoptedPages != null ? c.adoptedPages : "—"}</strong></td>
          <td>${bypassed}</td>
        </tr>`;
      }).join("") + `</tbody></table></div>`;
  }

  html += `<div class="card-panel"><h2>Component &amp; Token Drift Ledger (${filteredDrift.length})</h2>`;
  if (!filteredDrift.length) {
    html += `<p class="sub">Zero drift findings recorded.</p>`;
  } else {
    html += `<table class="data-table"><thead><tr><th>Sev</th><th>Page</th><th>Platform</th><th>Rule</th><th>Details &amp; Expected Component</th><th>Location</th></tr></thead><tbody>` +
      filteredDrift.map(f => `<tr>
        <td><span class="tag sev-${esc(f.severity || "P2")}">${esc(f.severity || "P2")}</span></td>
        <td>${f.nodeId ? `<button class="link-btn" onclick="selectNode('${esc(f.nodeId)}')">${esc(f.nodeLabel)}</button>` : esc(f.nodeLabel)}</td>
        <td><span class="mono">${esc(f.platform || "—")}</span></td>
        <td><span class="mono">${esc(f.rule || "")}</span></td>
        <td>${esc(f.message || "")}${f.expectedComponent ? `<div style="margin-top:3px;font-size:11.5px;color:var(--green);">→ Use: <span class="mono">${esc(f.expectedComponent)}</span></div>` : ""}</td>
        <td class="mono">${esc(f.file || "")}${f.line ? ":" + f.line : ""}</td>
      </tr>`).join("") + `</tbody></table>`;
  }
  html += `</div>`;

  wrap.innerHTML = html;
}

function renderReviews() {
  const wrap = document.getElementById("reviewsWrap");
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

  let html = `<div class="dash-grid">
    <div class="kpi-card">
      <div class="kpi-label">Pages Reviewed</div>
      <div class="kpi-val">${reviewed.length} / ${allNodes.length}</div>
      <div class="kpi-sub">Via $impeccable critique &amp; audit</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Avg Critique Health</div>
      <div class="kpi-val">${avgCritique != null ? avgCritique + "%" : "—"}</div>
      <div class="kpi-sub">Nielsen 10 heuristics normalized</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Avg Technical Audit</div>
      <div class="kpi-val">${avgAudit != null ? avgAudit + "%" : "—"}</div>
      <div class="kpi-sub">A11y, Perf, Theming, Conformance</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Open Findings</div>
      <div class="kpi-val" style="color:${(p0 + p1) ? "var(--orange)" : "var(--green)"}">${allIssues.length}</div>
      <div class="kpi-sub">P0: ${p0} · P1: ${p1} · P2: ${p2}</div>
    </div>
  </div>`;

  if (!reviewed.length) {
    html += `<div class="card-panel"><p class="sub">No $impeccable review entries match the active filters.</p></div>`;
  } else {
    html += `<div class="review-grid">` + reviewed.map(n => {
      const imp = n.impeccable;
      const issues = imp.issues || [];
      return `<div class="review-card" onclick="selectNode('${esc(n.id)}')">
        <div class="node-head">
          <div>
            <div style="font-size:14px;font-weight:800;">${esc(n.label)}</div>
            <div class="node-group">${esc(n.group || "General")} · ${esc(getSubflow(n))}</div>
          </div>
          <span class="tag review-tag">${esc(imp.method || "review")}</span>
        </div>
        <div class="tag-row">
          ${imp.critiqueScore != null ? `<span class="stat-pill review">Critique: ${imp.critiqueScore}/${imp.critiqueMax || 40}</span>` : ""}
          ${imp.auditScore != null ? `<span class="stat-pill info">Audit: ${imp.auditScore}/${imp.auditMax || 20}</span>` : ""}
        </div>
        ${imp.specificityVerdict ? `<div style="font-size:12.5px;line-height:1.45;"><strong>Design Specificity:</strong> ${esc(imp.specificityVerdict)}</div>` : ""}
        ${issues.length ? `<div>` + issues.slice(0, 3).map(i => `
          <div class="issue-item">
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:3px;">
              <span class="tag sev-${esc(i.severity || "P2")}">${esc(i.severity || "P2")}</span>
              <strong style="font-size:12.5px;">${esc(i.title)}</strong>
              ${i.command ? `<span class="cmd-pill">${esc(i.command)}</span>` : ""}
            </div>
            <div style="font-size:12px;color:var(--text-muted);">${esc(i.fix || i.why || "")}</div>
          </div>
        `).join("") + `</div>` : `<div style="font-size:12px;color:var(--green);font-weight:700;">No priority issues flagged.</div>`}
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
  let body = renderNodeTags(n);

  body += `<div class="compare-box cols-${cols}" onclick="openLightbox('${esc(n.id)}')">`;
  entries.forEach(({ meta, entry, img, isDark }) => {
    body += `<div class="compare-pane">
      <div class="compare-cap">${esc(meta.label)} ${isDark ? "(Dark)" : "(Light)"} · ${esc(entry.status || n.status || "passed")}</div>
      ${img ? `<img src="${esc(img)}" alt="${esc(meta.label)}" />` : `<div class="shot-placeholder">No screenshot</div>`}
    </div>`;
  });
  body += `</div>`;

  if (n.diffNotes) {
    body += `<div class="note-box ${n.parity === "significant" ? "diff" : ""}">
      <div class="note-title">Cross-Platform Parity (${esc(parityLabel(n))})</div>${esc(n.diffNotes)}
    </div>`;
  }
  if (n.darkModeNotes) {
    body += `<div class="note-box dark-note">
      <div class="note-title">Dark Mode QA (${esc(n.darkModeStatus || "verified")})</div>${esc(n.darkModeNotes)}
    </div>`;
  }

  entries.forEach(({ meta, entry }) => {
    const used = (entry.componentsUsed || []).map(c => `<span class="stat-pill" style="margin:2px 3px 2px 0;">${esc(c)}</span>`).join("");
    const nonShared = (entry.nonSharedComponents || []).map(c => `<span class="tag drift-tag" style="margin:2px 3px 2px 0;">⚠ ${esc(c)}</span>`).join("");
    const files = (entry.sourceFiles || []).map(f => `<div class="mono">${esc(f)}</div>`).join("");
    if (entry.notes || used || nonShared || files) {
      body += `<div class="note-box">
        <div class="note-title">${esc(meta.label)} (${esc(entry.status || "passed")})</div>
        ${entry.notes ? `<div>${esc(entry.notes)}</div>` : ""}
        ${used ? `<div style="margin-top:6px;"><strong>Shared Components:</strong><br/>${used}</div>` : ""}
        ${nonShared ? `<div style="margin-top:6px;"><strong>Non-Shared / Legacy:</strong><br/>${nonShared}</div>` : ""}
        ${files ? `<div style="margin-top:6px;color:var(--text-muted);">${files}</div>` : ""}
      </div>`;
    }
  });

  if ((n.driftFindings || []).length) {
    body += `<div class="note-box drift">
      <div class="note-title">Component &amp; Token Drift (${n.driftFindings.length})</div>` +
      n.driftFindings.map(f => `<div class="issue-item">
        <div><span class="tag sev-${esc(f.severity || "P2")}">${esc(f.severity || "P2")}</span> <strong class="mono">${esc(f.rule)}</strong> (${esc(f.platform || "all")})</div>
        <div style="margin-top:3px;">${esc(f.message)}</div>
        ${f.expectedComponent ? `<div style="margin-top:2px;"><strong>Use instead:</strong> <span class="mono">${esc(f.expectedComponent)}</span></div>` : ""}
        ${f.file ? `<div class="mono" style="margin-top:2px;opacity:0.8;">${esc(f.file)}${f.line ? ":" + f.line : ""}</div>` : ""}
      </div>`).join("") + `</div>`;
  }

  if (n.impeccable) {
    const imp = n.impeccable;
    body += `<div class="note-box review">
      <div class="note-title">$impeccable Review · ${esc(imp.method || "review")}${imp.critiqueScore != null ? ` · Critique ${imp.critiqueScore}/${imp.critiqueMax || 40}` : ""}${imp.auditScore != null ? ` · Audit ${imp.auditScore}/${imp.auditMax || 20}` : ""}</div>
      ${imp.specificityVerdict ? `<div style="margin-bottom:6px;"><strong>Specificity:</strong> ${esc(imp.specificityVerdict)}</div>` : ""}
      ${(imp.strengths || []).length ? `<div style="margin-bottom:6px;"><strong>Strengths:</strong><ul style="margin:4px 0 0 18px;padding:0;">${imp.strengths.map(s => `<li>${esc(s)}</li>`).join("")}</ul></div>` : ""}
      ${(imp.issues || []).map(i => `<div class="issue-item">
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <span class="tag sev-${esc(i.severity || "P2")}">${esc(i.severity || "P2")}</span>
          <strong>${esc(i.title)}</strong>
          ${i.command ? `<span class="cmd-pill">${esc(i.command)}</span>` : ""}
        </div>
        ${i.why ? `<div style="margin-top:3px;"><strong>Why:</strong> ${esc(i.why)}</div>` : ""}
        ${i.fix ? `<div style="margin-top:2px;"><strong>Fix:</strong> ${esc(i.fix)}</div>` : ""}
      </div>`).join("")}
      ${(imp.personaRedFlags || []).length ? `<div class="issue-item"><strong>Persona Red Flags:</strong><ul style="margin:4px 0 0 18px;padding:0;">${imp.personaRedFlags.map(r => `<li>${esc(r)}</li>`).join("")}</ul></div>` : ""}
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
    `<div class="lightbox-pane"><div class="lightbox-label">${esc(meta.label)} ${isDark ? "DARK" : "LIGHT"} (${esc((entry.status || n.status || "passed").toUpperCase())})</div><img src="${esc(img)}" /></div>`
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
  const minX = Math.min(...targets.map(p => p.x)) - 90;
  const minY = Math.min(...targets.map(p => p.y)) - 110;
  const maxX = Math.max(...targets.map(p => p.x + NODE_W)) + 90;
  const maxY = Math.max(...targets.map(p => p.y + NODE_H)) + 90;
  const sc = Math.min(w / (maxX - minX), h / (maxY - minY), 0.92);
  state.scale = Math.max(0.18, sc);
  state.panX = (w - (maxX - minX) * state.scale) / 2 - minX * state.scale;
  state.panY = (h - (maxY - minY) * state.scale) / 2 - minY * state.scale;
  applyTransform();
}

function setThemeMode(mode) {
  state.themeMode = mode;
  document.documentElement.setAttribute("data-theme", mode);
  document.getElementById("btnThemeLight").classList.toggle("active", mode === "light");
  document.getElementById("btnThemeDark").classList.toggle("active", mode === "dark");
  refresh();
  if (state.selectedId) selectNode(state.selectedId);
}

function setView(m) {
  state.viewMode = m;
  document.getElementById("btnMindMap").classList.toggle("active", m === "mindmap");
  document.getElementById("btnGallery").classList.toggle("active", m === "gallery");
  document.getElementById("btnDesignSystem").classList.toggle("active", m === "design");
  document.getElementById("btnReviews").classList.toggle("active", m === "reviews");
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
  renderHeader();
  if (state.viewMode === "mindmap") renderMindMap();
  else if (state.viewMode === "gallery") renderGallery();
  else if (state.viewMode === "design") renderDesignSystem();
  else if (state.viewMode === "reviews") renderReviews();
}

(function initPanZoom() {
  const wrap = document.getElementById("canvasWrap");
  let dragging = false, sx = 0, sy = 0;
  wrap.addEventListener("pointerdown", e => {
    if (e.target.closest(".node-card") || e.target.closest(".zoom-controls")) return;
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
if (window.innerWidth <= 720) setView("gallery");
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

    # Backwards-compatible normalization for flat androidImg/iosImg schemas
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
