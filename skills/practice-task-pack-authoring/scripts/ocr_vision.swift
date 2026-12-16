// macOS Vision-framework OCR — no tesseract/brew install needed.
// Usage: swift ocr_vision.swift <image.jpg|png> [fast]
// Output: one line per recognized text box, sorted top-to-bottom then
// left-to-right (line-sorted like reading order). Use when the pack files
// are unreachable (TCC-blocked Desktop) and only screenshots/photos exist.
// Verified on photos of the task07 README: recovers full spec text + stubs.

import Foundation
import Vision
import AppKit

guard CommandLine.arguments.count > 1 else {
    print("usage: ocr.swift <image> [accuracy]")
    exit(1)
}
let path = CommandLine.arguments[1]
let accuracy: VNRequestTextRecognitionLevel = CommandLine.arguments.count > 2 && CommandLine.arguments[2] == "fast" ? .fast : .accurate

guard let img = NSImage(contentsOfFile: path),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("cannot load image")
    exit(1)
}

let request = VNRecognizeTextRequest { req, _ in
    guard let observations = req.results as? [VNRecognizedTextObservation] else { return }
    // Sort top-to-bottom, then left-to-right
    let sorted = observations.sorted { a, b in
        if abs(a.boundingBox.midY - b.boundingBox.midY) > 0.01 {
            return a.boundingBox.midY > b.boundingBox.midY
        }
        return a.boundingBox.minX < b.boundingBox.minX
    }
    for obs in sorted {
        if let top = obs.topCandidates(1).first {
            print(top.string)
        }
    }
}
request.recognitionLevel = accuracy
request.usesLanguageCorrection = true
request.recognitionLanguages = ["en-US"]

let handler = VNImageRequestHandler(cgImage: cg, options: [:])
try handler.perform([request])
