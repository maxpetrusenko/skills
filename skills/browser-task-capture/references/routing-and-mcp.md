# Routing and MCP internals

## Route decision table

| mode | condition | reason string |
| --- | --- | --- |
| `answer` | no editor source and 3+ option lines (`1)`, `B.`, `Pick ONE option`) | `no editor source, N options` |
| `debug` | debug words in the statement AND 3+ real statements in the code | `code present, statement mentions fix, bug, failing` |
| `solve` | empty body, TODO / `your code here` marker, or 2 statements or fewer | `signature only` / `marker 'todo'` / `empty body` |
| `review` | "review" in the statement, code otherwise complete | `statement asks for a review` |
| `solve` | fallback for complete source with no debug cues | `complete source (N statements), no debug cues` |

Debug words (explicit failure only): fix, bug, defect, debug, root cause, does not work,
doesn't work, not working, wrong output, failing, fails, failed, broken, incorrect, regression,
traceback, off by one.

Spec vocabulary is not a debug signal. `expected`, `actual`, `test case`, `assertion`, `error`,
`exception`, `unexpected` appear in nearly every statement, so including them labels a clean
FizzBuzz with sample output as `debug`. The mode also requires real statements in the editor: a
bare signature can never be `debug`.

Stub detection must count real statements (skip braces, comment lines, the signature), never
characters or lines. A buggy 5-line function is not a stub, and `if (scanf(...) != 1) { return 0; }`
is not an empty body. A regex like `\{\s*(return\s+0;?\s*)?\}` matches that guard clause and
marks working code as a stub.

## Mode prompts (tasksolve)

- `solve` — max 5 bullets, then one fenced block with the complete file, keep the signature.
- `debug` — one line per defect: does / goes wrong / happens / fix, severity first, then the
  corrected file in one block.
- `review` — severity order (correctness, safety, structure), impact + fix per line, name one
  thing done well, code block only if a fix is one or two lines.
- `answer` — correct option on its own line, one sentence of reasoning, one line per wrong
  option. No code block.

`tasksolve` needs a README plus a source file, except in `answer` mode where code may be absent.
It writes `ANSWER.md` and `src/<file>.solved`; `--apply` overwrites the source; `--show` writes
nothing. With no folder given it takes the newest export under `~/Desktop/taskexport`, then
`~/tasks`, then `~/Desktop` — folders are named `<slug>-<kind>`, so never glob `task-*` alone.

## MCP server shape

Hand-rolled newline-delimited JSON-RPC on stdio: `initialize`, `notifications/initialized`
(no reply), `tools/list`, `tools/call`, `ping`. Any message with an `id` gets exactly one
response line; notifications get none.

Tools: `capture_task(target)` -> `{id, problem, sourceCode, language, origin, mode, mode_reason,
stripped_rule_lines, code_complete, code_lines, code_lines_expected, checks}`;
`export_task(target)` -> `{folder, files, warning?}`; `list_targets()` -> alias list. Aliases from
`~/.config/capture/targets.json`, each with `match` (tab id fragment), `redact`, optional
`selectors`. Redaction takes its brand words from the target alias and the captured page's own
host — there is no hardcoded site list to maintain.

## Portable bundle

    ~/Desktop/taskexport-mcp/
        bin/    capture-task-mcp, readpage, taskexport, taskrename, tasksolve,
                capture_lib.py, ocr, peekshot
        config/ targets.example.json      (targets.json stays out of git: real tab ids)
        install.sh, README.md, LICENSE, .gitignore

The folder is a git repo and the thing the user publishes. `.gitignore` carries `__pycache__/`,
`*.pyc`, `.DS_Store`, `config/targets.json`. Keep the README transport-level: transports,
completeness proof, export layout, install, exit codes — no practice or platform names, and the
same grep-before-commit rule applies to the source, not just the docs.

Resolve helpers through a sibling check, not an absolute install path:

    _HERE = os.path.dirname(os.path.abspath(__file__))
    def _tool(name):
        local = os.path.join(_HERE, name)
        return local if os.path.exists(local) else os.path.expanduser(f"~/.local/bin/{name}")

## Verification harness

    printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
      '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"export_task","arguments":{"target":"X"}}}' \
      | python3 ~/.local/bin/capture-task-mcp

Re-run these route checks after any classifier edit: stub page -> `solve`; complete source ->
`solve`; four options and no code -> `answer`; failing-test wording plus real statements ->
`debug`; "review the implementation" -> `review`; `# TODO` + `pass` -> `solve`; spec with sample
output and a complete source -> `solve` (not `debug`).

Changing the classifier does not update folders already on disk. Re-derive `mode` from the stored
README and source file (`classify(content, code, origin)`), write `mode` / `mode_reason` back into
`task.json`, then run `taskrename` so the suffix matches the new route. Skipping this leaves
`fizzbuzz-debug` folders next to the corrected `fizzbuzz-coding` ones.
