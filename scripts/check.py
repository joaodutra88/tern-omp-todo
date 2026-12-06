#!/usr/bin/env python3
"""Validate tern-omp-todo before a pull request.

    python scripts/check.py          # manifest, changelog, Luau syntax, layouts, CSS, links (no Tern needed; CI runs it)
    python scripts/check.py --tern   # also pass each sheet through Tern's parser, reload the plugin in your Tern, read its log

Needs the Luau CLI (luau-compile) on PATH, or LUAU_DIR pointing at the folder that has it.
Download: https://github.com/luau-lang/luau/releases/latest
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ID = "omp-todo"
# Tern's CSS engine rejects these and logs a style sheet error. Measured in Tern 0.9.43 with `tern ctl css`;
# --tern passes every sheet through the real parser and catches the rest.
BAD_CSS = {
    "text-shadow": r"(?<![\w-])text-shadow\s*:",
    "rem unit": r"(?<![\w-])(?:\d+\.?\d*|\.\d+)rem\b",
    "@property": r"@property\b",
    "@starting-style": r"@starting-style\b",
    "linear()": r"(?<![\w-])linear\(",
}
# Every rule must start inside omp's activity row or its todo, so the plugin never restyles another checklist.
SCOPES = ("omp.hud.activity", "omp.hud.todo")
DOCS = ["README.md", "CONTRIBUTING.md", "AGENTS.md"]

failures: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"\n     {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def tool(name: str) -> str | None:
    folder = os.environ.get("LUAU_DIR")
    if folder:
        for candidate in (name, name + ".exe"):
            path = Path(folder) / candidate
            if path.exists():
                return str(path)
    return shutil.which(name)


def run(argv: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", **kw)


def check_manifest() -> None:
    fields = tomllib.loads((ROOT / "plugin.toml").read_text(encoding="utf-8"))
    missing = [k for k in ("schema", "id", "name", "version", "window") if k not in fields]
    step("plugin.toml has schema, id, name, version, window", not missing, f"missing: {missing}")
    step(f"plugin.toml id is {PLUGIN_ID}", fields.get("id") == PLUGIN_ID, f"id = {fields.get('id')}")
    entry = fields.get("window", "")
    step("plugin.toml window file exists", bool(entry) and (ROOT / entry).exists(), f"window = {entry}")


def check_changelog() -> None:
    version = tomllib.loads((ROOT / "plugin.toml").read_text(encoding="utf-8")).get("version", "")
    log = ROOT / "CHANGELOG.md"
    notes = log.read_text(encoding="utf-8") if log.exists() else ""
    # CI publishes this section as the release notes, so a version bump without it would ship empty notes.
    step(f"CHANGELOG.md has a section for {version}", bool(re.search(rf"^## {re.escape(version)}\s*$", notes, re.M)))


def check_luau() -> None:
    compile_bin = tool("luau-compile")
    if not compile_bin:
        step("Luau CLI found (luau-compile)", False, "install it or set LUAU_DIR; see the top of this file")
        return
    res = run([compile_bin, "--null", "window.luau"])
    step("Luau syntax (luau-compile --null)", res.returncode == 0, (res.stderr or res.stdout).strip())


def check_layouts() -> None:
    text = (ROOT / "window.luau").read_text(encoding="utf-8")
    block = re.search(r"^local LAYOUTS\s*=\s*\{(.*?)^\}", text, re.M | re.S)
    if not block:
        step("window.luau defines LAYOUTS", False, "no `local LAYOUTS = {` ... `}` block")
        return
    ids = set(re.findall(r'\bid\s*=\s*"([^"]+)"', block[1]))
    sheets = {p.stem for p in (ROOT / "css").glob("*.css")} - {"base"}
    step("every layout in LAYOUTS has a css/<id>.css", not ids - sheets, f"missing: {sorted(ids - sheets)}")
    step("every css/*.css other than base.css is a layout", not sheets - ids, f"not in LAYOUTS: {sorted(sheets - ids)}")
    default = (re.search(r'^local DEFAULT_LAYOUT\s*=\s*"([^"]+)"', text, re.M) or [None, ""])[1]
    step("DEFAULT_LAYOUT is in LAYOUTS", default in ids, f"DEFAULT_LAYOUT = {default!r}")


def split_top(text: str, sep: str) -> list[str]:
    """Split on sep outside parentheses and brackets, so `:is(a, b)` stays whole."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == sep and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return parts


def selectors(css: str) -> list[str]:
    """The top-level selectors of a sheet, looking into @media and @layer. Nested rules inherit their parent's scope."""
    found, i, prelude_start = [], 0, 0
    while i < len(css):
        ch = css[i]
        if ch == "{":
            prelude = css[prelude_start:i].strip()
            depth, j = 1, i + 1
            while j < len(css) and depth:
                depth += {"{": 1, "}": -1}.get(css[j], 0)
                j += 1
            if prelude.startswith(("@media", "@layer")):
                found += selectors(css[i + 1 : j - 1])
            elif not prelude.startswith("@"):
                found += [s.strip() for s in split_top(prelude, ",")]
            i = prelude_start = j
            continue
        if ch in ";}":
            prelude_start = i + 1
        i += 1
    return found


def scoped(selector: str) -> bool:
    return any(re.match(rf"""\[data-role=(['"]){re.escape(s)}\1\]""", selector) for s in SCOPES)


def check_css() -> None:
    for sheet in sorted((ROOT / "css").glob("*.css")):
        name = sheet.relative_to(ROOT).as_posix()
        css = re.sub(r"/\*.*?\*/", "", sheet.read_text(encoding="utf-8"), flags=re.S)
        hits = [label for label, pattern in BAD_CSS.items() if re.search(pattern, css)]
        step(f"{name}: CSS avoids what Tern rejects", not hits, ", ".join(hits))
        loose = [s for s in selectors(css) if not scoped(s)]
        step(
            f"{name}: every selector starts with [data-role='omp.hud.activity'] or [data-role='omp.hud.todo']",
            not loose,
            "\n     ".join(loose[:5]),
        )


def check_links() -> None:
    for doc in DOCS:
        path = ROOT / doc
        if not path.exists():
            step(f"{doc} exists", False)
            continue
        text = path.read_text(encoding="utf-8")
        # Code shows commands and examples, not links.
        text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        targets = re.findall(r"\]\(\s*<?([^)\s>]+)", text)
        targets += re.findall(r"""\b(?:src|href)\s*=\s*["']([^"']+)["']""", text)
        targets += re.findall(r"^\s*\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", text, re.M)
        broken = []
        for target in targets:
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "//")):
                continue
            rel = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
            if rel and not (ROOT / rel.lstrip("/") if rel.startswith("/") else path.parent / rel).exists():
                broken.append(target)
        step(f"{doc}: relative links and images point at files that exist", not broken, ", ".join(broken))


def tern_log() -> Path | None:
    if os.environ.get("TERN_LOG"):
        return Path(os.environ["TERN_LOG"])
    local = os.environ.get("LOCALAPPDATA")
    path = Path(local) / "Tern" / "Logs" / "tern.log" if local else None
    return path if path and path.exists() else None


def check_tern_parser() -> None:
    """Load every sheet into a headless Tern and read its parser's errors, which the static list can't cover."""
    out = Path(tempfile.mkdtemp(prefix="omp-todo-check-"))
    proc = subprocess.Popen(
        ["tern", "serve", "--control", "0", "--out", str(out)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
    )
    try:
        assert proc.stdout
        port = None
        for line in proc.stdout:
            if line.startswith("{") and '"control"' in line:
                port = str(json.loads(line)["control"]["port"])
                break
        if not port:
            step("tern serve started", False, "it exited before it was ready")
            return
        # serve keeps logging to this pipe, and blocks once nobody reads it.
        threading.Thread(target=lambda: all(True for _ in proc.stdout), daemon=True).start()
        for sheet in sorted((ROOT / "css").glob("*.css")):
            name = sheet.relative_to(ROOT).as_posix()
            res = run(["tern", "ctl", "--control", port, "css", f"{PLUGIN_ID}-{sheet.stem}", str(sheet)], timeout=60)
            try:
                reply = json.loads(res.stdout or res.stderr)
            except ValueError:
                reply = {}
            if not reply.get("ok"):
                step(f"{name}: Tern's parser accepts every rule", False, (res.stdout or res.stderr).strip()[:300])
                continue
            errors = [f"{name}:{e['line']}:{e['column']}: {e['message']}" for e in reply.get("errors", [])]
            step(f"{name}: Tern's parser accepts every rule", not errors, "\n     ".join(errors))
        run(["tern", "ctl", "--control", port, "quit"], timeout=60)
        proc.wait(timeout=30)
    finally:
        if proc.poll() is None:
            proc.kill()
        shutil.rmtree(out, ignore_errors=True)


def check_tern() -> None:
    if not shutil.which("tern"):
        step("tern CLI found", False, "the --tern check needs Tern installed")
        return
    check_tern_parser()
    log = tern_log()
    start = log.stat().st_size if log else 0
    run(["tern", "plugin", "reload", PLUGIN_ID], timeout=60)
    time.sleep(5)  # windows reload the window half when the daemon's catalog reaches them
    res = run(["tern", "plugin", "list", "--json"], timeout=60)
    try:
        plugins = json.loads(res.stdout)["plugins"]
    except (ValueError, KeyError):
        step("tern plugin list --json", False, res.stdout[:300] + res.stderr[:300])
        return
    mine = next((p for p in plugins if p.get("id") == PLUGIN_ID), None)
    step(f"Tern loaded {PLUGIN_ID} (link or install it first)", mine is not None)
    if mine:
        step(f"{PLUGIN_ID} status is ready", mine.get("status") == "ready", f"status = {mine.get('status')}")
    if not log:
        print("skip Tern log not found; set TERN_LOG to read it")
        return
    # The catalog is the host's: a window entry that fails, or a sheet with CSS errors, shows only in the window's log.
    with log.open(encoding="utf-8", errors="replace") as f:
        f.seek(start)
        lines = [l.rstrip() for l in f if PLUGIN_ID in l and re.search(r"\b(WARN|ERROR)\b", l)]
    step("no warnings or errors in Tern's log since reload", not lines, "\n     ".join(lines[:5]))


def main() -> int:
    check_manifest()
    check_changelog()
    check_luau()
    check_layouts()
    check_css()
    check_links()
    if "--tern" in sys.argv:
        check_tern()
    print(f"\n{len(failures)} failed" if failures else "\nall checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
