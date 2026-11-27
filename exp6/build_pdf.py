#!/usr/bin/env python3
"""Stamp the required student footer onto the rendered Exp 6 PDF."""

from __future__ import annotations

import io
import shutil
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

BASE = Path(__file__).resolve().parent
RAW = Path("/tmp/report.pdf")
PDF = BASE / "CS23I1022 Exp6.pdf"
WORKSPACE_PDF = BASE.parent / "CS23I1022 Exp6.pdf"


def stamp_footers() -> None:
    reader = PdfReader(str(RAW))
    writer = PdfWriter()
    total = len(reader.pages)

    for number, page in enumerate(reader.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        packet = io.BytesIO()
        pdf = canvas.Canvas(packet, pagesize=(width, height))
        pdf.setStrokeColorRGB(0.75, 0.79, 0.82)
        pdf.setLineWidth(0.6)
        pdf.line(42, 34, width - 42, 34)
        pdf.setFont("Helvetica", 8)
        pdf.setFillColorRGB(0.32, 0.37, 0.41)
        pdf.drawString(42, 22, "Arpit Kumar Singh (CS23I1022) • Exp 6: Host Firewall and Network IDS")
        pdf.setFont("Helvetica-Bold", 8)
        pdf.setFillColorRGB(0.20, 0.30, 0.38)
        pdf.drawRightString(width - 42, 22, f"Page {number} of {total}")
        pdf.save()
        packet.seek(0)
        page.merge_page(PdfReader(packet).pages[0])
        writer.add_page(page)

    with PDF.open("wb") as output:
        writer.write(output)
    shutil.copyfile(PDF, WORKSPACE_PDF)


if __name__ == "__main__":
    if not RAW.exists() or RAW.stat().st_size == 0:
        raise SystemExit("Render exp6/report.html to /tmp/report.pdf with LibreOffice first")
    stamp_footers()
    print(f"Wrote {WORKSPACE_PDF}")
