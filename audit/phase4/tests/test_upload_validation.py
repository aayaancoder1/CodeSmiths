from tempfile import SpooledTemporaryFile

import pytest
from fastapi import HTTPException, UploadFile

from app.services.upload_validation import MAX_UPLOAD_BYTES, read_valid_upload


def upload(filename, content, mime="application/octet-stream"):
    file = SpooledTemporaryFile(max_size=MAX_UPLOAD_BYTES + 2)
    file.write(content)
    file.seek(0)
    return UploadFile(filename=filename, file=file, headers={"content-type": mime})


@pytest.mark.asyncio
async def test_accepts_bounded_text_and_rejects_unsafe_uploads():
    good = upload("notes.md", b"# Synthetic note", "text/markdown")
    assert (await read_valid_upload(good))[1] == b"# Synthetic note"
    cases = [
        ("../notes.txt", b"hello", 422),
        ("notes.exe", b"hello", 415),
        ("notes.pdf", b"not a PDF", 415),
        ("notes.txt", b"a\x00b", 415),
        ("notes.txt", b"", 422),
        ("notes.txt", b"x" * (MAX_UPLOAD_BYTES + 1), 413),
    ]
    for filename, content, status in cases:
        file = upload(filename, content)
        with pytest.raises(HTTPException) as error:
            await read_valid_upload(file)
        assert error.value.status_code == status
