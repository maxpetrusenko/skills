# list-chrome-tabs.applescript
# Read-only ground-truth probe: dump every Chrome window/tab title + URL.
# Zero risk to the logged-in session (no navigation, no clicks, no kill).
#
# Local Mac:   osascript list-chrome-tabs.applescript
# Remote mini: scp list-chrome-tabs.applescript maxiclaw:/tmp/ && \
#              ssh maxiclaw 'osascript /tmp/list-chrome-tabs.applescript'
#
# Use this before trusting a worker's "published/live" claim: a live Medium
# story tab shows a titled article URL; an editor tab shows "New story";
# a drafts page shows /me/stories. Compare the actual tab set to the claim.
on run
  tell application "Google Chrome"
    set out to ""
    set ws to windows
    repeat with w in ws
      set out to out & "WINDOW: " & (title of w) & linefeed
      set ts to tabs of w
      repeat with t in ts
        set out to out & "  TAB: " & (title of t) & linefeed & "    URL: " & (URL of t) & linefeed
      end repeat
    end repeat
    return out
  end tell
end run
