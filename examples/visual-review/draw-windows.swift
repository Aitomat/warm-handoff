// Draws the invented example windows, no screenshots: swift draw-windows.swift FOLDER
import AppKit
let folder = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "."
func gray(_ v: Double) -> NSColor { NSColor(srgbRed: v, green: v, blue: v + 0.02, alpha: 1) }
func text(_ s: String, _ x: Double, _ y: Double, _ size: Double, _ color: NSColor, bold: Bool = false) {
    NSAttributedString(string: s, attributes: [.font: NSFont.systemFont(ofSize: size, weight: bold ? .semibold : .regular), .foregroundColor: color]).draw(at: NSPoint(x: x, y: y))
}
func window(_ name: String, _ w: Int, _ h: Int, _ content: () -> Void) {
    let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    c.translateBy(x: 0, y: Double(h)); c.scaleBy(x: 1, y: -1)
    NSGraphicsContext.current = NSGraphicsContext(cgContext: c, flipped: true)
    gray(0.95).setFill(); NSRect(x: 0, y: 0, width: w, height: h).fill()
    gray(0.86).setFill(); NSRect(x: 0, y: 0, width: w, height: 44).fill()
    for i in 0..<3 { gray(0.68).setFill(); NSBezierPath(ovalIn: NSRect(x: 16 + i * 24, y: 15, width: 14, height: 14)).fill() }
    text("Sample window", Double(w) / 2 - 60, 11, 17, gray(0.3), bold: true)
    content()
    try! NSBitmapImageRep(cgImage: c.makeImage()!).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: folder + "/" + name))
}
func button(_ s: String, _ x: Double, _ y: Double) {
    NSColor(srgbRed: 0.16, green: 0.42, blue: 0.75, alpha: 1).setFill()
    NSBezierPath(roundedRect: NSRect(x: x, y: y, width: 170, height: 44), xRadius: 9, yRadius: 9).fill()
    text(s, x + 20, y + 10, 18, .white, bold: true)
}
func form() {
    text("Name", 40, 80, 18, gray(0.3)); text("Note", 40, 140, 18, gray(0.3))
    for y in [72.0, 132] { NSColor.white.setFill(); NSBezierPath(roundedRect: NSRect(x: 130, y: y, width: 420, height: 40), xRadius: 6, yRadius: 6).fill() }
}
window("window-button-cut-off.png", 640, 280) { form(); button("Save changes", 530, 210) }
window("window-button-complete.png", 640, 280) { form(); button("Save changes", 430, 210) }
window("window-large-list.png", 1500, 1000) {
    for i in 0..<14 {
        gray(i % 2 == 0 ? 0.99 : 0.92).setFill(); NSRect(x: 40, y: 80 + i * 62, width: 1420, height: 62).fill()
        text("Entry \(i + 1)", 64, Double(98 + i * 62), 20, gray(0.25)); text("\(120 + i * 35)", 1360, Double(98 + i * 62), 20, gray(0.25))
    }
}
