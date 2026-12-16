// smooth_move — post real mouseMoved events along a path as fast as the OS allows.
//
// Why not just call the automation driver per point: every call there is a fresh
// process (~180 ms). This one stays alive and streams points from stdin, so a
// 30-point glide costs about 30 x interval instead of 30 x 180 ms.
//
// Build: swiftc -O smooth_move.swift -o smooth_move
// Use:   printf "100 100\n200 180\n" | ./smooth_move 0.012
//        first arg = seconds between points (default 0.008)

import Cocoa
import CoreGraphics

let args = CommandLine.arguments
let interval = args.count > 1 ? (Double(args[1]) ?? 0.008) : 0.008

func post(_ x: Double, _ y: Double) {
    let pt = CGPoint(x: x, y: y)
    if let ev = CGEvent(mouseEventSource: nil, mouseType: .mouseMoved,
                        mouseCursorPosition: pt, mouseButton: .left) {
        ev.setIntegerValueField(.mouseEventDeltaX, value: Int64(0))
        ev.post(tap: .cghidEventTap)
    }
}

while let line = readLine() {
    let parts = line.split(separator: " ")
    guard parts.count >= 2, let x = Double(parts[0]), let y = Double(parts[1]) else { continue }
    post(x, y)
    if interval > 0 { Thread.sleep(forTimeInterval: interval) }
}
