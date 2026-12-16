#!/usr/bin/env python3
"""One-way Notion-to-Git skills publisher.

Reads rows with Status == "Published" from the Notion Skills Registry database,
renders each page to Markdown, validates char limits and unslop rules, writes
skills/<slug>/SKILL.md into ~/Desktop/Projects/skills, optionally commits/pushes/PRs,
optionally syncs real files (no symlinks) to pro + mini skill directories, and
writes Published SHA + Last Published back to Notion.

Stdlib only. Auth via NOTION_TOKEN env var (preferred: doppler run --project
agent-stack --config prd -- ...) with fallback to Doppler CLI subprocess.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

NOTION_API_BASE = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"
DEFAULT_SKILLS_DB_ID = "438272b5-6797-8138-9744-ee41d373bdd2"
DEFAULT_CHAR_LIMIT = 3500
DEFAULT_MINI_HOST = os.environ.get("SKILLS_MINI_HOST", "mini")
DOPPLER_PROJECT = "agent-stack"
DOPPLER_CONFIG = "prd"

GENERATED_COMMENT_RE = re.compile(
    r"^<!--\s*GENERATED FROM NOTION\b.*?-->\s*\n?", re.MULTILINE
)

# Banned AI-slop words (checked in prose outside YAML frontmatter & fenced code blocks).
# Exempt for slug == "unslop" since that skill documents banned words.
BANNED_SLOP_WORDS = (
    "delve",
    "delving",
    "tapestry",
    "leverage",
    "leveraging",
    "seamless",
    "seamlessly",
    "robust",
    "elevate",
    "elevating",
    "game-changer",
    "paradigm",
    "synergy",
    "holistic",
    "multifaceted",
    "testament",
    "pivotal",
    "foster",
    "fostering",
    "streamline",
    "cutting-edge",
)
BANNED_SLOP_WORD_RE = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in BANNED_SLOP_WORDS) + r")\b",
    re.IGNORECASE,
)
BANNED_SLOP_PHRASES = (
    (
        "not-just-its",
        re.compile(r"\bnot\s+just\b[^.\n]{1,80},?\s*(?:it['’]s|it\s+is)\b", re.IGNORECASE),
    ),
    (
        "not-only-but-also",
        re.compile(r"\bnot\s+only\b[^.\n]{1,80}\bbut\s+also\b", re.IGNORECASE),
    ),
)
MAX_EM_DASHES = 2


class PublishError(RuntimeError):
    """Raised on validation, Notion API, git, or sync failures."""


# ---------------------------------------------------------------------------
# Auth (Doppler / env only; never Keychain, never logged, never in argv)
# ---------------------------------------------------------------------------


def get_notion_token() -> str:
    """Return NOTION_TOKEN from environment or Doppler CLI without logging it."""
    token = os.environ.get("NOTION_TOKEN", "").strip()
    if token:
        return token

    doppler_bin = shutil.which("doppler") or "/usr/local/bin/doppler"
    if not os.path.exists(doppler_bin):
        raise PublishError(
            "NOTION_TOKEN not set and doppler CLI not found. Run with:\n"
            f"  doppler run --project {DOPPLER_PROJECT} --config {DOPPLER_CONFIG} -- "
            "python3 scripts/publish_from_notion.py ..."
        )

    proc = subprocess.run(
        [
            doppler_bin,
            "secrets",
            "get",
            "NOTION_TOKEN",
            "--project",
            DOPPLER_PROJECT,
            "--config",
            DOPPLER_CONFIG,
            "--plain",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    token = (proc.stdout or "").strip()
    if proc.returncode != 0 or not token:
        raise PublishError(
            "Failed to read NOTION_TOKEN from Doppler "
            f"({DOPPLER_PROJECT}/{DOPPLER_CONFIG}). Run:\n"
            f"  doppler run --project {DOPPLER_PROJECT} --config {DOPPLER_CONFIG} -- "
            "python3 scripts/publish_from_notion.py ..."
        )
    return token


# ---------------------------------------------------------------------------
# Minimal Notion REST client (stdlib urllib)
# ---------------------------------------------------------------------------


class NotionClient:
    def __init__(self, token: str, timeout: int = 30) -> None:
        self._token = token
        self._timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        retries: int = 3,
    ) -> dict[str, Any]:
        url = f"{NOTION_API_BASE}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Notion-Version": NOTION_VERSION,
            "Accept": "application/json",
        }
        if data is not None:
            headers["Content-Type"] = "application/json"

        last_err: Exception | None = None
        for attempt in range(retries + 1):
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as exc:
                body = ""
                try:
                    body = exc.read().decode("utf-8", errors="replace")
                except Exception:
                    pass
                if exc.code == 429 and attempt < retries:
                    retry_after = float(exc.headers.get("Retry-After", "1.5") or 1.5)
                    time.sleep(min(retry_after, 10.0))
                    continue
                if exc.code >= 500 and attempt < retries:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise PublishError(
                    f"Notion API {method} {path} failed (HTTP {exc.code}): {body[:400]}"
                ) from exc
            except urllib.error.URLError as exc:
                last_err = exc
                if attempt < retries:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                raise PublishError(f"Notion API {method} {path} network error: {exc}") from exc

        raise PublishError(f"Notion API {method} {path} failed: {last_err}")

    def get_database(self, db_id: str) -> dict[str, Any]:
        return self.request("GET", f"/databases/{db_id}")

    def query_published_rows(self, db_id: str, status_prop_type: str) -> list[dict[str, Any]]:
        """Query all rows where Status == 'Published' with full cursor pagination."""
        filter_key = "status" if status_prop_type == "status" else "select"
        rows: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            body: dict[str, Any] = {
                "page_size": 100,
                "filter": {
                    "property": "Status",
                    filter_key: {"equals": "Published"},
                },
            }
            if cursor:
                body["start_cursor"] = cursor
            resp = self.request("POST", f"/databases/{db_id}/query", body)
            rows.extend(resp.get("results", []))
            if not resp.get("has_more"):
                break
            cursor = resp.get("next_cursor")
            if not cursor:
                break
        return rows

    def get_block_children_recursive(self, block_id: str) -> list[dict[str, Any]]:
        """Fetch all child blocks with pagination, recursing into nested blocks."""
        blocks: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            qs = "?page_size=100"
            if cursor:
                qs += f"&start_cursor={urllib.parse.quote(cursor)}"
            resp = self.request("GET", f"/blocks/{block_id}/children{qs}")
            batch = resp.get("results", [])
            for blk in batch:
                btype = blk.get("type", "")
                if blk.get("has_children") and btype not in ("child_page", "child_database"):
                    blk["_children"] = self.get_block_children_recursive(blk["id"])
                else:
                    blk["_children"] = []
                blocks.append(blk)
            if not resp.get("has_more"):
                break
            cursor = resp.get("next_cursor")
            if not cursor:
                break
        return blocks

    def update_page_properties(self, page_id: str, properties: dict[str, Any]) -> dict[str, Any]:
        return self.request("PATCH", f"/pages/{page_id}", {"properties": properties})


# ---------------------------------------------------------------------------
# Notion property extraction & Markdown rendering
# ---------------------------------------------------------------------------


def _plain_text(rich_text: list[dict[str, Any]] | None) -> str:
    if not rich_text:
        return ""
    return "".join(seg.get("plain_text", "") for seg in rich_text)


def extract_prop_str(props: dict[str, Any], name: str) -> str:
    prop = props.get(name)
    if not prop:
        return ""
    ptype = prop.get("type")
    if ptype == "title":
        return _plain_text(prop.get("title")).strip()
    if ptype == "rich_text":
        return _plain_text(prop.get("rich_text")).strip()
    if ptype == "select":
        sel = prop.get("select")
        return (sel.get("name", "") if isinstance(sel, dict) else "").strip()
    if ptype == "status":
        st = prop.get("status")
        return (st.get("name", "") if isinstance(st, dict) else "").strip()
    if ptype == "number":
        val = prop.get("number")
        return "" if val is None else str(val)
    if ptype == "url":
        return (prop.get("url") or "").strip()
    if ptype == "formula":
        f = prop.get("formula") or {}
        ft = f.get("type")
        val = f.get(ft)
        return "" if val is None else str(val).strip()
    return ""


def extract_prop_int(props: dict[str, Any], name: str, default: int) -> int:
    prop = props.get(name)
    if not prop:
        return default
    ptype = prop.get("type")
    if ptype == "number" and prop.get("number") is not None:
        return int(prop["number"])
    raw = extract_prop_str(props, name)
    if raw:
        try:
            return int(float(raw))
        except ValueError:
            return default
    return default


def render_rich_text(rich_text: list[dict[str, Any]] | None) -> str:
    """Render Notion rich_text array with inline bold/italic/code/strikethrough/links."""
    if not rich_text:
        return ""
    parts: list[str] = []
    for seg in rich_text:
        text = seg.get("plain_text", "")
        if not text:
            continue
        ann = seg.get("annotations") or {}
        href = seg.get("href") or (seg.get("text") or {}).get("link", {}).get("url") if isinstance((seg.get("text") or {}).get("link"), dict) else seg.get("href")

        # Preserve leading/trailing whitespace outside emphasis markers.
        lead = len(text) - len(text.lstrip(" "))
        trail = len(text) - len(text.rstrip(" "))
        core = text.strip(" ")
        if not core:
            parts.append(text)
            continue

        if ann.get("code"):
            # Escape backticks inside inline code by using double backticks if needed.
            if "`" in core:
                core = f"`` {core} ``"
            else:
                core = f"`{core}`"
        else:
            if ann.get("bold"):
                core = f"**{core}**"
            if ann.get("italic"):
                core = f"*{core}*"
            if ann.get("strikethrough"):
                core = f"~~{core}~~"

        if href:
            core = f"[{core}]({href})"

        parts.append((" " * lead) + core + (" " * trail))
    return "".join(parts)


def _is_empty_block(blk: dict[str, Any]) -> bool:
    btype = blk.get("type", "")
    if btype == "paragraph":
        return not _plain_text((blk.get("paragraph") or {}).get("rich_text")).strip() and not blk.get("_children")
    return False


def _try_extract_verbatim_code_skill(blocks: list[dict[str, Any]]) -> str | None:
    """If the page stores the SKILL.md inside a single code block with YAML frontmatter,
    return that code block verbatim (ignoring empty spacer paragraphs)."""
    non_empty = [b for b in blocks if not _is_empty_block(b)]
    if len(non_empty) == 1 and non_empty[0].get("type") == "code":
        raw = _plain_text((non_empty[0].get("code") or {}).get("rich_text"))
        if raw.lstrip("\ufeff").startswith("---\n") or raw.lstrip("\ufeff").startswith("---\r\n"):
            return raw.replace("\r\n", "\n").strip() + "\n"
    return None


def _render_blocks(blocks: list[dict[str, Any]], indent: int = 0) -> str:
    """Render Notion blocks recursively to clean Markdown."""
    out_lines: list[str] = []
    prefix = "  " * indent
    numbered_counter = 0

    for idx, blk in enumerate(blocks):
        btype = blk.get("type", "")
        data = blk.get(btype) or {}
        children = blk.get("_children") or []

        if btype != "numbered_list_item":
            numbered_counter = 0

        if btype == "paragraph":
            text = render_rich_text(data.get("rich_text")).rstrip()
            if text:
                out_lines.append(f"{prefix}{text}")
            if children:
                child_md = _render_blocks(children, indent=indent + 1)
                if child_md:
                    out_lines.append(child_md)
            if indent == 0:
                out_lines.append("")

        elif btype in ("heading_1", "heading_2", "heading_3"):
            level = int(btype[-1])
            text = render_rich_text(data.get("rich_text")).strip()
            if out_lines and out_lines[-1] != "":
                out_lines.append("")
            out_lines.append(f"{'#' * level} {text}")
            out_lines.append("")
            if children:
                child_md = _render_blocks(children, indent=indent)
                if child_md:
                    out_lines.append(child_md)
                    out_lines.append("")

        elif btype == "bulleted_list_item":
            text = render_rich_text(data.get("rich_text")).rstrip()
            out_lines.append(f"{prefix}- {text}")
            if children:
                child_md = _render_blocks(children, indent=indent + 1)
                if child_md:
                    out_lines.append(child_md)
            next_type = blocks[idx + 1].get("type") if idx + 1 < len(blocks) else None
            if indent == 0 and next_type != "bulleted_list_item":
                out_lines.append("")

        elif btype == "numbered_list_item":
            numbered_counter += 1
            text = render_rich_text(data.get("rich_text")).rstrip()
            out_lines.append(f"{prefix}{numbered_counter}. {text}")
            if children:
                child_md = _render_blocks(children, indent=indent + 1)
                if child_md:
                    out_lines.append(child_md)
            next_type = blocks[idx + 1].get("type") if idx + 1 < len(blocks) else None
            if indent == 0 and next_type != "numbered_list_item":
                out_lines.append("")

        elif btype == "to_do":
            checked = "x" if data.get("checked") else " "
            text = render_rich_text(data.get("rich_text")).rstrip()
            out_lines.append(f"{prefix}- [{checked}] {text}")
            if children:
                child_md = _render_blocks(children, indent=indent + 1)
                if child_md:
                    out_lines.append(child_md)
            next_type = blocks[idx + 1].get("type") if idx + 1 < len(blocks) else None
            if indent == 0 and next_type != "to_do":
                out_lines.append("")

        elif btype == "code":
            lang = (data.get("language") or "").strip().lower()
            if lang == "plain text":
                lang = ""
            code_text = _plain_text(data.get("rich_text")).replace("\r\n", "\n")
            fence = "````" if "```" in code_text else "```"
            out_lines.append(f"{prefix}{fence}{lang}")
            for line in code_text.splitlines():
                out_lines.append(f"{prefix}{line}" if prefix else line)
            out_lines.append(f"{prefix}{fence}")
            if indent == 0:
                out_lines.append("")

        elif btype == "quote":
            text = render_rich_text(data.get("rich_text")).rstrip()
            for qline in (text.splitlines() or [""]):
                out_lines.append(f"{prefix}> {qline}".rstrip())
            if children:
                child_md = _render_blocks(children, indent=0)
                for cline in child_md.splitlines():
                    out_lines.append(f"{prefix}> {cline}".rstrip())
            if indent == 0:
                out_lines.append("")

        elif btype == "callout":
            text = render_rich_text(data.get("rich_text")).rstrip()
            icon = data.get("icon") or {}
            emoji = icon.get("emoji") if icon.get("type") == "emoji" else ""
            lead = f"{emoji} " if emoji else ""
            lines = text.splitlines() or [""]
            out_lines.append(f"{prefix}> {lead}{lines[0]}".rstrip())
            for cline in lines[1:]:
                out_lines.append(f"{prefix}> {cline}".rstrip())
            if children:
                child_md = _render_blocks(children, indent=0)
                for cline in child_md.splitlines():
                    out_lines.append(f"{prefix}> {cline}".rstrip())
            if indent == 0:
                out_lines.append("")

        elif btype == "divider":
            out_lines.append(f"{prefix}---")
            if indent == 0:
                out_lines.append("")

        elif btype == "toggle":
            text = render_rich_text(data.get("rich_text")).rstrip()
            out_lines.append(f"{prefix}**{text}**")
            if children:
                child_md = _render_blocks(children, indent=indent + 1)
                if child_md:
                    out_lines.append(child_md)
            if indent == 0:
                out_lines.append("")

        elif btype == "table":
            table_rows = [c for c in children if c.get("type") == "table_row"]
            for r_idx, row in enumerate(table_rows):
                cells = (row.get("table_row") or {}).get("cells") or []
                rendered_cells = [
                    render_rich_text(cell).replace("\n", " ").replace("|", "\\|").strip()
                    for cell in cells
                ]
                out_lines.append(f"{prefix}| " + " | ".join(rendered_cells) + " |")
                if r_idx == 0:
                    out_lines.append(
                        f"{prefix}| " + " | ".join("---" for _ in rendered_cells) + " |"
                    )
            if indent == 0:
                out_lines.append("")

        # Silently skip unsupported structural blocks (child_page, child_database, etc.)

    rendered = "\n".join(out_lines)
    # Collapse 3+ consecutive blank lines into a single blank line.
    rendered = re.sub(r"\n{3,}", "\n\n", rendered)
    return rendered.strip()


def render_page_to_markdown(blocks: list[dict[str, Any]]) -> str:
    verbatim = _try_extract_verbatim_code_skill(blocks)
    if verbatim is not None:
        return verbatim
    body = _render_blocks(blocks)
    return (body + "\n") if body else ""


def insert_generated_comment(content: str, page_id: str, version: str) -> str:
    """Insert the generated-from-Notion HTML comment while preserving YAML frontmatter.

    Compatibility note (verified 2026-12-16):
    - Hermes `agent/skill_utils.py:parse_frontmatter()` and
      `agent/prompt_builder.py:_strip_yaml_frontmatter()` both require byte 0
      (after optional UTF-8 BOM) to start with `---` (`content.startswith("---")`).
    - Claude Code and Agent Skills loaders likewise require YAML frontmatter
      starting on line 1.
    - Putting an HTML comment on line 1 BEFORE `---` breaks frontmatter parsing
      for `name`, `description`, `platforms`, `tags`, and `metadata`.
    - Therefore, when YAML frontmatter is present, we place the comment
      immediately AFTER the closing `---` line. When no frontmatter is present,
      we place it on line 1.
    """
    ver = version.lstrip("v") if version else "1"
    comment = f"<!-- GENERATED FROM NOTION {page_id} v{ver} - edit in Notion only -->"

    # Strip any prior generated comment for idempotency.
    cleaned = GENERATED_COMMENT_RE.sub("", content.removeprefix("\ufeff"))

    if cleaned.startswith("---\n") or cleaned.startswith("---\r\n"):
        normalized = cleaned.replace("\r\n", "\n")
        close_match = re.search(r"\n---\s*\n", normalized[3:])
        if close_match:
            split_idx = 3 + close_match.end()
            fm_block = normalized[:split_idx].rstrip("\n")
            rest = normalized[split_idx:].lstrip("\n")
            if rest:
                return f"{fm_block}\n{comment}\n\n{rest.rstrip()}\n"
            return f"{fm_block}\n{comment}\n"

    rest = cleaned.lstrip("\n").rstrip()
    return f"{comment}\n\n{rest}\n" if rest else f"{comment}\n"


# ---------------------------------------------------------------------------
# Validation (Char Limit + Unslop + Frontmatter structure)
# ---------------------------------------------------------------------------


def _strip_frontmatter_and_code(md: str) -> str:
    """Return prose-only text (strip YAML frontmatter, HTML comments, fenced code)."""
    text = md.removeprefix("\ufeff").replace("\r\n", "\n")
    if text.startswith("---\n"):
        m = re.search(r"\n---\s*\n", text[3:])
        if m:
            text = text[3 + m.end() :]
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]+`", "", text)
    return text


def validate_skill_content(slug: str, content: str, char_limit: int) -> list[str]:
    """Return a list of validation error strings (empty list == PASS)."""
    errors: list[str] = []
    if not content.strip():
        errors.append("rendered content is empty")
        return errors

    char_count = len(content)
    if char_count > char_limit:
        errors.append(f"char count {char_count} exceeds Char Limit {char_limit}")

    # Frontmatter sanity check if frontmatter is present.
    if content.startswith("---\n"):
        m = re.search(r"\n---\s*\n", content[3:])
        if not m:
            errors.append("unclosed YAML frontmatter")
        else:
            fm_text = content[4 : 3 + m.start()]
            if not re.search(r"^name\s*:", fm_text, re.MULTILINE):
                errors.append("YAML frontmatter missing required 'name:' field")
            if not re.search(r"^description\s*:", fm_text, re.MULTILINE):
                errors.append("YAML frontmatter missing required 'description:' field")

    # Unslop checks (exempt slug == "unslop" from banned-word false positives).
    if slug != "unslop":
        prose = _strip_frontmatter_and_code(content)

        found_words = sorted({m.group(1).lower() for m in BANNED_SLOP_WORD_RE.finditer(prose)})
        if found_words:
            errors.append(f"unslop banned words found: {', '.join(found_words)}")

        for label, pattern in BANNED_SLOP_PHRASES:
            hit = pattern.search(prose)
            if hit:
                snippet = hit.group(0).strip().replace("\n", " ")[:60]
                errors.append(f"unslop banned pattern ({label}): {snippet!r}")

        em_dash_count = prose.count("—")
        if em_dash_count > MAX_EM_DASHES:
            errors.append(
                f"unslop excessive em-dashes: {em_dash_count} (max {MAX_EM_DASHES})"
            )

    return errors


# ---------------------------------------------------------------------------
# Git branch / commit / push / PR
# ---------------------------------------------------------------------------


def _run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    check: bool = True,
    timeout: int = 120,
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )
    if check and proc.returncode != 0:
        raise PublishError(
            f"Command failed (rc={proc.returncode}): {' '.join(cmd)}\n"
            f"stdout: {(proc.stdout or '').strip()}\n"
            f"stderr: {(proc.stderr or '').strip()}"
        )
    return proc


def git_commit_and_pr(
    repo_root: Path,
    slugs: list[str],
    written_paths: list[Path],
    branch_override: str | None,
    create_pr: bool,
) -> str:
    """Create/use branch, stage published skills (+ script if modified), commit, push, PR.
    Returns 12-char git HEAD SHA."""
    cur_branch = _run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_root).stdout.strip()
    target_branch = cur_branch

    if branch_override and branch_override != cur_branch:
        # Checkout existing branch or create new one.
        exists = _run_cmd(
            ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branch_override}"],
            cwd=repo_root,
            check=False,
        )
        if exists.returncode == 0:
            _run_cmd(["git", "checkout", branch_override], cwd=repo_root)
        else:
            _run_cmd(["git", "checkout", "-b", branch_override], cwd=repo_root)
        target_branch = branch_override
    elif cur_branch in ("main", "master", "HEAD"):
        ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
        target_branch = f"publish/skills-{ts}"
        _run_cmd(["git", "checkout", "-b", target_branch], cwd=repo_root)

    stage_targets: list[str] = []
    for p in written_paths:
        skill_dir = p.parent
        rel = skill_dir.relative_to(repo_root)
        if str(rel) not in stage_targets:
            stage_targets.append(str(rel))

    # Also stage scripts/publish_from_notion.py if it is untracked or modified.
    script_rel = "scripts/publish_from_notion.py"
    st = _run_cmd(["git", "status", "--porcelain", script_rel], cwd=repo_root).stdout.strip()
    if st:
        stage_targets.append(script_rel)

    if stage_targets:
        _run_cmd(["git", "add", "--", *stage_targets], cwd=repo_root)

    diff_cached = _run_cmd(["git", "diff", "--cached", "--quiet"], cwd=repo_root, check=False)
    if diff_cached.returncode != 0:
        slug_list = ", ".join(sorted(slugs))
        msg = f"publish(skills): sync {slug_list} from Notion"
        _run_cmd(["git", "commit", "-m", msg], cwd=repo_root)
        _run_cmd(["git", "push", "-u", "origin", target_branch], cwd=repo_root)

        if create_pr and shutil.which("gh"):
            pr_check = _run_cmd(
                ["gh", "pr", "view", target_branch, "--json", "url"],
                cwd=repo_root,
                check=False,
            )
            if pr_check.returncode == 0:
                print(f"[git] PR already exists for {target_branch}: {pr_check.stdout.strip()}")
            else:
                pr_body = (
                    "Automated one-way publish from Notion Skills Registry.\n\n"
                    f"Published slugs: `{slug_list}`\n"
                )
                pr_out = _run_cmd(
                    [
                        "gh",
                        "pr",
                        "create",
                        "--title",
                        msg,
                        "--body",
                        pr_body,
                    ],
                    cwd=repo_root,
                )
                print(f"[git] Created PR: {pr_out.stdout.strip()}")
    else:
        print("[git] No staged changes to commit.")

    sha = _run_cmd(["git", "rev-parse", "--short=12", "HEAD"], cwd=repo_root).stdout.strip()
    return sha


# ---------------------------------------------------------------------------
# Fleet sync (pro + mini, real files/dirs, zero symlinks, verify clean)
# ---------------------------------------------------------------------------


def _ignore_junk(_src: str, names: list[str]) -> set[str]:
    return {
        n for n in names
        if n in ("__pycache__", ".DS_Store") or n.endswith(".pyc")
    }


def _copy_real_dir(src: Path, dst: Path) -> None:
    """Copy src directory to dst as real files/dirs (dereferencing any symlinks)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink():
        dst.unlink()
    elif dst.exists():
        shutil.rmtree(dst)
    # symlinks=False copies symlink targets as real files/directories.
    shutil.copytree(src, dst, symlinks=False, ignore=_ignore_junk)


def _find_broken_symlinks_local(roots: list[Path]) -> list[str]:
    broken: list[str] = []
    for root in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            for name in list(dirnames) + list(filenames):
                full = Path(dirpath) / name
                if full.is_symlink() and not full.exists():
                    broken.append(str(full))
    return broken


def sync_fleet(repo_root: Path, published: list[dict[str, Any]], mini_host: str) -> None:
    """Sync published skill dirs to pro and mini mirrors as real files/dirs (no symlinks)."""
    home = Path.home()
    pro_roots = [
        home / ".claude" / "skills",
        home / ".agents" / "skills",
        home / ".hermes" / "skills",
    ]
    ssh_opts = [
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=8",
        "-o", "ServerAliveInterval=15",
        "-o", "ServerAliveCountMax=2",
    ]
    rsync_bin = shutil.which("rsync")
    if not rsync_bin:
        raise PublishError("rsync not found on pro; cannot sync to mini.")

    for item in published:
        slug = item["slug"]
        src_dir = (repo_root / item["git_path"]).parent
        if not src_dir.is_dir():
            raise PublishError(f"Expected skill directory missing: {src_dir}")

        # 1. Pro mirrors (real files/dirs, never symlinks).
        for root in pro_roots:
            _copy_real_dir(src_dir, root / slug)

        # Clean up stale duplicate in ~/.hermes/skills/software-development/<slug> on pro.
        stale_pro = home / ".hermes" / "skills" / "software-development" / slug
        if stale_pro.is_symlink() or stale_pro.is_file():
            stale_pro.unlink()
            print(f"[sync] Removed stale pro duplicate: {stale_pro}")
        elif stale_pro.is_dir():
            shutil.rmtree(stale_pro)
            print(f"[sync] Removed stale pro duplicate dir: {stale_pro}")

        # 2. Mini mirrors (remove any symlink at target, clean stale software-development dup, rsync real files).
        prep_cmd = (
            "for d in \"$HOME/.claude/skills\" \"$HOME/.agents/skills\" \"$HOME/.hermes/skills\"; do "
            f"mkdir -p \"$d\"; "
            f"if [ -L \"$d/{slug}\" ]; then rm -f \"$d/{slug}\"; fi; "
            f"mkdir -p \"$d/{slug}\"; "
            "done; "
            f"rm -rf \"$HOME/.hermes/skills/software-development/{slug}\""
        )
        _run_cmd(["ssh", *ssh_opts, mini_host, prep_cmd], timeout=30)

        for remote_base in ("~/.claude/skills", "~/.agents/skills", "~/.hermes/skills"):
            # -rtz --copy-links (NO -a/-l so symlinks are never created on remote).
            _run_cmd(
                [
                    rsync_bin,
                    "-rtz",
                    "--delete",
                    "--copy-links",
                    "--exclude=__pycache__/",
                    "--exclude=*.pyc",
                    "--exclude=.DS_Store",
                    "-e",
                    "ssh " + " ".join(ssh_opts),
                    f"{src_dir}/",
                    f"{mini_host}:{remote_base}/{slug}/",
                ],
                timeout=60,
            )

        print(f"[sync] Synced {slug} -> pro & {mini_host} (.claude, .agents, .hermes)")

    # 3. Verify no broken symlinks on pro.
    pro_broken = _find_broken_symlinks_local(pro_roots)
    if pro_broken:
        raise PublishError(
            "Broken symlinks detected on pro after fleet sync:\n  "
            + "\n  ".join(pro_broken)
        )

    # 4. Verify no broken symlinks on mini.
    mini_check_cmd = (
        "python3 -c '"
        "import os, pathlib, sys; "
        "roots = [pathlib.Path.home()/p for p in (\".claude/skills\", \".agents/skills\", \".hermes/skills\")]; "
        "broken = []; "
        "[broken.append(str(pathlib.Path(dp)/n)) for r in roots if r.exists() "
        "for dp, dn, fn in os.walk(r, followlinks=False) for n in dn + fn "
        "if (pathlib.Path(dp)/n).is_symlink() and not (pathlib.Path(dp)/n).exists()]; "
        "print(\"\\n\".join(broken)); sys.exit(1 if broken else 0)'"
    )
    mini_proc = _run_cmd(["ssh", *ssh_opts, mini_host, mini_check_cmd], check=False, timeout=30)
    if mini_proc.returncode != 0:
        raise PublishError(
            f"Broken symlinks detected on {mini_host} after fleet sync:\n"
            f"{(mini_proc.stdout or mini_proc.stderr).strip()}"
        )
    print(f"[sync] Verified zero broken symlinks on pro and {mini_host}.")


# ---------------------------------------------------------------------------
# Notion writeback
# ---------------------------------------------------------------------------


def writeback_notion(
    client: NotionClient,
    db_props: dict[str, Any],
    page_id: str,
    sha: str,
    iso_utc: str,
) -> None:
    payload: dict[str, Any] = {}
    if "Published SHA" in db_props:
        ptype = db_props["Published SHA"].get("type", "rich_text")
        if ptype == "rich_text":
            payload["Published SHA"] = {"rich_text": [{"text": {"content": sha}}]}
    if "Last Published" in db_props:
        ptype = db_props["Last Published"].get("type", "date")
        if ptype == "date":
            payload["Last Published"] = {"date": {"start": iso_utc}}
        elif ptype == "rich_text":
            payload["Last Published"] = {"rich_text": [{"text": {"content": iso_utc}}]}

    if not payload:
        print(f"[notion] Warning: Published SHA / Last Published properties absent; skipping writeback for {page_id}")
        return
    client.update_page_properties(page_id, payload)


# ---------------------------------------------------------------------------
# CLI & Main
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_repo = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="One-way Notion Skills Registry -> Git skills publisher."
    )
    parser.add_argument(
        "--db-id",
        default=os.environ.get("NOTION_SKILLS_DB_ID", DEFAULT_SKILLS_DB_ID),
        help="Notion Skills Registry database ID (default: env NOTION_SKILLS_DB_ID).",
    )
    parser.add_argument(
        "--slug",
        action="append",
        dest="slugs",
        default=[],
        help="Filter to specific skill slug(s). Repeatable.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and show planned writes/counts without writing files, committing, syncing, or updating Notion.",
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Create/use branch if on main, stage skills/<slug>/ (+ script if modified), commit, push, and open PR.",
    )
    parser.add_argument(
        "--pr",
        dest="create_pr",
        action="store_true",
        default=True,
        help="Create/update PR via gh when --commit is used (default: enabled).",
    )
    parser.add_argument(
        "--no-pr",
        dest="create_pr",
        action="store_false",
        help="Disable PR creation when --commit is used.",
    )
    parser.add_argument(
        "--branch",
        default=None,
        help="Optional git branch name to use with --commit.",
    )
    parser.add_argument(
        "--sync-fleet",
        action="store_true",
        help="Copy published skill dirs as real files (no symlinks) to pro & mini mirrors and verify no broken symlinks.",
    )
    parser.add_argument(
        "--skip-notion-writeback",
        action="store_true",
        help="Skip writing Published SHA and Last Published back to Notion.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=default_repo,
        help=f"Skills git repo root (default: {default_repo}).",
    )
    parser.add_argument(
        "--mini-host",
        default=DEFAULT_MINI_HOST,
        help=f"SSH host alias for mini mirrors (default: {DEFAULT_MINI_HOST}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    db_id = (args.db_id or "").strip()
    if not db_id:
        print(
            "ERROR: Notion Skills Registry database ID required via --db-id or NOTION_SKILLS_DB_ID.",
            file=sys.stderr,
        )
        return 2

    repo_root = args.repo_root.resolve()
    if not (repo_root / ".git").exists():
        print(f"ERROR: repo root is not a git repo: {repo_root}", file=sys.stderr)
        return 2

    token = get_notion_token()
    client = NotionClient(token)

    # 1. Inspect database schema to determine Status property type & writeback schema.
    db_meta = client.get_database(db_id)
    db_props = db_meta.get("properties") or {}
    status_schema = db_props.get("Status")
    if not status_schema:
        raise PublishError("Skills Registry database is missing required 'Status' property.")
    status_type = status_schema.get("type", "select")

    # 2. Query all Published rows with pagination.
    rows = client.query_published_rows(db_id, status_type)
    if not rows:
        print("No rows with Status == 'Published' found.")
        return 0

    # 3. Parse rows and FAIL if >1 Published row exists for the same Slug.
    seen_slugs: dict[str, list[str]] = {}
    parsed_rows: list[dict[str, Any]] = []
    for row in rows:
        page_id = row["id"]
        props = row.get("properties") or {}
        slug = extract_prop_str(props, "Slug")
        if not slug:
            raise PublishError(f"Published row {page_id} is missing a non-empty 'Slug' property.")
        seen_slugs.setdefault(slug, []).append(page_id)

        version = extract_prop_str(props, "Version") or "1"
        git_path = extract_prop_str(props, "Git Path") or f"skills/{slug}/SKILL.md"
        char_limit = extract_prop_int(props, "Char Limit", DEFAULT_CHAR_LIMIT)
        parsed_rows.append(
            {
                "page_id": page_id,
                "slug": slug,
                "version": version,
                "git_path": git_path,
                "char_limit": char_limit,
            }
        )

    dups = {s: ids for s, ids in seen_slugs.items() if len(ids) > 1}
    if dups:
        details = "; ".join(f"{s}: {', '.join(ids)}" for s, ids in sorted(dups.items()))
        raise PublishError(f"Duplicate Published rows for the same Slug: {details}")

    # Apply --slug filter if provided.
    if args.slugs:
        wanted = set(args.slugs)
        missing = sorted(wanted - set(seen_slugs.keys()))
        if missing:
            raise PublishError(f"Requested --slug not found in Published rows: {', '.join(missing)}")
        parsed_rows = [r for r in parsed_rows if r["slug"] in wanted]

    # 4. Fetch blocks, render, inject comment, validate ALL before writing anything.
    validation_failures: list[str] = []
    prepared: list[dict[str, Any]] = []
    for item in parsed_rows:
        slug = item["slug"]
        page_id = item["page_id"]
        blocks = client.get_block_children_recursive(page_id)
        md = render_page_to_markdown(blocks)
        final_md = insert_generated_comment(md, page_id, item["version"])

        # Guard against path traversal.
        dest_path = (repo_root / item["git_path"]).resolve()
        try:
            dest_path.relative_to(repo_root)
        except ValueError as exc:
            raise PublishError(
                f"Git Path escapes repo root for {slug}: {item['git_path']}"
            ) from exc

        errs = validate_skill_content(slug, final_md, item["char_limit"])
        content_sha = hashlib.sha256(final_md.encode("utf-8")).hexdigest()[:12]
        item.update(
            {
                "content": final_md,
                "dest_path": dest_path,
                "char_count": len(final_md),
                "content_sha": content_sha,
                "errors": errs,
            }
        )
        if errs:
            validation_failures.append(f"{slug}: " + "; ".join(errs))
        prepared.append(item)

    # Print summary table.
    mode = "DRY-RUN" if args.dry_run else "PUBLISH"
    print(f"[{mode}] {len(prepared)} skill(s) from Notion DB {db_id}:")
    for item in prepared:
        status_str = "FAIL" if item["errors"] else "OK"
        print(
            f"  - {item['slug']} v{item['version']} -> {item['git_path']} "
            f"({item['char_count']}/{item['char_limit']} chars, sha={item['content_sha']}) [{status_str}]"
        )
        for err in item["errors"]:
            print(f"      ERROR: {err}")

    if validation_failures:
        print(
            f"\nABORTED: {len(validation_failures)} skill(s) failed validation. No files written.",
            file=sys.stderr,
        )
        return 1

    if args.dry_run:
        print("\n[DRY-RUN] Validation passed. No files written, no git/sync/Notion changes made.")
        return 0

    # 5. Write files atomically.
    written_paths: list[Path] = []
    for item in prepared:
        dest: Path = item["dest_path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = dest.with_suffix(dest.suffix + ".tmp")
        tmp_path.write_text(item["content"], encoding="utf-8")
        os.replace(tmp_path, dest)
        written_paths.append(dest)
        print(f"[write] {dest}")

    # 6. Optional git commit / push / PR.
    git_sha: str | None = None
    if args.commit:
        git_sha = git_commit_and_pr(
            repo_root=repo_root,
            slugs=[i["slug"] for i in prepared],
            written_paths=written_paths,
            branch_override=args.branch,
            create_pr=args.create_pr,
        )
        print(f"[git] HEAD SHA: {git_sha}")

    # 7. Optional fleet sync (pro + mini, real files/dirs, zero broken symlinks).
    if args.sync_fleet:
        sync_fleet(repo_root=repo_root, published=prepared, mini_host=args.mini_host)

    # 8. Write back Published SHA and Last Published to Notion.
    if not args.skip_notion_writeback:
        iso_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for item in prepared:
            sha_val = git_sha if git_sha else item["content_sha"]
            writeback_notion(client, db_props, item["page_id"], sha_val, iso_utc)
            print(f"[notion] Updated {item['slug']} -> SHA={sha_val}, Last Published={iso_utc}")
    else:
        print("[notion] Skipped writeback (--skip-notion-writeback).")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PublishError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
