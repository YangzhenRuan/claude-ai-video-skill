// Browser-free text for sitefont.py: draws the brand fonts with macOS CoreText. White on black, centred, CSS-like line-height 1.
// usage: textmask <serif font file> <sans font file> <out.png> <width> <height> <size> <gap> then for each row: <text> <relative size> <serif|sans>
import Foundation
import CoreText
import CoreGraphics
import ImageIO
let a = CommandLine.arguments; let W = Int(a[4])!, H = Int(a[5])!, size = CGFloat(Double(a[6])!), gap = CGFloat(Double(a[7])!)
func font(_ style: String, _ px: CGFloat) -> CTFont {
    let url = URL(fileURLWithPath: style == "serif" ? a[1] : a[2]) as CFURL
    guard let ds = CTFontManagerCreateFontDescriptorsFromURL(url) as? [CTFontDescriptor], let d = ds.first else { fputs("cannot read font\n", stderr); exit(2) }
    if style == "serif" { return CTFontCreateWithFontDescriptor(d, px, nil) }
    let v = CTFontDescriptorCreateCopyWithVariation(d, 0x77676874 as CFNumber, 650)   // wght 650
    return CTFontCreateWithFontDescriptor(v, px, nil)
}
let c = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
c.setFillColor(gray: 0, alpha: 1); c.fill(CGRect(x: 0, y: 0, width: W, height: H)); c.setAllowsFontSmoothing(false)
var top: CGFloat = 60, i = 8
while i + 2 < a.count {
    let px = size * CGFloat(Double(a[i+1])!), f = font(a[i+2], px), asc = CTFontGetAscent(f), desc = CTFontGetDescent(f)
    if i == 8 || a[i+2] == "sans" { print(CTFontCopyPostScriptName(f), CTFontCopyVariation(f) as Any) }
    let at: [NSAttributedString.Key: Any] = [NSAttributedString.Key(kCTFontAttributeName as String): f, NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 1, alpha: 1), NSAttributedString.Key(kCTKernAttributeName as String): a[i+2] == "sans" ? px*0.01 : 0]
    let l = CTLineCreateWithAttributedString(NSAttributedString(string: a[i], attributes: at)), w = CGFloat(CTLineGetTypographicBounds(l, nil, nil, nil))
    c.textPosition = CGPoint(x: (CGFloat(W)-w)/2, y: CGFloat(H) - (top + (px-asc-desc)/2 + asc)); CTLineDraw(l, c)
    top += px + size*gap; i += 3
}
let o = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[3]) as CFURL, "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(o, c.makeImage()!, nil); CGImageDestinationFinalize(o)
