from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest
from docx import Document
from fastapi import HTTPException, UploadFile

from app.parser import get_parser
from app.services import upload_validation


def uploaded(content: bytes) -> UploadFile:
    return UploadFile(filename="synthetic.docx", file=BytesIO(content), headers={
        "content-type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    })


@pytest.mark.asyncio
async def test_valid_docx_reaches_the_parser():
    document = Document()
    document.add_paragraph("The synthetic release marker is cobalt.")
    stream = BytesIO()
    document.save(stream)

    _, content, mime, extension = await upload_validation.read_valid_upload(uploaded(stream.getvalue()))

    assert extension == ".docx"
    assert "synthetic release marker is cobalt" in get_parser(mime, extension).parse(content)


@pytest.mark.asyncio
@pytest.mark.parametrize("content", [b"not a document", b"PK\x03\x04not a valid archive"])
async def test_broken_docx_is_rejected(content):
    with pytest.raises(HTTPException) as error:
        await upload_validation.read_valid_upload(uploaded(content))
    assert error.value.status_code == 415


@pytest.mark.asyncio
async def test_compressed_docx_with_oversized_extracted_content_is_rejected(monkeypatch):
    monkeypatch.setattr(upload_validation, "MAX_DOCX_UNCOMPRESSED_BYTES", 50)
    stream = BytesIO()
    with ZipFile(stream, "w", ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", "x" * 51)

    with pytest.raises(HTTPException) as error:
        await upload_validation.read_valid_upload(uploaded(stream.getvalue()))
    assert error.value.status_code == 415
