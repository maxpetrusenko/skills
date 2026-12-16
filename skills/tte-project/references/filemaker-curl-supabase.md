# FileMaker → curl → Supabase edge function: Quote() quote-collapse bug

Session: 2026-08-20. TTE `download-archived-images` edge function (Supabase,
project `jecmgfbkcswghszbzjfv`). FM was building a curl command string to
download archived images for unit 9956; server rejected with 400 (FM reported
"requested url returned 400" because `--fail` was set).

## Root cause (verified with --trace-ascii)

FileMaker `Quote()` doubles every embedded double-quote for FM's own escaping
rules: `{"unit_id":"9956"}` → `"{""unit_id"":""9956""}"`. When that string is
then executed by bash (Do Shell Script), bash collapses `""` pairs to empty
strings, so the payload loses ALL its quotes:

- Correct call sends 68 bytes: `{"unit_id":"9956","image_ids":["216",...,"221"]}`
- FM `Quote()` call sends 50 bytes: `{unit_id:9956,image_ids:[216,...,221]}`

Headers were identical in both traces — only the body differed. The malformed
JSON makes the edge function fail (400 in FM's run, 500 "Unable to create the
archive" in local repro — same disease).

## Reproducing cleanly

The trap: inline bash `"{""unit_id"":""9956""}"` in a terminal command gets
mangled by the tool's own quoting layers, producing a false trace. Reproduce
by WRITING the exact FM output to a script file, then running `bash script.sh`
with `--trace-ascii`:

```
python3 - <<'PY'
data = {"unit_id":"9956","image_ids":["216","217","218","219","220","221"]}
payload = __import__('json').dumps(data, separators=(',',':'))
print('"' + payload.replace('"','""') + '"')   # FM Quote() output
PY
```

Run the curl with that exact string in `--data-binary` inside a script file,
trace it, and observe the collapsed payload.

## Verified fixes (both returned HTTP 200, 582527-byte zip)

1. Single-quote wrapper instead of Quote():
   FM calc: `"--data-raw " & "'" & $_data & "'"`  (also works for --data-binary)
2. JSON to temp file, then:
   `--data-binary @"/tmp/payload.json"`
   Note: `Quote("@" & $_data)` is WRONG — `@` needs a file path containing the
   JSON, not the JSON text.

## Other FM curl pitfalls confirmed

- Insert from URL "cURL options" field is STATIC text — FileMaker does not
  evaluate `$$var` inside it. Build the whole options string in a calculation
  (where `$$header`/`$$debug` get evaluated), then feed the evaluated string.
- `--fail` hides the real error body ("requested url returned 400" is all you
  see). Drop `--fail` while debugging; keep `--trace-ascii` to inspect actual
  bytes sent.

## Working reference command (from Desktop/curl.txt)

```
TTE_API_KEY='...'  # line 2 of the file
curl --silent --show-error --request POST \
  'https://jecmgfbkcswghszbzjfv.supabase.co/functions/v1/download-archived-images' \
  --header "apikey: $TTE_API_KEY" \
  --header "Authorization: Bearer $TTE_API_KEY" \
  --header "Content-Type: application/json" \
  --header "Accept: application/zip" \
  --data-raw '{"unit_id":"9956","image_ids":["216","217","218","219","220","221"]}' \
  --dump-header '/Users/maxpetrusenko/Desktop/tte-headers.txt' \
  --output '/Users/maxpetrusenko/Desktop/tte-9956-response.bin' \
  --connect-timeout 15 --max-time 300
```
