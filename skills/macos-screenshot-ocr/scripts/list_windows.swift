// List on-screen windows worth capturing: id <TAB> owner <TAB> WxH <TAB> title
// Usage: swift list_windows.swift [owner-substring]
//
// Feed the id to: screencapture -l <id> -o -x /tmp/win.png
// Layer 0 + width>200 filters out the menu bar, desktop, and tiny helper windows.
// -l captures the window without raising or focusing it.

import CoreGraphics
import Foundation

let want: String? = CommandLine.arguments.count > 1
    ? CommandLine.arguments[1].lowercased()
    : nil

let opts = CGWindowListOption(arrayLiteral: .optionOnScreenOnly, .excludeDesktopElements)
guard let list = CGWindowListCopyWindowInfo(opts, kCGNullWindowID) as? [[String: Any]] else {
    FileHandle.standardError.write(
        "ERR: cannot list windows (grant Screen Recording to the terminal?)\n".data(using: .utf8)!)
    exit(1)
}

var shown = 0
for w in list {
    let owner = (w[kCGWindowOwnerName as String] as? String) ?? "?"
    let name  = (w[kCGWindowName as String] as? String) ?? ""
    let num   = (w[kCGWindowNumber as String] as? Int) ?? -1
    let layer = (w[kCGWindowLayer as String] as? Int) ?? -1
    let bounds = w[kCGWindowBounds as String] as? [String: Any] ?? [:]
    let wd = (bounds["Width"] as? Double) ?? 0
    let ht = (bounds["Height"] as? Double) ?? 0

    guard layer == 0, num > 0, wd > 200, ht > 200 else { continue }
    if let want, !owner.lowercased().contains(want) { continue }

    print("\(num)\t\(owner)\t\(Int(wd))x\(Int(ht))\t\(name)")
    shown += 1
}

if shown == 0 {
    print("no matching windows" + (want.map { " for owner containing '\($0)'" } ?? ""))
}
