// ocr_check.swift — single-image OCR checker for article-frame verification.
// Text-bearing infographic/diagram frames OCR; talking-head presenter frames return nothing.
// Use as a FREE pre-filter before any paid vision call (caught a mislabeled "diagram"
// that was actually a presenter frame, think-clearly v13, 2026-08-16).
//
// Build:  swiftc -O ocr_check.swift -o /tmp/ocr_check
// Usage:  /tmp/ocr_check /path/to/image.jpg
// Exit:   0 if OCR ran, prints recognized lines to stdout (empty = likely talking-head/b-roll).

import Vision
import AppKit

let path = CommandLine.arguments[1]
guard let img = NSImage(contentsOfFile: path),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("NOIMG")
    exit(1)
}
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
try handler.perform([req])
for obs in req.results ?? [] {
    if let cand = obs.topCandidates(1).first { print(cand.string) }
}
