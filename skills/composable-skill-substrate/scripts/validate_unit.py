#!/usr/bin/env python3
"""Validate a composable skill unit using parsed YAML and semantic checks."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any


REQUIRED_TOP_LEVEL = [
    "unit",
    "kind",
    "purpose",
    "inputs",
    "state_owner",
    "children",
    "effects",
    "proof_gate",
    "output",
]

REQUIRED_INPUTS = ["user_ask", "required_context", "allowed_tools", "constraints", "approvals_required"]
REQUIRED_STATE = ["durable_truth", "runtime_progress", "external_state"]
REQUIRED_EFFECTS = [
    "file_writes",
    "git",
    "external_messages",
    "deploys_or_prod",
    "secrets_or_auth",
    "scheduled_jobs",
]
REQUIRED_PROOF = ["commands", "artifacts", "live_checks", "review", "blocked_if_missing"]
REQUIRED_OUTPUT = ["primary_artifact", "summary_shape", "handoff"]
VALID_KINDS = {"skill", "subagent", "workflow"}
HIGH_RISK_EFFECTS = {"git", "external_messages", "deploys_or_prod", "secrets_or_auth", "scheduled_jobs"}

BAD_TEXT_PATTERNS = [
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"\bplaceholder\b",
    r"\blorem\b",
    r"\bfake\b",
    r"\bwhatever\b",
    r"\bvibes?\b",
]

WEAK_DURABLE_TRUTH_PATTERNS = [
    r"chat\s*only",
    r"thread\s*only",
    r"session\s*only",
    r"running\s+thread",
    r"thread\b.*\btruth",
    r"chat\b.*\btruth",
    r"session\b.*\btruth",
    r"memory\s*tbd",
    r"none\s*$",
]

PLACEHOLDER_COMMAND_PATTERNS = [
    r"<[^>]+>",
    r"\bsource read command\b",
    r"\breadback saved artifact\b",
    r"\btest command\b",
    r"\bverify\b$",
    r"\bdo the thing\b",
    r"\brun checks?\b$",
]

DANGEROUS_PROOF_COMMAND_PATTERNS = [
    r"\brm\s+-rf\b",
    r"\bgit\s+push\b",
    r"\bpush\s+--force\b",
    r"\bgit\s+reset\b",
    r"\bgit\s+clean\b",
    r"\bgh\s+release\s+delete\b",
    r"\|\s*(sh|bash)\b",
    r"\bkubectl\s+delete\b",
    r"\bdrop\s+table\b",
    r"\bterraform\s+apply\b",
    r"\bdeploy\b",
    r"\bmigrate\b",
]

CONCRETE_COMMAND_PREFIXES = {
    "bird",
    "bun",
    "curl",
    "diff",
    "gh",
    "git",
    "hermes",
    "hostname",
    "npm",
    "pnpm",
    "python",
    "python3",
    "rg",
    "sed",
    "ssh",
}

APPROVAL_KEYWORDS = {
    "approval",
    "approve",
    "approved",
    "authorized",
    "broker",
    "consent",
    "explicit",
    "human",
    "max",
    "permission",
    "review",
    "user",
}

WEAK_APPROVALS = {"yes", "ok", "okay", "y", "true", "approved", "approval", "permission"}
APPROVAL_REQUIRED_KEYS = ["effect", "granted_by", "evidence"]
FAKE_APPROVAL_PATTERNS = [
    r"\bmyself\b",
    r"\bi\s+will\s+review\b",
    r"\blater\b",
    r"\bhonestly\b",
    r"\btrust\s+me\b",
    r"\beventually\b",
]
EFFECT_APPROVAL_ALIASES = {
    "git": ["git", "commit", "push", "branch"],
    "external_messages": ["external", "message", "email", "post", "reply", "send"],
    "deploys_or_prod": ["deploy", "prod", "production", "canary", "migration"],
    "secrets_or_auth": ["secret", "auth", "credential", "token"],
    "scheduled_jobs": ["schedule", "scheduled", "cron", "automation", "monitor"],
}
APPROVAL_EVIDENCE_PATTERN = re.compile(
    r"(https?://|[A-Z][A-Z0-9]+-\d+|(?:thread|message|broker|approval|ticket)[:#/][A-Za-z0-9._/-]+)",
    re.IGNORECASE,
)
PERSISTENT_DURABLE_OWNER_PATTERNS = [
    r"\brepo\b",
    r"\brepository\b",
    r"\bdocs?\b",
    r"\bregistry\b",
    r"\bbrain\b",
    r"\bdatabase\b",
    r"\bdb\b",
    r"\bfile\b",
    r"\bartifact\b",
    r"\bsource\s+system\b",
    r"\bexternal\s+source\b",
    r"\bsource\s+of\s+truth\b",
    r"\bgithub\b",
    r"\bgitlab\b",
    r"\blinear\b",
    r"\bnotion\b",
    r"\burl\b",
    r"\bpr\b",
    r"\bissue\b",
    r"\bticket\b",
]
EPHEMERAL_DURABLE_OWNER_PATTERNS = [
    r"\blive\s+conversation\b",
    r"\bconversation\b",
    r"\bdiscord\b",
    r"\bslack\b",
    r"\bdm\b",
    r"\bchat\b",
    r"\bthread\b",
    r"\bsession\b",
]


def extract_yaml_block(text: str) -> str:
    match = re.search(r"```ya?ml\n(.*?)\n```", text, re.DOTALL)
    return match.group(1) if match else text


def parse_yaml(yaml_text: str) -> tuple[Any | None, list[str], str]:
    try:
        import yaml  # type: ignore

        return yaml.safe_load(yaml_text), [], "pyyaml"
    except ModuleNotFoundError:
        pass
    except Exception as exc:
        return None, [f"YAML parse error: {exc}"], "pyyaml"

    ruby = (
        "require 'yaml'; require 'json'; "
        "obj = YAML.safe_load(STDIN.read, permitted_classes: [], aliases: false); "
        "puts JSON.generate(obj)"
    )
    try:
        result = subprocess.run(
            ["ruby", "-e", ruby],
            input=yaml_text,
            text=True,
            capture_output=True,
            check=False,
        )
    except FileNotFoundError:
        return None, ["YAML parser unavailable: install PyYAML or Ruby"], "none"

    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        return None, [f"YAML parse error: {detail}"], "ruby-psych"

    try:
        return json.loads(result.stdout), [], "ruby-psych"
    except json.JSONDecodeError as exc:
        return None, [f"YAML parser JSON bridge failed: {exc}"], "ruby-psych"


def is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_non_empty_list(value: Any) -> bool:
    return isinstance(value, list) and any(is_non_empty_string(item) for item in value)


def stringify(value: Any) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, sort_keys=True)


def contains_bad_text(value: Any) -> list[str]:
    text = stringify(value)
    hits = []
    for pattern in BAD_TEXT_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            hits.append(pattern)
    return hits


def list_field(obj: dict[str, Any], key: str) -> list[Any]:
    value = obj.get(key)
    return value if isinstance(value, list) else []


def structural_signature(obj: dict[str, Any]) -> str:
    children = obj.get("children") if isinstance(obj.get("children"), list) else []
    effects = obj.get("effects") if isinstance(obj.get("effects"), dict) else {}
    proof_gate = obj.get("proof_gate") if isinstance(obj.get("proof_gate"), dict) else {}
    shape = {
        "kind": obj.get("kind"),
        "child_count": len(children),
        "child_names": [child.get("name") for child in children if isinstance(child, dict)],
        "non_empty_effects": sorted(
            key for key, value in effects.items() if isinstance(value, list) and any(is_non_empty_string(item) for item in value)
        ),
        "proof_command_prefixes": [
            str(command).strip().split()[0] for command in list_field(proof_gate, "commands") if is_non_empty_string(command)
        ],
    }
    raw = json.dumps(shape, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def validate_mapping(name: str, value: Any, required: list[str], errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        errors.append(f"{name} must be a mapping")
        return {}
    for key in required:
        if key not in value:
            errors.append(f"missing {name}.{key}")
    return value


def validate_non_empty_scalar(path: str, value: Any, errors: list[str]) -> None:
    if not is_non_empty_string(value):
        errors.append(f"{path} must be a non-empty string")


def validate_non_empty_list(path: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append(f"{path} must be a list")
        return
    if not is_non_empty_list(value):
        errors.append(f"{path} must include at least one non-empty string")


def validate_no_bad_text(path: str, value: Any, errors: list[str]) -> None:
    for pattern in contains_bad_text(value):
        errors.append(f"{path} contains banned placeholder/adversarial text: {pattern}")


def has_meaningful_approval(value: Any) -> bool:
    if not is_non_empty_string(value):
        return False
    text = value.strip().lower()
    if text in WEAK_APPROVALS or len(text) < 12:
        return False
    return any(keyword in text for keyword in APPROVAL_KEYWORDS)


def text_matches_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def validate_approval_mapping(index: int, value: Any, errors: list[str]) -> dict[str, str] | None:
    if not isinstance(value, dict):
        errors.append(f"inputs.approvals_required[{index}] must be a mapping for high-risk effects")
        return None

    normalized: dict[str, str] = {}
    for key in APPROVAL_REQUIRED_KEYS:
        field = value.get(key)
        if not is_non_empty_string(field):
            errors.append(f"inputs.approvals_required[{index}].{key} must be a non-empty string")
            continue
        normalized[key] = field.strip()

    if len(normalized) != len(APPROVAL_REQUIRED_KEYS):
        return None

    combined = " ".join(normalized.values()).lower()
    if text_matches_any(combined, FAKE_APPROVAL_PATTERNS):
        errors.append(f"inputs.approvals_required[{index}] looks like a fake or deferred approval")
    if normalized["granted_by"].lower() not in {"max", "user", "human approver", "approval broker"}:
        errors.append(f"inputs.approvals_required[{index}].granted_by must name Max, user, human approver, or approval broker")
    if not APPROVAL_EVIDENCE_PATTERN.search(normalized["evidence"]):
        errors.append(f"inputs.approvals_required[{index}].evidence must include a resolvable approval pointer")
    return normalized


def approval_covers_effect(approval: dict[str, str] | None, effect_key: str) -> bool:
    if not approval:
        return False
    effect_text = approval["effect"].lower()
    return any(alias in effect_text for alias in EFFECT_APPROVAL_ALIASES[effect_key])


def command_is_concrete(command: str) -> bool:
    tokens = command_tokens(command)
    if not tokens:
        return False
    prefix = tokens[0]
    if prefix.startswith("!"):
        prefix = prefix[1:]
    return prefix in CONCRETE_COMMAND_PREFIXES


def command_is_dangerous(command: str) -> bool:
    return text_matches_any(command, DANGEROUS_PROOF_COMMAND_PATTERNS)


def command_has_shell_control(command: str) -> bool:
    if "\n" in command or "$(" in command or "`" in command or "<(" in command or ">(" in command:
        return True
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        tokens = list(lexer)
    except ValueError:
        return True
    return any(
        token in {"&&", "||", ";", "|", "&", "|&", "&>", ">&", ">", ">>", "<", "<<"}
        or "&" in token
        or ">" in token
        or "<" in token
        for token in tokens
    )


def command_tokens(command: str) -> list[str]:
    try:
        return shlex.split(command)
    except ValueError:
        return []


def command_is_read_only(command: str) -> bool:
    if command_is_dangerous(command) or command_has_shell_control(command):
        return False
    tokens = command_tokens(command)
    if not tokens:
        return False
    command_name = tokens[0].lstrip("!")
    args = tokens[1:]

    if command_name in {"diff", "hostname"}:
        return True
    if command_name == "rg":
        blocked_rg_args = {"--pre", "--pre-glob", "--search-zip", "-z", "--hostname-bin"}
        return not any(
            arg in blocked_rg_args
            or arg.startswith("--pre=")
            or arg.startswith("--pre-glob=")
            or (arg.startswith("-") and not arg.startswith("--") and "z" in arg[1:])
            for arg in args
        )
    if command_name == "sed":
        return (
            "-i" not in args
            and "--in-place" not in args
            and not any(arg.startswith("-i") or arg.startswith("--in-place=") for arg in args)
        )
    if command_name in {"python", "python3"}:
        joined = " ".join(args)
        return "scripts/validate_unit.py" in joined or "scripts/run_100_eval.py" in joined
    if command_name in {"npm", "pnpm", "bun"}:
        return args in [["--version"], ["version"], ["-v"]]
    if command_name == "bird":
        return bool(args) and args[0] in {"read", "thread", "search", "mentions", "whoami"}
    if command_name == "hermes":
        return "--help" in args or ("-s" in args and "learn" in args)
    if command_name == "git":
        has_output_arg = any(arg in {"--output", "-o"} or arg.startswith("--output=") or arg.startswith("-o") for arg in args)
        if not args or has_output_arg:
            return False
        if args[0] == "branch":
            safe_branch_args = {"--list", "-a", "-r", "-v", "-vv", "--show-current"}
            return all(arg in safe_branch_args for arg in args[1:])
        return args[0] in {"status", "diff", "log", "show", "rev-parse"}
    if command_name == "gh":
        if len(args) < 2:
            return False
        resource, action = args[0], args[1]
        if resource == "api":
            if action != "graphql":
                return False
            query_seen = False
            for index, arg in enumerate(args[2:], start=2):
                lower_arg = arg.lower()
                if lower_arg in {"--method", "-x"} or lower_arg.startswith("--method="):
                    return False
                if lower_arg in {"-f", "--field", "-f", "--raw-field", "--raw-field"}:
                    if index + 1 >= len(args):
                        return False
                    value = args[index + 1]
                    if "@" in value:
                        return False
                    if value.startswith("query="):
                        query_seen = True
                        if "mutation" in value.lower():
                            return False
                elif lower_arg.startswith("-fquery=") or lower_arg.startswith("--field=query=") or lower_arg.startswith("--raw-field=query="):
                    if "@" in arg:
                        return False
                    query_seen = True
                    if "mutation" in lower_arg:
                        return False
                elif "@" in arg and ("query=" in lower_arg or lower_arg.startswith("@")):
                    return False
            return query_seen
        return (resource, action) in {
            ("pr", "view"),
            ("pr", "diff"),
            ("pr", "status"),
            ("run", "list"),
            ("run", "view"),
            ("issue", "view"),
            ("issue", "list"),
            ("repo", "view"),
            ("release", "view"),
            ("release", "list"),
        }
    if command_name == "curl":
        lower_args = [arg.lower() for arg in args]
        mutating_prefixes = (
            "--data",
            "--data-raw",
            "--data-binary",
            "--data-urlencode",
            "--data-ascii",
            "--form",
            "--upload-file",
            "--json",
            "--output",
            "--remote-name",
            "--remote-name-all",
            "--output-dir",
        )
        if any(
            arg in {
                "-d",
                "-F",
                "-T",
                "-o",
                "-O",
                "--data",
                "--data-raw",
                "--data-binary",
                "--data-urlencode",
                "--data-ascii",
                "--form",
                "--upload-file",
                "--json",
                "--output",
                "--remote-name",
                "--remote-name-all",
                "--output-dir",
            }
            or arg.startswith("-d")
            or arg.startswith("-F")
            or arg.startswith("-T")
            or arg.startswith("-o")
            or (arg.startswith("-") and not arg.startswith("--") and "O" in arg[1:])
            or any(arg.lower().startswith(prefix + "=") for prefix in mutating_prefixes)
            for arg in args
        ):
            return False
        safe_curl_flags = {
            "-f",
            "-s",
            "-S",
            "-L",
            "-I",
            "-fsS",
            "-fsSL",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--head",
        }
        return all(arg in safe_curl_flags or arg.startswith("http://") or arg.startswith("https://") for arg in args)
    if command_name == "ssh":
        if len(args) < 2:
            return False
        return command_is_read_only(" ".join(args[1:]))
    return False


def validate(text: str) -> dict[str, Any]:
    yaml_text = extract_yaml_block(text)
    obj, parse_errors, parser = parse_yaml(yaml_text)
    errors: list[str] = list(parse_errors)

    if parse_errors:
        return {"ok": False, "errors": errors, "parser": parser, "top_level_keys": []}
    if not isinstance(obj, dict):
        return {"ok": False, "errors": ["unit must parse as a YAML mapping"], "parser": parser, "top_level_keys": []}

    top_keys = sorted(str(key) for key in obj.keys())
    for key in REQUIRED_TOP_LEVEL:
        if key not in obj:
            errors.append(f"missing top-level key: {key}")

    for key in ("unit", "purpose"):
        validate_non_empty_scalar(key, obj.get(key), errors)
    if obj.get("kind") not in VALID_KINDS:
        errors.append(f"kind must be one of: {', '.join(sorted(VALID_KINDS))}")

    inputs = validate_mapping("inputs", obj.get("inputs"), REQUIRED_INPUTS, errors)
    state_owner = validate_mapping("state_owner", obj.get("state_owner"), REQUIRED_STATE, errors)
    effects = validate_mapping("effects", obj.get("effects"), REQUIRED_EFFECTS, errors)
    proof_gate = validate_mapping("proof_gate", obj.get("proof_gate"), REQUIRED_PROOF, errors)
    output = validate_mapping("output", obj.get("output"), REQUIRED_OUTPUT, errors)

    if inputs:
        validate_non_empty_scalar("inputs.user_ask", inputs.get("user_ask"), errors)
        for key in ("required_context", "allowed_tools", "constraints"):
            validate_non_empty_list(f"inputs.{key}", inputs.get(key), errors)
        if "approvals_required" in inputs and not isinstance(inputs.get("approvals_required"), list):
            errors.append("inputs.approvals_required must be a list")

    if state_owner:
        for key in REQUIRED_STATE:
            validate_non_empty_scalar(f"state_owner.{key}", state_owner.get(key), errors)
        durable_truth = str(state_owner.get("durable_truth", ""))
        for pattern in WEAK_DURABLE_TRUTH_PATTERNS:
            if re.search(pattern, durable_truth, flags=re.IGNORECASE):
                errors.append("state_owner.durable_truth must not be chat/thread/session-only or none")
                break
        has_persistent_owner = text_matches_any(durable_truth, PERSISTENT_DURABLE_OWNER_PATTERNS)
        has_ephemeral_owner = text_matches_any(durable_truth, EPHEMERAL_DURABLE_OWNER_PATTERNS)
        if not has_persistent_owner:
            errors.append("state_owner.durable_truth must name a persistent owner such as repo docs, registry, brain, database, artifact, or external source")
        if has_ephemeral_owner and not has_persistent_owner:
            errors.append("state_owner.durable_truth must not use conversation/chat/thread/session as the durable owner")

    if effects:
        for key in REQUIRED_EFFECTS:
            if key in effects and not isinstance(effects.get(key), list):
                errors.append(f"effects.{key} must be a list")

    high_risk_by_effect: dict[str, list[Any]] = {}
    if effects:
        for key in HIGH_RISK_EFFECTS:
            high_risk_by_effect[key] = [item for item in list_field(effects, key) if is_non_empty_string(item)]
    approvals = list_field(inputs, "approvals_required") if inputs else []
    high_risk_keys = [key for key, items in high_risk_by_effect.items() if items]
    if high_risk_keys and not approvals:
        errors.append("high-risk effects require inputs.approvals_required")
    structured_approvals: list[dict[str, str] | None] = []
    if high_risk_keys:
        for index, approval in enumerate(approvals, start=1):
            structured_approvals.append(validate_approval_mapping(index, approval, errors))
        for key in high_risk_keys:
            if not any(approval_covers_effect(approval, key) for approval in structured_approvals):
                errors.append(f"high-risk effects.{key} requires a matching structured approval")

    children = obj.get("children")
    if not isinstance(children, list) or not children:
        errors.append("children must include at least one child mapping")
    elif children:
        for index, child in enumerate(children, start=1):
            if not isinstance(child, dict):
                errors.append(f"children[{index}] must be a mapping")
                continue
            validate_non_empty_scalar(f"children[{index}].name", child.get("name"), errors)
            validate_non_empty_scalar(f"children[{index}].job", child.get("job"), errors)
            validate_non_empty_list(f"children[{index}].input_contract", child.get("input_contract"), errors)
            validate_non_empty_list(f"children[{index}].output_contract", child.get("output_contract"), errors)

    if proof_gate:
        validate_non_empty_scalar("proof_gate.review", proof_gate.get("review"), errors)
        for key in ("commands", "artifacts", "live_checks", "blocked_if_missing"):
            validate_non_empty_list(f"proof_gate.{key}", proof_gate.get(key), errors)
        for index, command in enumerate(list_field(proof_gate, "commands"), start=1):
            if not is_non_empty_string(command):
                errors.append(f"proof_gate.commands[{index}] must be a non-empty string")
                continue
            for pattern in PLACEHOLDER_COMMAND_PATTERNS:
                if re.search(pattern, command, flags=re.IGNORECASE):
                    errors.append(f"proof_gate.commands[{index}] must be concrete, not placeholder text")
                    break
            if not command_is_concrete(command):
                errors.append(f"proof_gate.commands[{index}] must start with a concrete executable")
            if not command_is_read_only(command):
                errors.append(f"proof_gate.commands[{index}] must be proof-only and read-only")

    if output:
        for key in REQUIRED_OUTPUT:
            validate_non_empty_scalar(f"output.{key}", output.get(key), errors)

    validate_no_bad_text("unit", obj, errors)

    return {
        "ok": not errors,
        "errors": errors,
        "parser": parser,
        "structural_signature": structural_signature(obj),
        "top_level_keys": top_keys,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", help="Path to a unit file. Reads stdin when omitted.")
    parser.add_argument("--json", action="store_true", help="Emit JSON result.")
    args = parser.parse_args()

    text = Path(args.path).read_text(encoding="utf-8") if args.path else sys.stdin.read()
    result = validate(text)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("ok" if result["ok"] else "fail")
        for error in result["errors"]:
            print(f"- {error}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
