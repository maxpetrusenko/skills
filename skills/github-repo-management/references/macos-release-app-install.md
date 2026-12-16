# macOS GitHub release app install notes

Use when a GitHub repo publishes macOS desktop app downloads in release notes rather than as GitHub release assets.

## Proven flow

1. Query the latest release metadata and body.

```bash
curl -sL https://api.github.com/repos/<owner>/<repo>/releases/latest
```

2. Extract the macOS architecture-specific URL from the release body. Some Tauri/CrabNebula projects publish CDN links in Markdown while `assets: []` is empty.

3. Check local architecture before choosing the download.

```bash
uname -m
```

4. Download with remote filename preservation.

```bash
cd /tmp
curl -L --fail --show-error --remote-header-name --remote-name '<download-url>'
```

5. Verify and mount the DMG.

```bash
hdiutil verify /tmp/<downloaded>.dmg
MOUNT=$(hdiutil attach /tmp/<downloaded>.dmg -nobrowse -readonly | awk '/\/Volumes\//{for(i=3;i<=NF;i++) printf (i==3?"":" ") $i; print ""}' | tail -1)
```

6. Copy the `.app` bundle to `/Applications`, clear quarantine only after verifying provenance, then verify code signature/Gatekeeper.

```bash
cp -R "$MOUNT/<App>.app" /Applications/
xattr -dr com.apple.quarantine /Applications/<App>.app 2>/dev/null || true
codesign --verify --deep --strict --verbose=2 /Applications/<App>.app
spctl --assess --type execute --verbose=4 /Applications/<App>.app
hdiutil detach "$MOUNT"
```

7. Resolve app data storage from source when possible. Tauri apps commonly use `app.path().app_data_dir()` under `~/Library/Application Support/<bundle-id>`. If the user wants storage in a cloud folder and the app has no setting, create the cloud folder and symlink the app's specific data subdirectories, not the whole app support root unless you know the store files are safe to sync.

Example:

```bash
mkdir -p "$HOME/Google Drive/My Drive/cap" "$HOME/Library/Application Support/so.cap.desktop"
for name in recordings screenshots captions; do
  mkdir -p "$HOME/Google Drive/My Drive/cap/$name"
  ln -sfn "$HOME/Google Drive/My Drive/cap/$name" "$HOME/Library/Application Support/so.cap.desktop/$name"
done
```

8. Smoke-test symlink storage with a disposable probe file and remove it.

```bash
printf ok > "$HOME/Library/Application Support/so.cap.desktop/recordings/.probe"
test -f "$HOME/Google Drive/My Drive/cap/recordings/.probe"
rm "$HOME/Library/Application Support/so.cap.desktop/recordings/.probe"
```

## Pitfalls

- GitHub `assets` can be empty even when release notes contain valid app downloads.
- Bundle metadata via `mdls` can return null right after copy; use `PlistBuddy` or `defaults read` on `Contents/Info.plist` for bundle ID/version.
- Do not launch screen/camera/mic apps automatically if permission prompts would be disruptive; verify LaunchServices resolution with `open -Ra <App>` instead.
- If moving existing local data into the cloud target, avoid overwrites by renaming collisions with a timestamped suffix.
