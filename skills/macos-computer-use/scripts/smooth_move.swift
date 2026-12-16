// smooth_move — post real mouseMoved events along a path, one process for the whole path.
//
// Why: the automation driver costs a process spawn (~180 ms) per move_cursor call, so walking a
// 20-30 point Bezier through it turns a 400 ms reach into seconds of visible crawling. This stays
// alive and streams points from stdin, so the cost is points x interval.
//
// Build on the target Mac, inside the console user's session so it inherits that account's TCC
// grants for synthetic input:
//   swiftc -O smooth_move.swift -o smooth_move
//
// Use (interval in seconds between points):
//   printf "100 100\n200 180\n" | ./smooth_move 0.012
//
// Verify the pointer really moved by reading its position before and after
// (`cua-driver call get_cursor_position '{}'`) — not by looking at a screenshot.

import Cocoa
import CoreGraphics

let args = CommandLine.arguments
let interval = args.count > 1 ? (Double(args[1]) ?? 0.008) : 0.008

func post(_ x: Double, _ y: Double) {
    let pt = CGPoint(x: x, y: y)
    if let ev = CGEvent(mouseEventSource: nil, mouseType: .mouseMoved,
                        mouseCursorPosition: pt, mouseButton: .left) {
        ev.post(tap: .cghidEventTap)
    }
}

while let line = readLine() {
    let parts = line.split(separator: " ")
    guard parts.count >= 2, let x = Double(parts[0]), let y = Double(parts[1]) else { continue }
    post(x, y)
    if interval > 0 { Thread.sleep(forTimeInterval: interval) }
}
