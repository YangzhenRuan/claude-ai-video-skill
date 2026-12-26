// usage: swift subject_mask.swift in.png out_mask.png  -> greyscale mask of every foreground subject (macOS Vision, no Python libs). Crop to the product first, then keep the component you want.
import Vision
import CoreImage
import AppKit
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
guard let ci = CIImage(contentsOf: url) else { fatalError("read") }
let h = VNImageRequestHandler(ciImage: ci)
let r = VNGenerateForegroundInstanceMaskRequest()
try h.perform([r])
guard let o = r.results?.first else { print("none"); exit(2) }
let pb = try o.generateScaledMaskForImage(forInstances: o.allInstances, from: h)
let m = CIImage(cvPixelBuffer: pb)
let ctx = CIContext()
let cs = CGColorSpaceCreateDeviceGray()
try ctx.writePNGRepresentation(of: m, to: URL(fileURLWithPath: a[2]), format: .L8, colorSpace: cs)
print("instances", o.allInstances.count)
