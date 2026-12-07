from fastapi import HTTPException, UploadFile
from io import BytesIO
from zipfile import BadZipFile, ZipFile

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 40 * 1024 * 1024
MIME_BY_EXTENSION = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
}


async def read_valid_upload(file: UploadFile) -> tuple[str, bytes, str, str]:
    filename = file.filename or ""
    if not filename or len(filename) > 255 or "/" in filename or "\\" in filename or filename in {".", ".."}:
        raise HTTPException(status_code=422, detail="A safe filename is required")
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in MIME_BY_EXTENSION:
        raise HTTPException(status_code=415, detail="Upload a PDF, DOCX, TXT, or Markdown file")
    expected_mime = MIME_BY_EXTENSION[extension]
    supplied_mime = (file.content_type or "application/octet-stream").lower()
    if supplied_mime not in {expected_mime, "application/octet-stream"} and not (extension == ".md" and supplied_mime == "text/plain"):
        raise HTTPException(status_code=415, detail="File type does not match its extension")
    parts, total = [], 0
    while chunk := await file.read(1024 * 1024):
        total += len(chunk)
        if total > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="File exceeds the 10 MB upload limit")
        parts.append(chunk)
    content = b"".join(parts)
    if not content:
        raise HTTPException(status_code=422, detail="File is empty")
    if extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise HTTPException(status_code=415, detail="File content is not a PDF")
    elif extension == ".docx":
        try:
            with ZipFile(BytesIO(content)) as archive:
                entries = archive.infolist()
                if (not any(entry.filename == "word/document.xml" for entry in entries)
                        or len(entries) > 500
                        or any(entry.flag_bits & 1 or entry.file_size > MAX_DOCX_UNCOMPRESSED_BYTES for entry in entries)
                        or sum(entry.file_size for entry in entries) > MAX_DOCX_UNCOMPRESSED_BYTES):
                    raise HTTPException(status_code=415, detail="DOCX file is invalid or exceeds processing limits")
        except BadZipFile:
            raise HTTPException(status_code=415, detail="File content is not a DOCX") from None
    elif b"\x00" in content:
        raise HTTPException(status_code=415, detail="Text files cannot contain binary data")
    return filename, content, expected_mime, extension
