#!/usr/bin/env python3
# Copyright 2026 Philterd, LLC.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Generate the PDF documents that the PDF cases use.

Writes documents/pdf/*.pdf. The output is the same on every run, so a document
can always be regenerated and shown to hold only the invented text below. With
--check, writes nothing and fails if a committed document differs.

A PDF is written by hand rather than with a library, so that a library's version
cannot change the bytes.
"""

import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "documents" / "pdf"

SSN = "Patient SSN 123-45-6789 on file."
CLEAN = "Nothing sensitive here."
CLEAN_2 = "Nothing sensitive on this page either."
UNDER_BOX = "Project codename Bluebird is internal."

# Each page is its line of text, or that line and the text of a FreeText annotation.
DOCUMENTS = {
    "ssn-then-two-clean-pages.pdf": [SSN, CLEAN, CLEAN_2],
    "ssn-clean-page-codename.pdf": [SSN, CLEAN, UNDER_BOX],
    "two-clean-pages.pdf": [CLEAN, CLEAN_2],
    "ssn-in-annotation.pdf": [CLEAN, (CLEAN_2, SSN)],
}


def stream(content: str, extra: str = "") -> str:
    return f"<< {extra}/Length {len(content)} >>\nstream\n{content}\nendstream"


def build(pages: list) -> bytes:
    """A PDF with one line of 12 point Helvetica at (72, 700) on each Letter page."""
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    kids = []
    for page in pages:
        text, note = page if isinstance(page, tuple) else (page, None)
        objects.append(stream(f"BT /F1 12 Tf 72 700 Td ({text}) Tj ET"))
        contents = len(objects)
        annots = ""
        if note:
            objects.append(stream(f"BT /F1 12 Tf 4 8 Td ({note}) Tj ET",
                                  "/Type /XObject /Subtype /Form /BBox [0 0 300 24] /Resources << /Font << /F1 3 0 R >> >> "))
            objects.append(f"<< /Type /Annot /Subtype /FreeText /Rect [72 600 372 624] /F 4 /DA (/F1 12 Tf 0 g) "
                           f"/Contents ({note}) /AP << /N {len(objects)} 0 R >> >>")
            annots = f" /Annots [{len(objects)} 0 R]"
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {contents} 0 R "
                       f"/Resources << /Font << /F1 3 0 R >> >>{annots} >>")
        kids.append(f"{len(objects)} 0 R")
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"

    out = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n".encode("ascii")
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii")
    out += b"".join(f"{offset:010d} 00000 n \n".encode("ascii") for offset in offsets)
    return out + f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii")


def main() -> int:
    check = "--check" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    wrong = []
    for name, pages in DOCUMENTS.items():
        path, body = OUT / name, build(pages)
        if check:
            if not path.is_file() or path.read_bytes() != body:
                wrong.append(name)
        else:
            path.write_bytes(body)
    wrong += [p.name for p in OUT.glob("*.pdf") if p.name not in DOCUMENTS]
    if wrong:
        print(f"documents/pdf does not match this script: {', '.join(sorted(wrong))}", file=sys.stderr)
        return 1
    print(f"OK  {len(DOCUMENTS)} document(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
