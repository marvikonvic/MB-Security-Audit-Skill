"""Local PDF layout with Qt's offscreen renderer. Only plain text reaches the painter."""
import os
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QGuiApplication, QImage, QImageReader,
                           QPageLayout, QPainter, QPdfWriter, QTextLayout, QTextOption)

from report import require


def logo(raw):
    source = QBuffer()
    source.setData(raw)
    source.open(QIODevice.OpenModeFlag.ReadOnly)
    fmt = b"png" if raw.startswith(b"\x89PNG\r\n\x1a\n") else b"jpeg"
    require(fmt == b"png" or raw.startswith(b"\xff\xd8"), "Expected PNG or JPEG")
    reader = QImageReader(source, QByteArray(fmt))
    reader.setAutoDetectImageFormat(False)
    size = reader.size()
    require(size.isValid() and size.width()*size.height() <= 4000000, "Invalid logo size")
    if size.width() > 400 or size.height() > 160:
        reader.setScaledSize(size.scaled(400, 160, Qt.AspectRatioMode.KeepAspectRatio))
    original = reader.read()
    require(not original.isNull(), "Invalid logo")
    image = QImage(original.size(), QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    with QPainter(image) as painter:
        painter.drawImage(0, 0, original)
    target = QBuffer()
    target.open(QIODevice.OpenModeFlag.WriteOnly)
    require(image.save(target, "PNG"), "Cannot encode logo")
    return bytes(target.data())


def wrap(text, font, width, device):
    layout = QTextLayout(text, font, device)
    options = QTextOption()
    options.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
    layout.setTextOption(options)
    layout.beginLayout()
    lines = []
    while True:
        line = layout.createLine()
        if not line.isValid():
            break
        line.setLineWidth(width)
        start = line.textStart()
        lines.append(text.encode("utf-16-le")[2*start:2*(start+line.textLength())].decode("utf-16-le"))
    layout.endLayout()
    return lines or [""]


def pdf(path, model, images, t):
    from professional_exports import cover, heading, sections
    if os.name != "nt":
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    application = QGuiApplication.instance() or QGuiApplication(["MB"])
    require(application is not None, "No font service")
    brand = model["brand"]
    family = "Arial" if brand["font"] == "sans" else "Times New Roman"
    accent = QColor(brand["color"])
    ink = QColor("#162e3d")
    file = QPdfWriter(str(path))
    file.setResolution(96)
    file.setPageOrientation(QPageLayout.Orientation.Landscape)
    file.setTitle(t[model["kind"]])
    w, h = file.width(), file.height()
    number = 0

    def page():
        nonlocal number
        if number:
            require(file.newPage(), "PDF page failed")
        number += 1
        painter.fillRect(24, 12, w-48, 6, accent)
        painter.setPen(ink)
        painter.setFont(QFont(family, 9))
        painter.drawText(28, h-14, brand["classification"][:48])
        painter.drawText(w-400, h-14, brand["number"][:32]+"   /   "+str(number))
        painter.save()
        painter.translate(w/2, h/2)
        painter.rotate(-25)
        painter.setOpacity(.09)
        painter.setFont(QFont(family, min(52, 690//len(brand["watermark"]))))
        painter.drawText(QRectF(-w/2, -80, w, 160), Qt.AlignmentFlag.AlignCenter, brand["watermark"])
        painter.restore()
        return 38

    def row(values, size=9, fill=False, headers=None):
        nonlocal y
        font = QFont(family, size)
        col = (w-56)//len(values)
        cells = [wrap(v, font, col-16, file) for v in values]
        gap = 2*size
        height = max(map(len, cells))*gap + 10
        if y+height > h-42 and height < h-80:
            y = page()
            if headers:
                row(headers, fill=True)
        for i in range(max(map(len, cells))):
            if y+gap+10 > h-42:
                y = page()
                if headers:
                    row(headers, fill=True)
            if fill:
                painter.fillRect(28, y, w-56, gap+3, QColor("#e7eff4"))
            painter.setFont(font)
            for j, lines in enumerate(cells):
                if i < len(lines):
                    painter.drawText(36+j*col, y+gap-3, lines[i])
            y += gap
        y += 9

    with QPainter(file) as painter:
        require(painter.isActive(), "Cannot create PDF")
        y = page()
        for index, raw in enumerate(images):
            image = QImage.fromData(raw)
            painter.drawImage(QRectF(36+index*220, y, image.width()/2, image.height()/2), image)
        y += 95 if images else 40
        row([t[model["kind"]]], 24)
        for line in cover(model, t):
            row([line], 12)
        previous = None
        for view, title, columns, rows in sections(model, t):
            if previous is not view:
                y = page()
                row([heading(view)], 16)
                previous = view
            if y+110 > h-42:
                y = page()
            row([title], 12)
            row(columns, fill=True)
            for values in rows:
                row(values, headers=columns)
