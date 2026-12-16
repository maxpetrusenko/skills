// macOS Vision OCR: swift scripts/ocr_screenshot.swift <image-path>
// Prints recognized text lines in reading order. No dependencies, offline.
import Vision
import AppKit

let path = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ""
guard !path.isEmpty, let img = NSImage(contentsOfFile: path),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("ERR: cannot load image"); exit(1)
}
let request = VNRecognizeTextRequest { req, _ in
    guard let obs = req.results as? [VNRecognizedTextObservation] else { return }
    for o in obs { if let t = o.topCandidates(1).first { print(t.string) } }
}
request.recognitionLevel = .accurate
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([request])
