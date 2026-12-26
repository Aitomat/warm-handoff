// mark-image.swift - numbered caption, frame and arrow on test pictures (macOS, Xcode command line tools).
// Rules and list format: references/visual-review.md (Deutsch: references/visual-review.de.md)
import AppKit

let help = """
Usage:   swift mark-image.swift LIST.json [--only 1,3] [--zoom auto|on|off]
Aufruf:  swift mark-image.swift LISTE.json [--only 1,3] [--zoom auto|on|off]

EN  Puts a numbered caption, a frame and an arrow on every picture of the list. Large windows also get
    a magnifier next to them. For pictures plus film use review-video.sh.
DE  Setzt auf jedes Bild der Liste eine nummerierte Zeile, einen Rahmen und einen Pfeil. Grosse Fenster
    bekommen zusaetzlich eine Lupe daneben. Bilder und Film zusammen macht review-video.sh.

LIST.json (paths relative to the list / Pfade relativ zur Liste):
  source, output   folder of the originals / of the marked pictures      Ordner Originale / markierte Bilder
  language         "en" (default) or "de": default prefix                Sprache des Vorsatzes
  prefix           text before every sentence, "" for none               Vorsatz vor jedem Satz, "" = keiner
  title, subtitle  title card of the film                                Titelkarte des Films
  color, textColor, background   "#RRGGBB"                               Markierung, Schrift, Hintergrund
  font             installed font name, default: system font             Name einer installierten Schrift
  images           list of / Liste aus:
    file, text, output   original, one sentence, file name ending in .png
    boxes          one or two [x, y, width, height] in pixels of the original, origin top left
    number         optional, default: position in the list               Nummer
    crop           optional [x, y, width, height]                        Ausschnitt
    arrow          optional "top" | "left" | "right"                     Pfeilweg
    zoom           optional true | false, overrides the automatic choice Lupe/Heranfahren erzwingen
    textHeight     optional, text height in the original, default 24     Schrifthoehe im Original

Used by review-video.sh: --film --timeline FILE.json [--title T] [--subtitle S]
  writes raw BGRA frames (1920x1080, 30/s) to stdout and start/end times to FILE.json.
"""

struct Item: Decodable {
    let file, text, output: String; let boxes: [[Double]]
    let number: Int?; let arrow: String?; let crop: [Double]?; let zoom: Bool?; let textHeight: Double?
}
struct List: Decodable {
    let source, output: String; let images: [Item]
    let language, prefix, title, subtitle, color, textColor, background, font: String?
}
func say(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
func fail(_ s: String) -> Never { say("Error: " + s); exit(1) }

var listPath = "", film = false, mode = "auto", only = Set<Int>()
var titleArgument: String?, subtitleArgument: String?, timelinePath: String?
var rest = Array(CommandLine.arguments.dropFirst())
if rest.isEmpty { say(help); exit(2) }
while !rest.isEmpty {
    let a = rest.removeFirst()
    func value() -> String { if rest.isEmpty { fail("value missing after \(a)") }; return rest.removeFirst() }
    switch a {
    case "-h", "--help": print(help); exit(0)
    case "--film": film = true
    case "--zoom": mode = value(); if !["auto", "on", "off"].contains(mode) { fail("--zoom auto|on|off") }
    case "--title": titleArgument = value()
    case "--subtitle": subtitleArgument = value()
    case "--timeline": timelinePath = value()
    case "--only":
        for part in value().split(separator: ",") { guard let n = Int(part) else { fail("--only expects numbers: 1,3") }; only.insert(n) }
    default: if listPath.isEmpty && !a.hasPrefix("-") { listPath = a } else { fail("unknown argument: \(a)") }
    }
}
let listURL = URL(fileURLWithPath: listPath)
guard let data = try? Data(contentsOf: listURL) else { fail("list not found: \(listPath)") }
let list: List
do { list = try JSONDecoder().decode(List.self, from: data) } catch { fail("list is not readable: \(error)") }
func resolve(_ path: String) -> URL {
    URL(fileURLWithPath: (path as NSString).expandingTildeInPath, relativeTo: listURL.deletingLastPathComponent()).standardizedFileURL
}
let sourceDir = resolve(list.source), outputDir = resolve(list.output)

let language = list.language ?? "en"
guard ["en", "de"].contains(language) else { fail("language must be \"en\" or \"de\"") }
let prefix = list.prefix ?? (language == "de" ? "Hier schauen:" : "Look here:")

func color(_ hex: String?, _ standard: String) -> NSColor {
    let s = hex ?? standard, digits = s.dropFirst()
    guard s.hasPrefix("#"), digits.count == 6, digits.allSatisfy({ $0.isHexDigit }), let v = Int(digits, radix: 16) else { fail("color must look like #FF1493: \(s)") }
    return NSColor(srgbRed: Double(v >> 16) / 255, green: Double(v >> 8 & 255) / 255, blue: Double(v & 255) / 255, alpha: 1)
}
let accent = color(list.color, "#FF1493"), ink = color(list.textColor, "#FFFFFF"), ground = color(list.background, "#17171F")
if let name = list.font, NSFont(name: name, size: 12) == nil { fail("font is not installed: \(name)") }
func font(_ size: Double, _ weight: NSFont.Weight) -> NSFont {
    guard let name = list.font, let f = NSFont(name: name, size: size) else { return .systemFont(ofSize: size, weight: weight) }
    return weight.rawValue >= NSFont.Weight.bold.rawValue ? NSFontManager.shared.convert(f, toHaveTrait: .boldFontMask) : f
}
let srgb = CGColorSpace(name: CGColorSpace.sRGB)!

/// Canvas with its origin at the top left
func canvas(_ w: Int, _ h: Int) -> CGContext {
    let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: srgb,
                      bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    c.translateBy(x: 0, y: Double(h)); c.scaleBy(x: 1, y: -1); c.interpolationQuality = .high
    NSGraphicsContext.current = NSGraphicsContext(cgContext: c, flipped: true)
    ground.setFill(); NSRect(x: 0, y: 0, width: w, height: h).fill()
    return c
}
func paint(_ c: CGContext, _ image: CGImage, _ r: CGRect, _ alpha: Double = 1) {
    c.saveGState(); c.setAlpha(alpha); c.interpolationQuality = .high
    c.translateBy(x: r.minX, y: r.maxY); c.scaleBy(x: 1, y: -1)
    c.draw(image, in: CGRect(x: 0, y: 0, width: r.width, height: r.height)); c.restoreGState()
}

final class Picture {
    let item: Item, number: Int, cg: CGImage, w, h: Double, boxes: [CGRect]
    private var gray: [UInt8] = []
    init(_ item: Item, _ number: Int) {
        self.item = item; self.number = number
        guard let d = try? Data(contentsOf: sourceDir.appendingPathComponent(item.file)), let full = NSBitmapImageRep(data: d)?.cgImage else { fail("picture not found or unreadable: \(item.file)") }
        let whole = CGRect(x: 0, y: 0, width: full.width, height: full.height)
        let a = item.crop ?? [0, 0, whole.width, whole.height]
        guard a.count == 4, a[2] >= 1, a[3] >= 1, whole.contains(CGRect(x: a[0], y: a[1], width: a[2], height: a[3])),
              let part = full.cropping(to: CGRect(x: a[0], y: a[1], width: a[2], height: a[3])) else { fail("crop is outside the picture: \(item.file)") }
        cg = part; w = Double(part.width); h = Double(part.height)
        guard (1...2).contains(item.boxes.count), item.boxes.allSatisfy({ $0.count == 4 && $0[2] > 0 && $0[3] > 0 }) else { fail("one or two boxes [x, y, width, height] needed: \(item.file)") }
        boxes = item.boxes.map { CGRect(x: $0[0] - a[0], y: $0[1] - a[1], width: $0[2], height: $0[3]) }
        let all = CGRect(x: 0, y: 0, width: w, height: h)
        guard boxes.allSatisfy({ all.contains($0) }) else { fail("box is outside the picture: \(item.file)") }
        if let arrow = item.arrow, !["top", "left", "right"].contains(arrow) { fail("arrow must be top, left or right: \(item.file)") }
        let iw = cg.width, ih = cg.height
        gray = [UInt8](repeating: 0, count: iw * ih)
        gray.withUnsafeMutableBytes { p in
            let c = CGContext(data: p.baseAddress, width: iw, height: ih, bitsPerComponent: 8, bytesPerRow: iw, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
            c.draw(cg, in: CGRect(x: 0, y: 0, width: iw, height: ih))
        }
    }
    var extent: CGRect { boxes.dropFirst().reduce(boxes[0]) { $0.union($1) } }
    /// Only large windows are zoomed: narrow target, or text that would be under 20 px high in the film.
    var zoomed: Bool {
        if mode != "auto" { return mode == "on" }
        if let z = item.zoom { return z }
        let s = min(1840 / w, 920 / h)
        return h > 900 && (boxes.contains { $0.width < w / 4 } || s * (item.textHeight ?? 24) < 20)
    }
    /// How much text or symbols lie under one arrow segment (pixels of the original)?
    func cost(_ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ half: Double) -> Double {
        let iw = cg.width, sx = x0 == x1 ? half : 0, sy = y0 == y1 ? half : 0; var s = 0.0
        let ax = Int(max(1, min(x0, x1) - sx)), ex = Int(min(w, max(x0, x1) + sx))
        let ay = Int(max(1, min(y0, y1) - sy)), ey = Int(min(h, max(y0, y1) + sy))
        guard ax < ex, ay < ey else { return 0 }
        for y in stride(from: ay, to: ey, by: 2) { for x in stride(from: ax, to: ex, by: 2) {
            let a = Int(gray[y * iw + x])
            if abs(a - Int(gray[y * iw + x - 1])) + abs(a - Int(gray[(y - 1) * iw + x])) > 24 { s += 1 }
        } }
        return s
    }
}

/// Caption band with number and sentence; returns its height. Draws only when draw == true.
@discardableResult
func caption(_ p: Picture, width: Double, k: Double, draw: Bool) -> Double {
    let margin = 40 * k, size = 50 * k, circle = 84 * k, air = 26 * k
    let style = NSMutableParagraphStyle(); style.lineBreakMode = .byWordWrapping
    let sentence = prefix.isEmpty ? p.item.text : prefix + " " + p.item.text
    let text = NSAttributedString(string: sentence, attributes: [.font: font(size, .bold), .foregroundColor: ink, .paragraphStyle: style])
    let x = margin + circle + air, w = width - x - margin
    let th = text.boundingRect(with: NSSize(width: w, height: 1e5), options: [.usesLineFragmentOrigin]).height.rounded(.up)
    let inner = max(th, circle) + 2 * air
    if draw {
        accent.setFill(); NSBezierPath(ovalIn: NSRect(x: margin, y: (inner - circle) / 2, width: circle, height: circle)).fill()
        let digits = "\(p.number)"
        let number = NSAttributedString(string: digits, attributes: [.font: font(size * (digits.count > 2 ? 0.7 : 0.95), .heavy), .foregroundColor: ink])
        let ns = number.size(); number.draw(at: NSPoint(x: margin + (circle - ns.width) / 2, y: (inner - ns.height) / 2))
        text.draw(with: NSRect(x: x, y: (inner - th) / 2, width: w, height: th), options: [.usesLineFragmentOrigin])
    }
    return inner
}

func frame(_ q: NSRect, _ line: Double, _ k: Double) {
    let corner = min(16 * k, min(q.width, q.height) / 3)
    let p = NSBezierPath(roundedRect: q, xRadius: corner, yRadius: corner); p.lineWidth = line; accent.setStroke(); p.stroke()
}

/// Frames and arrows. The picture lies at (ox, oy) in scale s; arrows start at height start.
/// The path that covers the least picture content wins.
func marks(_ p: Picture, ox: Double, oy: Double, s: Double, k: Double, start: Double) {
    let line = 6 * k, margin = 40 * k, half = 18 * k / s
    let places = p.boxes.map { NSRect(x: ox + $0.minX * s, y: oy + $0.minY * s, width: $0.width * s, height: $0.height * s) }
    for (ri, r) in p.boxes.enumerated() {
        let q = places[ri].insetBy(dx: -line / 2, dy: -line / 2), corner = min(16 * k, min(q.width, q.height) / 3)
        var best = Double.infinity, points: [NSPoint] = []
        func consider(_ way: String, _ path: [NSPoint], _ base: Double) {
            if let fixed = p.item.arrow, fixed != way { return }
            var sum = base
            for (oi, o) in places.enumerated() where oi != ri {
                let obstacle = o.insetBy(dx: -20 * k, dy: -20 * k)
                for n in 1..<path.count where NSRect(x: min(path[n - 1].x, path[n].x), y: min(path[n - 1].y, path[n].y),
                                                     width: max(1, abs(path[n].x - path[n - 1].x)), height: max(1, abs(path[n].y - path[n - 1].y))).intersects(obstacle) { sum += 1e6 }
            }
            if sum < best { best = sum; points = path }
        }
        for n in 0...60 {
            let x = q.minX + corner + (q.width - 2 * corner) * Double(n) / 60, bx = (x - ox) / s
            consider("top", [NSPoint(x: x, y: start), NSPoint(x: x, y: q.minY)], p.cost(bx, 0, bx, r.minY, half) + abs(Double(n) / 60 - 0.5) * 6)
        }
        let lx = ox - margin * 0.55, rx = ox + p.w * s + margin * 0.55
        for n in 0...20 {
            let y = q.minY + corner + (q.height - 2 * corner) * Double(n) / 20, by = (y - oy) / s, extra = 25 + abs(Double(n) / 20 - 0.5) * 6
            consider("left", [NSPoint(x: lx, y: start), NSPoint(x: lx, y: y), NSPoint(x: q.minX, y: y)], p.cost(0, by, r.minX, by, half) + extra)
            consider("right", [NSPoint(x: rx, y: start), NSPoint(x: rx, y: y), NSPoint(x: q.maxX, y: y)], p.cost(r.maxX, by, p.w, by, half) + extra)
        }
        guard points.count > 1 else { fail("no arrow path: \(p.item.file)") }
        let end = points.last!, before = points[points.count - 2]
        let l = max(1, hypot(end.x - before.x, end.y - before.y)), dx = (end.x - before.x) / l, dy = (end.y - before.y) / l
        let head = min(30 * k, l * 0.8), wide = head * 0.62
        let shaft = NSBezierPath(); shaft.lineWidth = line * 1.25; shaft.lineJoinStyle = .round; shaft.lineCapStyle = .round
        shaft.move(to: points[0]); for q in points.dropFirst().dropLast() { shaft.line(to: q) }
        shaft.line(to: NSPoint(x: end.x - dx * head * 0.8, y: end.y - dy * head * 0.8))
        let tip = NSBezierPath(); tip.move(to: end)
        tip.line(to: NSPoint(x: end.x - dx * head - dy * wide, y: end.y - dy * head + dx * wide))
        tip.line(to: NSPoint(x: end.x - dx * head + dy * wide, y: end.y - dy * head - dx * wide)); tip.close()
        frame(q, line, k); accent.setStroke(); accent.setFill(); shaft.stroke(); tip.fill()
    }
}

/// Finished still picture, with a magnifier to its right if wanted
func still(_ p: Picture, magnifier: Bool) -> CGImage {
    let v = max(1, (1300 / max(p.w, p.h)).rounded(.up)), w = p.w * v, h = p.h * v
    var k = max(w / 1800, h / 830)
    var lenses: [(area: CGRect, m: Double)] = []
    // at least 1.5 times, even if the frame is almost as wide as the window
    let panel = max(w * 0.95, p.boxes.map { $0.width * 1.1 * 1.5 * v }.max()!)
    if magnifier {
        k = max((w + panel) / 1800, h / 830)
        let n = Double(p.boxes.count), high = (h - 40 * k * (n - 1)) / n
        for r in p.boxes.sorted(by: { $0.minY < $1.minY }) {
            let m = min(3.5 * v, panel / (r.width * 1.1), high / (r.height * 1.15)) // output pixels per original pixel
            let aw = min(p.w, panel / m), ah = min(p.h, high / m, max(r.height * 1.15, r.height + 160))
            let ax = min(max(0, r.midX - aw / 2), p.w - aw), ay = min(max(0, r.midY - ah / 2), p.h - ah)
            lenses.append((CGRect(x: ax, y: ay, width: aw, height: ah).integral.intersection(CGRect(x: 0, y: 0, width: p.w, height: p.h)), m))
        }
    }
    let margin = 40 * k, width = w + 2 * margin + (magnifier ? (lenses.map { $0.area.width * $0.m }.max()! + 1.5 * margin) : 0)
    let inner = caption(p, width: width, k: k, draw: false), band = inner + 34 * k
    let c = canvas(Int(width.rounded(.up)), Int((band + h + margin).rounded(.up)))
    caption(p, width: width, k: k, draw: true)
    paint(c, p.cg, CGRect(x: margin, y: band, width: w, height: h))
    marks(p, ox: margin, oy: band, s: v, k: k, start: inner)
    let sum = lenses.reduce(0) { $0 + $1.area.height * $1.m } + margin * Double(max(0, lenses.count - 1))
    var y = band + max(0, (h - sum) / 2)
    for g in lenses {
        let z = CGRect(x: w + 2.5 * margin, y: y, width: g.area.width * g.m, height: g.area.height * g.m)
        paint(c, p.cg.cropping(to: g.area)!, z); frame(z, 6 * k, k); y += z.height + margin
    }
    return c.makeImage()!
}

// ---- Film ----
let FW = 1920.0, FH = 1080.0, fps = 30
var framesSent = 0
func filmFrame(_ draw: (CGContext) -> Void) -> CGImage { let c = canvas(Int(FW), Int(FH)); draw(c); return c.makeImage()! }
func smooth(_ t: Double) -> Double { let x = min(1, max(0, t)); return x * x * x * (x * (6 * x - 15) + 10) }

/// t = 0 whole window, t = 1 moved in
func move(_ p: Picture, _ t: Double) -> CGImage {
    filmFrame { c in
        let inner = caption(p, width: FW, k: 1, draw: false), top = inner + 24
        let field = CGRect(x: 40, y: top, width: FW - 80, height: FH - top - 24)
        let s0 = min(field.width / p.w, field.height / p.h), u = p.extent
        let o0 = CGPoint(x: field.midX - p.w * s0 / 2, y: field.midY - p.h * s0 / 2)
        let s1 = max(s0, min(3.5 * s0, field.width * 0.9 / u.width, field.height * 0.86 / u.height))
        func place(_ middle: Double, _ from: Double, _ to: Double, _ length: Double) -> Double {
            length * s1 <= to - from ? (from + to - length * s1) / 2 : min(from, max(to - length * s1, (from + to) / 2 - middle * s1))
        }
        let o1 = CGPoint(x: place(u.midX, field.minX, field.maxX, p.w), y: place(u.midY, field.minY, field.maxY, p.h))
        let s = s0 * pow(s1 / s0, smooth(t)), a = s1 > s0 ? (s - s0) / (s1 - s0) : 0
        let m = CGPoint(x: (o0.x + u.midX * s0) * (1 - a) + (o1.x + u.midX * s1) * a, y: (o0.y + u.midY * s0) * (1 - a) + (o1.y + u.midY * s1) * a)
        let o = CGPoint(x: m.x - u.midX * s, y: m.y - u.midY * s)
        c.saveGState(); c.clip(to: field.insetBy(dx: t == 0 ? -40 : 0, dy: 0))
        paint(c, p.cg, CGRect(x: o.x, y: o.y, width: p.w * s, height: p.h * s))
        if t > 0 { for r in p.boxes { frame(NSRect(x: o.x + r.minX * s, y: o.y + r.minY * s, width: r.width * s, height: r.height * s).insetBy(dx: -3, dy: -3), 6, 1) } }
        c.restoreGState()
        if t == 0 { marks(p, ox: o.x, oy: o.y, s: s, k: 0.8, start: inner) }
        caption(p, width: FW, k: 1, draw: true)
    }
}
func send(_ image: CGImage, _ count: Int) {
    let c = canvas(Int(FW), Int(FH)); paint(c, image, CGRect(x: 0, y: 0, width: FW, height: FH))
    let d = Data(bytes: c.data!, count: Int(FW * FH) * 4)
    for _ in 0..<count { FileHandle.standardOutput.write(d) }
    framesSent += count
}

// ---- Check the whole list before anything is written ----
let entries = list.images.enumerated().map { (number: $1.number ?? $0 + 1, item: $1) }
guard !entries.isEmpty else { fail("the list contains no images") }
guard Set(entries.map(\.number)).count == entries.count else { fail("a number is used twice") }
guard Set(entries.map { $0.item.output.lowercased() }).count == entries.count else { fail("an output name is used twice") }
let sources = Set(entries.map { sourceDir.appendingPathComponent($0.item.file).resolvingSymlinksInPath().path.lowercased() })
for e in entries {
    guard !e.item.output.contains("/"), e.item.output.lowercased().hasSuffix(".png") else { fail("output must be a plain file name ending in .png: \(e.item.output)") }
    guard !sources.contains(outputDir.appendingPathComponent(e.item.output).resolvingSymlinksInPath().path.lowercased()) else { fail("output would overwrite an original: \(e.item.output)") }
    guard !e.item.text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { fail("text missing: \(e.item.file)") }
}
let chosen = entries.filter { only.isEmpty || only.contains($0.number) }
guard only.isSubset(of: Set(entries.map(\.number))) else { fail("--only names a number that is not in the list") }
for e in chosen { autoreleasepool {
    let p = Picture(e.item, e.number)
    if caption(p, width: FW, k: 1, draw: false) > 340 { fail("text too long, one short sentence please: \(e.item.file)") }
} }

if film {
    struct Test: Encodable { let number: Int; let text, image: String; let start, end: Double }
    struct Timeline: Encodable { let title: String; let fps: Int; let duration: Double; let tests: [Test] }
    var tests: [Test] = []
    func seconds() -> Double { (Double(framesSent) / Double(fps) * 1000).rounded() / 1000 }
    let title = titleArgument ?? list.title ?? (language == "de" ? "Zum Ansehen" : "For review")
    let subtitle = subtitleArgument ?? list.subtitle ?? ""
    var last = filmFrame { _ in
        func row(_ s: String, _ size: Double, _ weight: NSFont.Weight, _ y: Double) {
            var size = size, t: NSAttributedString
            repeat { t = NSAttributedString(string: s, attributes: [.font: font(size, weight), .foregroundColor: ink]); size *= 0.9 } while t.size().width > FW - 160 && size > 10
            t.draw(at: NSPoint(x: (FW - t.size().width) / 2, y: y))
        }
        row(title, 110, .heavy, 370); row(subtitle, 58, .medium, 590)
        accent.setFill(); NSBezierPath(roundedRect: NSRect(x: 860, y: 540, width: 200, height: 10), xRadius: 5, yRadius: 5).fill()
    }
    send(last, 3 * fps)
    for e in chosen { autoreleasepool {
        let p = Picture(e.item, e.number), zoom = p.zoomed, start = seconds()
        let first = zoom ? move(p, 0) : filmFrame { c in
            let b = still(p, magnifier: false), s = min(FW / Double(b.width), FH / Double(b.height)), w = Double(b.width) * s, h = Double(b.height) * s
            paint(c, b, CGRect(x: (FW - w) / 2, y: (FH - h) / 2, width: w, height: h))
        }
        let old = last, n = fps / 2
        for j in 1...n { autoreleasepool { send(filmFrame { c in
            let full = CGRect(x: 0, y: 0, width: FW, height: FH); paint(c, old, full); paint(c, first, full, smooth(Double(j) / Double(n))) }, 1) } }
        if zoom {
            send(first, 2 * fps)
            for j in 1..<fps { autoreleasepool { send(move(p, Double(j) / Double(fps)), 1) } }
            last = move(p, 1); send(last, 4 * fps + 1)
        } else { last = first; send(first, 4 * fps + fps / 2) }
        tests.append(Test(number: p.number, text: e.item.text, image: e.item.output, start: start, end: seconds()))
    } }
    if let path = timelinePath {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]
        do { try encoder.encode(Timeline(title: title, fps: fps, duration: seconds(), tests: tests)).write(to: URL(fileURLWithPath: path)) }
        catch { fail("cannot write the timeline: \(path)") }
    }
} else {
    do {
        try FileManager.default.createDirectory(at: outputDir, withIntermediateDirectories: true)
        for e in chosen { try autoreleasepool {
            let p = Picture(e.item, e.number)
            try NSBitmapImageRep(cgImage: still(p, magnifier: p.zoomed)).representation(using: .png, properties: [:])!
                .write(to: outputDir.appendingPathComponent(e.item.output))
            print(e.item.output)
        } }
    } catch { fail("cannot write to the output folder: \(error.localizedDescription)") }
}
