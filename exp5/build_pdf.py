#!/usr/bin/env python3
"""
build_pdf.py - Compile HTML report to professional PDF with exact custom footers on every page
Author: Arpit Kumar Singh (CS23I1022)
"""

import os
import subprocess
import io
import shutil
import pypdf
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HTML_PATH = "/home/arpit/cns/exp5/report.html"
RAW_PDF = "/tmp/exp5_raw.pdf"
FINAL_PDF = "/home/arpit/cns/exp5/CS23I1022 Exp5.pdf"
WORKSPACE_PDF = "/home/arpit/cns/CS23I1022 Exp5.pdf"

def render_html_to_raw_pdf():
    print(f"[*] Rendering {HTML_PATH} to raw PDF via Brave...")
    cmd = [
        "brave-browser",
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={RAW_PDF}",
        HTML_PATH
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode != 0 or not os.path.exists(RAW_PDF):
        raise RuntimeError("Failed to generate raw PDF from HTML")
    print(f"[+] Raw PDF generated: {RAW_PDF} ({os.path.getsize(RAW_PDF)} bytes)")

def stamp_footer():
    print("[*] Stamping custom footers on all pages...")
    reader = pypdf.PdfReader(RAW_PDF)
    writer = pypdf.PdfWriter()
    total_pages = len(reader.pages)
    print(f"[+] Total pages detected: {total_pages}")
    
    for i, page in enumerate(reader.pages):
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=A4)
        
        # Subtle divider line
        can.setStrokeColorRGB(0.75, 0.78, 0.82)
        can.setLineWidth(0.6)
        can.line(42, 34, 553, 34)
        
        # Left footer metadata: Full Name and Roll Number
        can.setFont("Helvetica", 8)
        can.setFillColorRGB(0.35, 0.38, 0.42)
        can.drawString(42, 22, "Arpit Kumar Singh (CS23I1022)  •  Exp 5: Network Traffic Generation & Packet Crafting")
        
        # Right footer: Page number
        can.setFont("Helvetica-Bold", 8)
        can.setFillColorRGB(0.2, 0.3, 0.4)
        can.drawRightString(553, 22, f"Page {i + 1} of {total_pages}")
            
        can.showPage()
        can.save()
        packet.seek(0)
        
        footer_reader = pypdf.PdfReader(packet)
        page.merge_page(footer_reader.pages[0])
        writer.add_page(page)
        
    with open(FINAL_PDF, "wb") as f:
        writer.write(f)
        
    print(f"[+] Final PDF successfully written to {FINAL_PDF}")
    shutil.copyfile(FINAL_PDF, WORKSPACE_PDF)
    print(f"[+] Synced copy to workspace: {WORKSPACE_PDF}")

def main():
    render_html_to_raw_pdf()
    stamp_footer()

if __name__ == "__main__":
    main()
