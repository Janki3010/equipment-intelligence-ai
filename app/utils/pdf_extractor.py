import fitz

def extract_pdf_pages(file_path: str) -> dict:
    """
    Extract text from a PDF page by page.
    """

    extracted_pages = []

    try:
        with fitz.open(file_path) as pdf:
            if pdf.is_encrypted:
                raise ValueError(
                    "Password-protected PDFs are not supported."
                )

            metadata = pdf.metadata or {}

            for page_index in range(pdf.page_count):

                page = pdf.load_page(page_index)

                # Extract text in reading order
                text = page.get_text("text", sort=True)

                extracted_pages.append({
                    "page_number": page_index + 1,
                    "extracted_text": text.strip(),
                })

            full_text = "\n".join(
                page["extracted_text"]
                for page in extracted_pages
            )

            if not full_text.strip():
                raise ValueError(
                    "No extractable text found. "
                    "This PDF may be scanned."
                )

            return {
                "file_name": metadata.get("title"),
                "total_pages": pdf.page_count,
                "metadata": metadata,
                "pages": extracted_pages,
            }

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            f"Unable to process PDF: {exc}"
        ) from exc
