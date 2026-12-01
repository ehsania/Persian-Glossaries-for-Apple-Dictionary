#!/usr/bin/env swift
// Generates the DMG backgrounds: with a real drop target and instructions-only.
// Usage: swift scripts/make_dmg_background.swift packaging/dmg

import AppKit
import Foundation

let width: CGFloat = 720
let height: CGFloat = 440

func color(_ hex: UInt32, alpha: CGFloat = 1) -> NSColor {
    NSColor(
        srgbRed: CGFloat((hex >> 16) & 0xff) / 255,
        green: CGFloat((hex >> 8) & 0xff) / 255,
        blue: CGFloat(hex & 0xff) / 255,
        alpha: alpha
    )
}

let ink = color(0x1D1B19)
let muted = color(0x77716B)
let red = color(0xD7263D)
let paper = color(0xFBF9F6)
let card = color(0xF3EEE7)
let line = color(0xE8E2DA)

func drawText(
    _ text: String,
    x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat,
    size: CGFloat,
    weight: NSFont.Weight = .regular,
    color: NSColor,
    align: NSTextAlignment = .right,
    rtl: Bool = false
) {
    let paragraph = NSMutableParagraphStyle()
    paragraph.alignment = align
    paragraph.baseWritingDirection = rtl ? .rightToLeft : .leftToRight
    paragraph.lineSpacing = 3
    let attributes: [NSAttributedString.Key: Any] = [
        .font: NSFont.systemFont(ofSize: size, weight: weight),
        .foregroundColor: color,
        .paragraphStyle: paragraph,
    ]
    NSAttributedString(string: text, attributes: attributes)
        .draw(
            with: NSRect(x: x, y: y, width: w, height: h),
            options: [.usesLineFragmentOrigin, .usesFontLeading]
        )
}

func roundedCard(_ rect: NSRect, fill: NSColor, stroke: NSColor) {
    let path = NSBezierPath(roundedRect: rect, xRadius: 22, yRadius: 22)
    fill.setFill()
    path.fill()
    stroke.setStroke()
    path.lineWidth = 1.5
    path.stroke()
}

func drawArrow() {
    let arrow = NSBezierPath()
    arrow.move(to: NSPoint(x: 292, y: 235))
    arrow.line(to: NSPoint(x: 420, y: 235))
    arrow.lineWidth = 6
    arrow.lineCapStyle = .round
    red.setStroke()
    arrow.stroke()

    let head = NSBezierPath()
    head.move(to: NSPoint(x: 426, y: 235))
    head.line(to: NSPoint(x: 400, y: 249))
    head.line(to: NSPoint(x: 400, y: 221))
    head.close()
    red.setFill()
    head.fill()
}

func render(withTarget: Bool, to name: String) {
    guard let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil,
        pixelsWide: Int(width),
        pixelsHigh: Int(height),
        bitsPerSample: 8,
        samplesPerPixel: 4,
        hasAlpha: true,
        isPlanar: false,
        colorSpaceName: .deviceRGB,
        bytesPerRow: 0,
        bitsPerPixel: 0
    ) else {
        fatalError("could not create bitmap")
    }
    rep.size = NSSize(width: width, height: height)

    NSGraphicsContext.saveGraphicsState()
    guard let context = NSGraphicsContext(bitmapImageRep: rep) else {
        fatalError("could not create graphics context")
    }
    NSGraphicsContext.current = context

    paper.setFill()
    NSRect(x: 0, y: 0, width: width, height: height).fill()

    // Red accent bar.
    red.setFill()
    NSRect(x: 0, y: height - 6, width: width, height: 6).fill()

    // Header.
    drawText(
        "فرهنگ انگلیسی–فارسی",
        x: 40, y: 372, w: 640, h: 44,
        size: 30, weight: .bold, color: ink, rtl: true
    )
    drawText(
        "Persian English Dictionary  ·  macOS",
        x: 40, y: 346, w: 640, h: 22,
        size: 12.5, color: muted, align: .left
    )
    line.setFill()
    NSRect(x: 40, y: 334, width: 640, height: 1).fill()

    // Left: the dictionary bundle (Finder draws the real icon here).
    roundedCard(NSRect(x: 105, y: 170, width: 130, height: 130), fill: card, stroke: line)
    drawText(
        "واژه‌نامه",
        x: 95, y: 140, w: 150, h: 24,
        size: 13, weight: .semibold, color: ink, align: .center, rtl: true
    )

    drawArrow()

    // Right: a real Dictionaries drop target, or a path card.
    if withTarget {
        roundedCard(NSRect(x: 475, y: 170, width: 130, height: 130), fill: card, stroke: line)
    } else {
        roundedCard(NSRect(x: 465, y: 170, width: 150, height: 130), fill: card, stroke: line)
        drawText(
            "پوشهٔ مقصد",
            x: 465, y: 282, w: 150, h: 20,
            size: 11.5, color: muted, align: .center, rtl: true
        )
        drawText(
            "\u{200E}~/Library/Dictionaries\u{200E}",
            x: 465, y: 214, w: 150, h: 46,
            size: 11.5, color: ink, align: .center
        )
    }
    drawText(
        "Dictionaries",
        x: 465, y: 140, w: 150, h: 22,
        size: 13, weight: .semibold, color: ink, align: .center
    )
    if withTarget {
        drawText(
            "\u{200E}~/Library\u{200E}",
            x: 465, y: 120, w: 150, h: 18,
            size: 10.5, color: muted, align: .center
        )
    }

    // Bottom steps.
    if withTarget {
        drawText(
            "۱. واژه‌نامه را روی پوشهٔ Dictionaries رها کنید.",
            x: 40, y: 76, w: 640, h: 24,
            size: 15, color: ink, rtl: true
        )
    } else {
        drawText(
            "۱. واژه‌نامه را به \u{200E}~/Library/Dictionaries\u{200E} منتقل کنید.",
            x: 40, y: 76, w: 640, h: 24,
            size: 15, color: ink, rtl: true
        )
    }
    drawText(
        "۲. در Settings برنامهٔ Dictionary آن را فعال کنید.",
        x: 40, y: 48, w: 640, h: 24,
        size: 15, color: ink, rtl: true
    )
    drawText(
        "Dictionary → File → Open Dictionaries Folder",
        x: 40, y: 18, w: 640, h: 20,
        size: 11, color: muted, align: .left
    )

    NSGraphicsContext.restoreGraphicsState()

    guard let data = rep.representation(using: .png, properties: [:]) else {
        fatalError("could not encode PNG")
    }
    let url = URL(fileURLWithPath: name)
    do {
        try data.write(to: url)
        print("wrote \(name)")
    } catch {
        fatalError("could not write \(name): \(error)")
    }
}

let outputDirectory = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "packaging/dmg"
try? FileManager.default.createDirectory(
    atPath: outputDirectory,
    withIntermediateDirectories: true
)

render(withTarget: true, to: "\(outputDirectory)/background.png")
render(withTarget: false, to: "\(outputDirectory)/background-instructions.png")
