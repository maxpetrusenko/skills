// Face counter for video frame pools — screens for non-face frames before
// promising a "non-face hero from the video". Talking-head podcasts (Modern
// Wisdom, etc.) are almost always >=1 face in EVERY sampled frame; run this
// BEFORE promising the user a face-free frame, so the "if usable" clause
// resolves on data, not hope.
//
// Usage:
//   swiftc -O facecount.swift -o facecount
//   ./facecount <frame-dir> > faces.txt
//   grep -c $'\t0$' faces.txt        # zero-face frames (hero candidates)
//   sort -t$'\t' -k2,2n faces.txt | head   # lowest face counts
//
// Prints "<filename>\t<faceCount>" per jpg. Uses Apple Vision
// (VNDetectFaceRectanglesRequest) — the same Vision framework the hero-ocr
// gate uses, so counts are consistent with the overlay tooling.
import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count >= 2 else { print("usage: facecount <dir>"); exit(2) }
let dir = args[1]
let fm = FileManager.default
guard let files = try? fm.contentsOfDirectory(atPath: dir).sorted() else { exit(1) }

for f in files where f.hasSuffix(".jpg") {
    let path = (dir as NSString).appendingPathComponent(f)
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("\(f)\tERR"); continue
    }
    let req = VNDetectFaceRectanglesRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    do {
        try handler.perform([req])
        let n = req.results?.count ?? 0
        print("\(f)\t\(n)")
    } catch {
        print("\(f)\tERR")
    }
}
