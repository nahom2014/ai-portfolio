import re
from pathlib import Path

from docx import Document
from docx.table import Table
from pypdf import PdfReader


def read_docx(path: Path) -> str:
    lines = []
    for block in Document(str(path)).iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                lines.append(" | ".join(cell.text for cell in row.cells))
        elif block.style.name.startswith("Heading"):
            lines.append("# " + block.text)
        elif block.text.strip():
            lines.append(block.text)
    return "\n".join(lines)


def read_pdf(path: Path) -> str:
    lines = []
    for page in PdfReader(path).pages:
        for line in page.extract_text().splitlines():
            line = line.strip()
            if not line:
                continue
            # A PDF has no heading styles, so guess from the number: "2. バックアップ"
            if re.match(r"\d+(\.\d+)*\. \S", line):
                lines.append("# " + line)
            elif lines and not lines[-1].startswith("# "):
                # A PDF breaks lines in the middle of a word, so join them again
                space = " " if lines[-1][-1].isascii() and line[0].isascii() else ""
                lines[-1] += space + line
            else:
                lines.append(line)
    return "\n".join(lines)


def read_document(path: Path) -> str:
    if path.suffix == ".docx":
        return read_docx(path)
    if path.suffix == ".pdf":
        return read_pdf(path)
    raise ValueError(f"Unsupported file type: {path.name}")


def list_documents() -> list[Path]:
    # Skip hidden files, and the "~$" files Word makes while a document is open
    return sorted(
        path for path in Path("docs").iterdir()
        if path.suffix in (".docx", ".pdf") and not path.name.startswith((".", "~"))
    )


if __name__ == "__main__":
    for path in list_documents():
        print(f"\n===== {path.name} =====")
        print(read_document(path))