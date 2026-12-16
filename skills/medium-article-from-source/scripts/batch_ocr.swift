// Batch OCR over many JPG candidate frames via macOS Vision (offline, free).
// Usage: swift batch_ocr.swift /dir1 /dir2 ...
// Output: "<filename>\t<OCR text lines joined by |>" — one line per image that
// has recognized text. Empty-OCR images are b-roll; skip them.
// Use to pre-filter video-frame candidate pools before spending vision-model
// calls: grep the output for section keywords (EWG|zip|contaminant, Oort|AU,
// OIL|CIA|1953, $27.99, etc.) to build a shortlist of text-bearing
// infographic frames. See references/image-audit-replacement-workflow.md.
import Vision
import AppKit
import Foundation

let dirs = Array(CommandLine.arguments.dropFirst())
let fm = FileManager.default
for d in dirs {
    let files = (try? fm.contentsOfDirectory(atPath: d)) ?? []
    for name in files.sorted() where name.hasSuffix(".jpg") {
        let path = (d as NSString).appendingPathComponent(name)
        guard let img = NSImage(contentsOfFile: path),
              let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        let handler = VNImageRequestHandler(cgImage: cg, options: [:])
        do { try handler.perform([req]) } catch { continue }
        var lines: [String] = []
        for o in req.results ?? [] {
            if let t = o.topCandidates(1).first { lines.append(t.string) }
        }
        if !lines.isEmpty {
            print(name + "\t" + lines.joined(separator: " | ").prefix(280))
        }
    }
}
