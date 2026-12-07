"""Synthetic PDF/DOCX upload, indexing, search and workspace-isolation smoke.

Run only against the disposable local API on 127.0.0.1:18002. It creates
synthetic workspaces and deletes its uploaded documents after validation.
"""

import json
import time
from io import BytesIO
from secrets import token_urlsafe
from uuid import uuid4

import httpx
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.parser import PDFParser


def synthetic_pdf(text: str) -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    content = DecodedStreamObject()
    content.set_data(f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(content)
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }),
        }),
    })
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def synthetic_docx(text: str) -> bytes:
    document = Document()
    document.add_paragraph(text)
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def account(client: httpx.Client, suffix: str) -> dict:
    response = client.post("/auth/register", json={
        "email": f"formats-{suffix}@example.com",
        "password": token_urlsafe(24),
        "workspace_name": f"Formats fixture {suffix}",
    })
    assert response.status_code == 201, (response.status_code, response.text)
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def wait_for_index(client: httpx.Client, headers: dict, job_id: str) -> float:
    started = time.monotonic()
    while time.monotonic() - started < 120:
        response = client.get(f"/jobs/{job_id}", headers=headers)
        assert response.status_code == 200, (response.status_code, response.text)
        status = response.json()["status"]
        assert status != "failed", response.text
        if status == "completed":
            return round(time.monotonic() - started, 2)
        time.sleep(2)
    raise AssertionError(f"Indexing timed out for job {job_id}")


def main() -> None:
    suffix = uuid4().hex
    cases = [
        ("pdf", synthetic_pdf(f"The synthetic PDF release marker is amber {suffix}."), "application/pdf", "PDF"),
        ("docx", synthetic_docx(f"The synthetic DOCX release marker is cobalt {suffix}."),
         "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "DOCX"),
    ]
    assert "synthetic PDF release marker" in PDFParser().parse(cases[0][1])
    results = []
    with httpx.Client(base_url="http://127.0.0.1:18002", timeout=60) as client:
        owner = account(client, suffix)
        outsider = account(client, f"other-{suffix}")
        for extension, content, mime, label in cases:
            uploaded = client.post("/documents/upload", headers=owner, files={
                "file": (f"synthetic.{extension}", content, mime),
            })
            assert uploaded.status_code == 201, (label, uploaded.status_code, uploaded.text)
            document_id = uploaded.json()["document_id"]
            preview = client.get(f"/documents/{document_id}/preview", headers=owner)
            assert preview.status_code == 200 and f"synthetic {label} release marker" in preview.json()["text"]
            assert client.get(f"/documents/{document_id}/preview", headers=outsider).status_code == 404
            elapsed = wait_for_index(client, owner, uploaded.json()["indexing_job_id"])
            found = client.post("/api/search", headers=owner, json={"query": f"synthetic {label} release marker"})
            assert found.status_code == 200 and any(item["document_id"] == document_id for item in found.json())
            other = client.post("/api/search", headers=outsider, json={"query": f"synthetic {label} release marker"})
            assert other.status_code == 200 and all(item["document_id"] != document_id for item in other.json())
            deleted = client.delete(f"/documents/{document_id}", headers=owner)
            assert deleted.status_code == 200, (deleted.status_code, deleted.text)
            results.append({"format": label, "index_seconds": elapsed, "preview": "passed", "search": "passed", "isolation": "passed"})
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
