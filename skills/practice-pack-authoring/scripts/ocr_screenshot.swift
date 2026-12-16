// macOS Vision OCR for code screenshots — the reliable way to transcribe
// dark-theme editor screenshots (tesseract garbles code; aux vision models
// summarize instead of transcribing).
//
// Usage:
//   swift ocr_screenshot.swift <image_path> [image_path ...]
//
// Reads every image with VNRecognizeTextRequest (accurate level, no language
// correction) and prints recognized text top-to-bottom, left-to-right.
// Works on .png/.jpg/.webp? — webp needs conversion first:
//   sips -s format png file.webp --out /tmp/file.png
// For phone screenshots of code editors, it also picks up the gutter line
// numbers, which you can use to pin exact fixture line anchors.
//
// If a single line is missed or garbled, crop that region and zoom 2.5-3x
// with PIL (Image.LANCZOS) and OCR the crop.
import Foundation
import Vision
import AppKit

guard CommandLine.arguments.count > 1 else {
    print("usage: swift ocr_screenshot.swift <image> [image...]")
    exit(1)
}

for path in CommandLine.arguments.dropFirst() {
    print("===== \(path) =====")
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("ERR: cannot load \(path)")
        continue
    }
    let request = VNRecognizeTextRequest { req, _ in
        guard let obs = req.results as? [VNRecognizedTextObservation] else { return }
        // Vision uses a bottom-left origin; sort top-to-bottom, then left-to-right.
        let sorted = obs.sorted { a, b in
            let ay = a.boundingBox.midY, by = b.boundingBox.midY
            if abs(ay - by) > 0.01 { return ay > by }
            return a.boundingBox.minX < b.boundingBox.minX
        }
        for o in sorted {
            if let c = o.topCandidates(1).first {
                print(c.string)
            }
        }
    }
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([request])
}
