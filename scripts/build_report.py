#!/usr/bin/env python3
"""Convert the Markdown project report into a clean, editable Word document."""

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    normal = document.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9)
    normal.font.color.rgb = RGBColor(40, 54, 46)
    for heading_name, size in (("Title", 22), ("Heading 1", 15), ("Heading 2", 12)):
        style = document.styles[heading_name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(36, 92, 71)
    source = (ROOT / "docs" / "project_report.md").read_text(encoding="utf-8")
    for line in source.splitlines():
        text = line.strip()
        if not text:
            continue
        if text.startswith("# "):
            document.add_heading(text[2:], 0)
        elif text.startswith("## "):
            document.add_heading(text[3:], 1)
        elif text.startswith("**") and text.endswith("**"):
            document.add_paragraph(text.strip("*"), style="Subtitle")
        else:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.add_run(text.replace("**", "").replace("`", ""))
    footer = section.footer.paragraphs[0]
    footer.alignment = 2
    footer.add_run("AI-SS-007 · GANGA K R · DAS016904").font.size = Pt(8)
    destination = ROOT / "docs" / "project_report.docx"
    document.save(destination)
    print(f"Created {destination}")


if __name__ == "__main__":
    main()
