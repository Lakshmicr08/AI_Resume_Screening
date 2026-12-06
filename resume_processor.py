
import pymupdf
from docx import Document


def extract_pdf_text(file_bytes):
    """Extract text from a PDF resume."""

    text = ""

    pdf = pymupdf.open(stream=file_bytes, filetype="pdf")

    for page in pdf:
        text += page.get_text() + "\n"

    pdf.close()

    return text.strip()


def extract_docx_text(file_bytes):
    """Extract text from a Word resume."""

    import io

    document = Document(io.BytesIO(file_bytes))

    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)

    # Also extract text from tables
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text.append(cell.text)

    return "\n".join(text)


def extract_txt_text(file_bytes):
    """Extract text from a TXT resume."""

    return file_bytes.decode("utf-8", errors="replace")


def extract_resume_text(uploaded_file):
    """Identify file type and extract its text."""

    file_name = uploaded_file.name.lower()

    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):
        return extract_pdf_text(file_bytes)

    elif file_name.endswith(".docx"):
        return extract_docx_text(file_bytes)

    elif file_name.endswith(".txt"):
        return extract_txt_text(file_bytes)

    else:
        raise ValueError("Unsupported resume file format.")
