#!/usr/bin/env python3
"""
Design Atlas — Multi-Repo & Multi-Stack Component / Token Drift Auditor
-----------------------------------------------------------------------
Scans one or more repositories (Web, Android, iOS, React Native, Flutter) for
design-system drift:
  - Hardcoded hex/RGB colors and raw Black/White literals outside token modules
  - Sub-11px/sp/pt illegible text sizes
  - Tailwind arbitrary values / inline raw styles bypassing scale tokens
  - Bypassed shared primitives (e.g. raw <button>/<input>, raw Material3 Button,
    numbered legacy clones like FooButton2 / TextField3)
  - Project-specific banned components & custom rules via --config JSON

Usage:
  python3 scripts/audit_drift.py --repo web:/path/to/web --repo ios:/path/to/ios
  python3 scripts/audit_drift.py --repo android:/path/to/android --changed
  python3 scripts/audit_drift.py --repo auto:/path/to/repo --json drift.json
  python3 scripts/audit_drift.py --config drift-config.json --json drift.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


@dataclass
class Rule:
    name: str
    severity: str
    pattern: re.Pattern[str]
    exts: tuple[str, ...]
    message: str
    expected_component: str = ""


@dataclass
class Finding:
    platform: str
    stack: str
    repo: str
    severity: str
    rule: str
    message: str
    file: str
    line: int
    snippet: str
    expectedComponent: str = ""


SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".next", ".nuxt", ".svelte-kit",
    "dist", "build", "out", ".turbo", ".cache", "coverage", ".gradle", ".idea",
    ".kotlin", "DerivedData", "Pods", "Preview Content", ".dart_tool", ".pub-cache",
    "ios/Pods", "android/build", "vendor", "__pycache__", ".venv", "venv",
    "fastlane", "artifacts", "qa-report", "design-atlas",
}

DEFAULT_DESIGN_SYSTEM_PATHS = (
    "core/designsystem",
    "designsystem/tokens",
    "design-system/tokens",
    "design_system/tokens",
    "packages/ui/",
    "components/ui/",
    "src/theme/",
    "src/tokens/",
    "styles/tokens",
    "tokens/",
    "generated/",
)

STACK_RULES: dict[str, list[Rule]] = {
    "web": [
        Rule(
            "raw-hex-color",
            "P2",
            re.compile(r"(?:color|background|border|fill|stroke)[^;\n]*#[0-9A-Fa-f]{3,8}\b"),
            (".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".css", ".scss", ".html"),
            "Hardcoded hex color outside design token definitions.",
            "Semantic color token (CSS var / theme color)",
        ),
        Rule(
            "tailwind-arbitrary-color",
            "P2",
            re.compile(r"\b(?:bg|text|border|ring|fill|stroke)-\[#(?:[0-9A-Fa-f]{3,8})\]"),
            (".tsx", ".jsx", ".vue", ".svelte", ".html", ".astro"),
            "Tailwind arbitrary hex color bypasses semantic theme tokens.",
            "Semantic Tailwind color token",
        ),
        Rule(
            "tailwind-arbitrary-spacing-or-type",
            "P3",
            re.compile(r"\b(?:text|rounded|p|px|py|m|mx|my|gap)-\[[0-9]+(?:px|rem)\]"),
            (".tsx", ".jsx", ".vue", ".svelte", ".html", ".astro"),
            "Tailwind arbitrary pixel/rem value bypasses design-system scale.",
            "Design-system spacing/typography/radius scale token",
        ),
        Rule(
            "sub-11px-text",
            "P1",
            re.compile(r"font-size\s*:\s*(?:[1-9]|10)px\b|\btext-\[(?:[1-9]|10)px\]"),
            (".tsx", ".jsx", ".vue", ".svelte", ".css", ".scss", ".html", ".astro"),
            "Sub-11px text size harms legibility and accessibility.",
            "Canonical caption/label typography token (>= 11px)",
        ),
        Rule(
            "hardcoded-light-surface",
            "P2",
            re.compile(r"\b(?:bg-white|text-black|bg-\[#fff(?:fff)?\]|text-\[#000(?:000)?\])\b"),
            (".tsx", ".jsx", ".vue", ".svelte", ".html", ".astro"),
            "Hardcoded white/black utility may break Dark Mode without semantic token pairing.",
            "Semantic surface/foreground token",
        ),
        Rule(
            "legacy-numbered-component",
            "P1",
            re.compile(r"<(?:[A-Z][A-Za-z]*(?:Button|Input|Field|Card|Modal|Sheet|Dialog|Badge|Tab)[2-9])\b"),
            (".tsx", ".jsx", ".vue", ".svelte", ".astro"),
            "Numbered component variant indicates duplicated UI instead of canonical shared component.",
            "Canonical shared component",
        ),
    ],
    "android": [
        Rule(
            "raw-hex-color",
            "P2",
            re.compile(r"#[0-9A-Fa-f]{6,8}\b|Color\(\s*0x[0-9A-Fa-f]{6,8}\s*\)"),
            (".kt", ".xml"),
            "Raw hex color literal outside design-system tokens.",
            "Semantic theme color token",
        ),
        Rule(
            "hardcoded-bw",
            "P1",
            re.compile(r"@android:color/(?:black|white)|@color/(?:black|white)\b|Color\.(?:Black|White)\b"),
            (".kt", ".xml"),
            "Hardcoded Black/White literal breaks Dark Mode adaptation.",
            "Semantic surface/onSurface theme token",
        ),
        Rule(
            "sub-11sp-text",
            "P1",
            re.compile(r'android:textSize="(?:[1-9]|10)sp"|\b(?:[1-9]|10)\.sp\b'),
            (".kt", ".xml"),
            "Sub-11sp font size fails legibility floor.",
            "Canonical typography token (>= 11sp)",
        ),
        Rule(
            "dp-for-text-size",
            "P1",
            re.compile(r'android:textSize="[0-9]+dp"|\bfontSize\s*=\s*[0-9]+\.dp\b'),
            (".kt", ".xml"),
            "Using dp instead of sp defeats Android system font scaling.",
            "sp typography token",
        ),
        Rule(
            "legacy-m2-theme",
            "P2",
            re.compile(r"Theme\.MaterialComponents|Theme\.Design\.Light"),
            (".xml",),
            "Legacy Material 2 theme reference in Material 3 codebase.",
            "Canonical Material 3 / Design System theme",
        ),
        Rule(
            "legacy-numbered-component",
            "P1",
            re.compile(r"\b[A-Z][A-Za-z]*(?:Button|Field|Input|Card|Modal|Sheet|Dialog)[2-9]\b"),
            (".kt",),
            "Numbered duplicate composable/view instead of canonical shared component.",
            "Canonical shared component",
        ),
    ],
    "ios": [
        Rule(
            "raw-rgb-or-hex",
            "P2",
            re.compile(r"Color\(\s*red:|Color\(\s*hex:|UIColor\(\s*red:"),
            (".swift",),
            "Raw RGB/hex color literal outside design-system tokens.",
            "Semantic color token",
        ),
        Rule(
            "hardcoded-bw",
            "P1",
            re.compile(r"\b(?:Color\.black|Color\.white|UIColor\.black|UIColor\.white)\b"),
            (".swift",),
            "Hardcoded black/white literal breaks Dark Mode adaptation.",
            "Semantic surface/label color token",
        ),
        Rule(
            "sub-11pt-text",
            "P1",
            re.compile(r"\.font\(\.system\(size:\s*(?:[1-9]|10)(?:\.0)?\b"),
            (".swift",),
            "Sub-11pt fixed system font size fails legibility & Dynamic Type.",
            "Dynamic Type typography token (>= 11pt)",
        ),
        Rule(
            "fixed-system-font",
            "P2",
            re.compile(r"\.font\(\.system\(size:\s*[0-9]+"),
            (".swift",),
            "Fixed point size defeats Dynamic Type accessibility scaling.",
            "Semantic text style / Dynamic Type token",
        ),
        Rule(
            "screen-bounds-hack",
            "P1",
            re.compile(r"UIScreen\.main\.bounds"),
            (".swift",),
            "UIScreen.main.bounds breaks adaptivity across iPad, split view, and Dynamic Island.",
            "GeometryReader / adaptive layout / containerRelativeFrame",
        ),
        Rule(
            "legacy-numbered-component",
            "P1",
            re.compile(r"\b[A-Z][A-Za-z]*(?:Button|Field|Input|Card|Modal|Sheet|Dialog)[2-9]\b"),
            (".swift",),
            "Numbered duplicate SwiftUI/UIKit component instead of canonical shared component.",
            "Canonical shared component",
        ),
    ],
    "react-native": [
        Rule(
            "raw-hex-color",
            "P2",
            re.compile(r"(?:color|backgroundColor|borderColor|shadowColor|tintColor)\s*:\s*['\"]#[0-9A-Fa-f]{3,8}['\"]"),
            (".tsx", ".jsx", ".ts", ".js"),
            "Hardcoded hex color in React Native style outside theme tokens.",
            "Semantic theme color token",
        ),
        Rule(
            "sub-11px-text",
            "P1",
            re.compile(r"\bfontSize\s*:\s*(?:[1-9]|10)\b"),
            (".tsx", ".jsx", ".ts", ".js"),
            "Sub-11pt fontSize fails mobile legibility floor.",
            "Canonical typography token (>= 11)",
        ),
        Rule(
            "dimensions-get-window",
            "P2",
            re.compile(r"Dimensions\.get\(['\"](?:window|screen)['\"]\)"),
            (".tsx", ".jsx", ".ts", ".js"),
            "Static Dimensions.get() does not react to orientation or split-screen changes.",
            "useWindowDimensions() / flex layout",
        ),
        Rule(
            "legacy-numbered-component",
            "P1",
            re.compile(r"<(?:[A-Z][A-Za-z]*(?:Button|Input|Field|Card|Modal|Sheet|Dialog)[2-9])\b"),
            (".tsx", ".jsx"),
            "Numbered duplicate RN component instead of canonical shared component.",
            "Canonical shared component",
        ),
    ],
    "flutter": [
        Rule(
            "raw-hex-color",
            "P2",
            re.compile(r"\bColor\(\s*0x[0-9A-Fa-f]{8}\s*\)"),
            (".dart",),
            "Hardcoded Color(0x...) outside ThemeData / ThemeExtension tokens.",
            "Theme.of(context).colorScheme / DS token",
        ),
        Rule(
            "hardcoded-bw",
            "P1",
            re.compile(r"\bColors\.(?:black|white)(?:[0-9]{2})?\b"),
            (".dart",),
            "Hardcoded Colors.black/white breaks Dark Mode adaptation.",
            "colorScheme.surface / onSurface token",
        ),
        Rule(
            "sub-11px-text",
            "P1",
            re.compile(r"\bfontSize\s*:\s*(?:[1-9]|10)(?:\.0)?\b"),
            (".dart",),
            "Sub-11 fontSize fails legibility floor.",
            "Theme.of(context).textTheme token (>= 11)",
        ),
        Rule(
            "legacy-numbered-component",
            "P1",
            re.compile(r"\b[A-Z][A-Za-z]*(?:Button|Field|Input|Card|Modal|Sheet|Dialog)[2-9]\b"),
            (".dart",),
            "Numbered duplicate widget instead of canonical shared component.",
            "Canonical shared widget",
        ),
    ],
}


def detect_stack(repo_path: Path) -> str:
    if (repo_path / "pubspec.yaml").exists():
        return "flutter"
    if (repo_path / "settings.gradle.kts").exists() or (repo_path / "settings.gradle").exists() or (repo_path / "gradlew").exists():
        return "android"
    if any(repo_path.glob("*.xcodeproj")) or any(repo_path.glob("*.xcworkspace")) or (repo_path / "Package.swift").exists():
        return "ios"
    pkg = repo_path / "package.json"
    if pkg.exists():
        try:
            text = pkg.read_text(encoding="utf-8", errors="ignore")
            if '"react-native"' in text or '"expo"' in text:
                return "react-native"
        except OSError:
            pass
        return "web"
    return "web"


def is_excluded(rel_path: str, extra_excludes: list[str]) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    if any(seg in norm.split("/") for seg in ("test", "tests", "__tests__", "androidtest", "uitests", "mocks", "fixtures", "stories", "storybook")):
        return True
    if any(norm.endswith(suf) for suf in (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx", ".stories.tsx", "test.kt", "tests.swift")):
        return True
    for pat in (*DEFAULT_DESIGN_SYSTEM_PATHS, *extra_excludes):
        if pat.lower() in norm:
            return True
    return False


def list_target_files(repo: Path, exts: set[str], changed_only: bool, extra_excludes: list[str]) -> list[Path]:
    if changed_only:
        res = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            capture_output=True, text=True, check=False,
        )
        out: list[Path] = []
        for line in res.stdout.splitlines():
            if len(line) < 4:
                continue
            rel = line[3:].strip().split(" -> ")[-1].strip('"')
            p = repo / rel
            if p.is_file() and p.suffix in exts and not is_excluded(rel, extra_excludes):
                out.append(p)
        return out

    out = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        dp = Path(dirpath)
        for fname in filenames:
            p = dp / fname
            if p.suffix not in exts:
                continue
            rel = str(p.relative_to(repo))
            if not is_excluded(rel, extra_excludes):
                out.append(p)
    return out


def is_comment_line(line: str) -> bool:
    s = line.strip()
    return (
        s.startswith("//")
        or s.startswith("/*")
        or s.startswith("*")
        or s.startswith("<!--")
        or s.startswith("# ")
    )


def build_rules(stack: str, config: dict[str, Any]) -> list[Rule]:
    rules = list(STACK_RULES.get(stack, STACK_RULES["web"]))
    for cr in config.get("customRules", []):
        if cr.get("stack") and cr["stack"] != stack:
            continue
        rules.append(
            Rule(
                name=cr["name"],
                severity=cr.get("severity", "P2"),
                pattern=re.compile(cr["pattern"], re.I if cr.get("ignoreCase") else 0),
                exts=tuple(cr.get("exts", [".tsx", ".jsx", ".ts", ".kt", ".xml", ".swift", ".dart", ".css"])),
                message=cr.get("message", f"Matched custom drift rule '{cr['name']}'."),
                expected_component=cr.get("expectedComponent", ""),
            )
        )
    banned = config.get("bannedComponents", [])
    if banned:
        pat = re.compile(r"\b(?:" + "|".join(re.escape(b["name"]) for b in banned) + r")\b")
        expected_map = {b["name"]: b.get("replaceWith", "Canonical shared component") for b in banned}
        all_exts = (".tsx", ".jsx", ".ts", ".vue", ".svelte", ".kt", ".xml", ".swift", ".dart")
        rules.append(
            Rule(
                name="banned-legacy-component",
                severity="P1",
                pattern=pat,
                exts=all_exts,
                message="Deprecated or legacy component used instead of canonical shared component.",
                expected_component=json.dumps(expected_map),
            )
        )
    return rules


def parse_repo_arg(raw: str) -> tuple[str, str, Path]:
    parts = raw.split(":", 2)
    if len(parts) == 1:
        p = Path(parts[0]).expanduser().resolve()
        stack = detect_stack(p)
        return stack, stack, p
    if len(parts) == 2:
        first, path_str = parts
        p = Path(path_str).expanduser().resolve()
        if first in ("auto", ""):
            stack = detect_stack(p)
            return stack, stack, p
        if first in STACK_RULES:
            return first, first, p
        stack = detect_stack(p)
        return first, stack, p
    plat_id, stack, path_str = parts
    p = Path(path_str).expanduser().resolve()
    if stack in ("auto", ""):
        stack = detect_stack(p)
    return plat_id, stack, p


def scan_repo(
    platform_id: str,
    stack: str,
    repo: Path,
    rules: list[Rule],
    changed_only: bool,
    extra_excludes: list[str],
    max_per_file_rule: int = 8,
) -> tuple[list[Finding], int]:
    exts = {e for r in rules for e in r.exts}
    files = list_target_files(repo, exts, changed_only, extra_excludes)
    findings: list[Finding] = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = str(f.relative_to(repo)).replace("\\", "/")
        file_rule_hits: Counter[str] = Counter()
        for idx, line in enumerate(text.splitlines(), 1):
            if is_comment_line(line):
                continue
            for rule in rules:
                if f.suffix not in rule.exts:
                    continue
                m = rule.pattern.search(line)
                if not m:
                    continue
                file_rule_hits[rule.name] += 1
                if file_rule_hits[rule.name] > max_per_file_rule:
                    continue
                expected = rule.expected_component
                msg = rule.message
                if rule.name == "banned-legacy-component":
                    try:
                        emap = json.loads(expected)
                        matched = m.group(0)
                        expected = emap.get(matched, "Canonical shared component")
                        msg = f"Uses banned/legacy component '{matched}' instead of '{expected}'."
                    except Exception:
                        pass
                findings.append(
                    Finding(
                        platform=platform_id,
                        stack=stack,
                        repo=str(repo),
                        severity=rule.severity,
                        rule=rule.name,
                        message=msg,
                        file=rel,
                        line=idx,
                        snippet=line.strip()[:140],
                        expectedComponent=expected,
                    )
                )
    return findings, len(files)


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-repo & multi-stack design-system drift auditor.")
    parser.add_argument(
        "--repo",
        action="append",
        default=[],
        help="Target repo as 'path', 'stack:path', or 'platformId:stack:path' (repeatable). Stacks: web, android, ios, react-native, flutter, auto.",
    )
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON config with repos, excludePaths, bannedComponents, customRules.")
    parser.add_argument("--changed", action="store_true", help="Scan only git-modified files (CI ratchet mode; exits 1 on findings).")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Write structured JSON report to this path.")
    args = parser.parse_args()

    config: dict[str, Any] = {}
    if args.config and args.config.exists():
        config = json.loads(args.config.read_text(encoding="utf-8"))

    targets: list[tuple[str, str, Path]] = []
    for raw in args.repo:
        targets.append(parse_repo_arg(raw))
    for cfg_repo in config.get("repos", []):
        p = Path(cfg_repo["path"]).expanduser().resolve()
        stack = cfg_repo.get("stack") or detect_stack(p)
        plat = cfg_repo.get("platform") or stack
        targets.append((plat, stack, p))

    if not targets:
        cwd = Path.cwd().resolve()
        st = detect_stack(cwd)
        targets.append((st, st, cwd))

    extra_excludes = list(config.get("excludePaths", []))
    all_findings: list[Finding] = []
    repo_summaries: list[dict[str, Any]] = []

    mode = "CHANGED FILES ONLY (CI Ratchet)" if args.changed else "FULL REPO BASELINE"
    print(f"Design Atlas — Component & Token Drift Audit [{mode}]\n")

    for plat_id, stack, repo in targets:
        if not repo.exists():
            print(f"[SKIP] {plat_id} ({stack}): path not found -> {repo}", file=sys.stderr)
            continue
        rules = build_rules(stack, config)
        findings, scanned = scan_repo(plat_id, stack, repo, rules, args.changed, extra_excludes)
        all_findings.extend(findings)

        by_rule: Counter[str] = Counter(f.rule for f in findings)
        by_sev: Counter[str] = Counter(f.severity for f in findings)
        samples: dict[str, list[str]] = defaultdict(list)
        for f in findings:
            if len(samples[f.rule]) < 3:
                samples[f.rule].append(f"{f.file}:{f.line}")

        repo_summaries.append({
            "platform": plat_id,
            "stack": stack,
            "repo": str(repo),
            "filesScanned": scanned,
            "totalFindings": len(findings),
            "bySeverity": dict(by_sev),
            "byRule": dict(by_rule),
        })

        print(f"=== {plat_id} [{stack}] — {repo.name} ({scanned} files scanned, {len(findings)} findings) ===")
        if not findings:
            print("  Clean! Zero automated drift findings.\n")
        else:
            for rule_name, cnt in by_rule.most_common():
                ex = ", ".join(samples[rule_name])
                print(f"  {cnt:5d}  {rule_name:<34s}  e.g. {ex}")
            print()

    if args.json_out:
        payload = {
            "mode": "changed" if args.changed else "baseline",
            "summary": {
                "reposScanned": len(repo_summaries),
                "totalFindings": len(all_findings),
                "bySeverity": dict(Counter(f.severity for f in all_findings)),
                "byRule": dict(Counter(f.rule for f in all_findings)),
            },
            "repos": repo_summaries,
            "findings": [asdict(f) for f in all_findings],
        }
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Wrote JSON report -> {args.json_out}")

    if args.changed and all_findings:
        print(f"FAILED: {len(all_findings)} drift finding(s) in changed files.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
