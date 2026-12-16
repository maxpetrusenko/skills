# Ollama runner sleep behind a public/local proxy

Context: Mac mini exposes an OpenAI-compatible proxy in front of Ollama. Large local models can leave heavy `ollama runner` processes resident and make Screen Sharing/WindowServer sluggish if they stay loaded indefinitely.

Reusable lesson:
- Do not treat the long-lived `ollama serve` daemon as the problem by default. It is lightweight and should remain available for requests.
- The heavy memory pressure comes from loaded model runners. Verify with `ollama ps` and process memory before killing services.
- Set a short keep-alive for both direct Ollama clients and proxy-routed clients. If the proxy rewrites request bodies, inject `keep_alive` there too so external clients cannot accidentally pin large models.

Verification:

```bash
ssh maxiclaw 'zsh -lc "ollama ps 2>/dev/null || /Applications/Ollama.app/Contents/Resources/ollama ps"'
ssh maxiclaw 'zsh -lc "ps -axo pid,etime,%cpu,%mem,command | egrep \"[o]llama|[O]LLAMA\" | head -30"'
```

Persistent macOS LaunchAgent pattern:

```bash
for plist in "$HOME/Library/LaunchAgents/com.ollama.serve.plist" "$HOME/Library/LaunchAgents/com.ollama.proxy.plist"; do
  /usr/libexec/PlistBuddy -c "Add :EnvironmentVariables dict" "$plist" 2>/dev/null || true
  /usr/libexec/PlistBuddy -c "Set :EnvironmentVariables:OLLAMA_KEEP_ALIVE 5m" "$plist" 2>/dev/null \
    || /usr/libexec/PlistBuddy -c "Add :EnvironmentVariables:OLLAMA_KEEP_ALIVE string 5m" "$plist"
  plutil -lint "$plist" >/dev/null
done
```

Proxy-body injection pattern:

```python
if self.path in ('/v1/chat/completions', '/api/chat', '/api/generate'):
    d['keep_alive'] = os.environ.get('OLLAMA_KEEP_ALIVE', '5m')
```

Restart/verify:

```bash
launchctl unload "$HOME/Library/LaunchAgents/com.ollama.proxy.plist" 2>/dev/null || true
launchctl load "$HOME/Library/LaunchAgents/com.ollama.proxy.plist"
launchctl unload "$HOME/Library/LaunchAgents/com.ollama.serve.plist" 2>/dev/null || true
launchctl load "$HOME/Library/LaunchAgents/com.ollama.serve.plist"
sleep 2
curl -fsS http://127.0.0.1:11434/api/tags >/dev/null && echo 'ollama ok'
curl -fsS http://127.0.0.1:8080/health
ollama ps
```

Reporting language:
- Say “Ollama serve stays running as a lightweight daemon; the loaded model runner should unload after N minutes idle.”
- Avoid telling Max “Ollama is off” unless `ollama ps` is empty and heavy runners are gone.
