// glide X Y MOVE_MS DWELL_MS CLICK(0/1): ease the real pointer to X,Y, hold, optionally click
import CoreGraphics; import Foundation
let a = CommandLine.arguments
let tx = Double(a[1])!, ty = Double(a[2])!, ms = Double(a[3])!, dwell = UInt32(a[4])!, click = a[5] == "1"
let start = CGEvent(source: nil)!.location
let steps = max(1, Int(ms / 8.0))
for i in 1...steps {
  var t = Double(i) / Double(steps); t = t * t * (3 - 2 * t)
  let p = CGPoint(x: start.x + (tx - start.x) * t, y: start.y + (ty - start.y) * t)
  CGEvent(mouseEventSource: nil, mouseType: .mouseMoved, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
  usleep(8000)
}
usleep(dwell * 1000)
if click {
  let p = CGPoint(x: tx, y: ty)
  CGEvent(mouseEventSource: nil, mouseType: .leftMouseDown, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
  usleep(60000)
  CGEvent(mouseEventSource: nil, mouseType: .leftMouseUp, mouseCursorPosition: p, mouseButton: .left)!.post(tap: .cghidEventTap)
}
