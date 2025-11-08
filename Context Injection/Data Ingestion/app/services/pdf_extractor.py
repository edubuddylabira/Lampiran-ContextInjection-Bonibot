import fitz  # PyMuPDF
from typing import Any, Dict, List, Optional


class PDFExtractor:
    """Service untuk ekstraksi teks dari file PDF menggunakan PyMuPDF"""
    
    def __init__(self):
        pass
    
    async def extract_text_from_bytes(self, pdf_bytes: bytes) -> str:
        """
        Ekstrak teks dari PDF dalam bentuk bytes
        
        Args:
            pdf_bytes: PDF file dalam bentuk bytes
            
        Returns:
            str: Teks yang diekstrak dari PDF
        """
        try:
            # Buka PDF dari bytes
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            extracted_text = ""
            
            # Iterasi setiap halaman
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                page_text = page.get_text()
                extracted_text += f"\n--- Halaman {page_num + 1} ---\n"
                extracted_text += page_text
                extracted_text += "\n"
            
            pdf_document.close()
            
            return extracted_text.strip()
            
        except Exception as e:
            raise Exception(f"Error saat ekstraksi PDF: {str(e)}")
    
    async def extract_text_by_chapters(
        self,
        pdf_bytes: bytes,
        chapters: List[Dict[str, Any]],
        offset: int,
    ) -> Dict[str, Any]:
        """Ekstrak teks PDF berdasarkan daftar bab."""

        if offset < 0:
            raise ValueError("Offset tidak boleh bernilai negatif")

        pdf_document = None

        try:
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

            extracted_chapters: List[Dict[str, Any]] = []

            for index, chapter in enumerate(chapters):
                start_page = chapter["halaman_buku"] + offset
                next_start_page = (
                    chapters[index + 1]["halaman_buku"] + offset
                    if index + 1 < len(chapters)
                    else len(pdf_document)
                )

                chapter_text_parts: List[str] = []
                last_page_loaded: Optional[int] = None

                for page_number in range(start_page, next_start_page):
                    if page_number >= len(pdf_document):
                        break

                    page = pdf_document.load_page(page_number)
                    chapter_text_parts.append(page.get_text())
                    chapter_text_parts.append("\n")
                    last_page_loaded = page_number

                chapter_text = "".join(chapter_text_parts)

                if last_page_loaded is None:
                    last_page_index = min(len(pdf_document) - 1, start_page) if len(pdf_document) > 0 else -1
                else:
                    last_page_index = last_page_loaded

                extracted_chapters.append(
                    {
                        "bab": chapter["bab"],
                        "judul": chapter["judul"],
                        "raw_text": chapter_text,
                        "start_page": start_page,
                        "end_page": last_page_index,
                        "character_count": len(chapter_text),
                    }
                )

            total_characters = sum(item["character_count"] for item in extracted_chapters)

            return {
                "chapters": extracted_chapters,
                "total_characters": total_characters,
            }

        except Exception as exc:
            raise Exception(f"Error saat ekstraksi bab: {str(exc)}")

        finally:
            if pdf_document is not None:
                pdf_document.close()

# Instance global untuk digunakan di router
pdf_extractor = PDFExtractor()