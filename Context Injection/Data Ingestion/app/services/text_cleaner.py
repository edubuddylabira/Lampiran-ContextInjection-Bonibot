import re
from typing import List, Dict, Any

class TextCleaner:
    """Service untuk membersihkan teks hasil ekstraksi PDF"""
    
    def __init__(self):
        pass
    
    def remove_headers(self, text: str) -> str:
        """Menghapus header seperti 'Bab X', 'Kelas VI', dsb"""
        lines = text.split("\n")
        lines = [line for line in lines if not (
            "Pendidikan Pancasila untuk SD/MI" in line or
            "Pendidikan Jasmani, Olahraga, dan Kesehatan untuk SD/MI" in line or
            "Pendidikan Jasmani, Olahraga, dan Kesehatan SD/MI" in line or
            "Bukupaket.com" in line or
            line.strip().startswith("Bab ") or
            line.strip().endswith("Kelas I") or
            line.strip().endswith("Kelas II") or
            line.strip().endswith("Kelas III") or
            line.strip().endswith("Kelas IV") or
            line.strip().endswith("Kelas V") or
            line.strip().endswith("Kelas VI")
        )]
        return "\n".join(lines)
    
    def remove_chapter_headers(self, text: str) -> str:
        """Menghapus header bab seperti '=== BAB I: Judul ===' untuk keperluan save to file"""
        # Remove lines that match chapter header patterns
        lines = text.split("\n")
        cleaned = []
        for line in lines:
            # Skip lines that look like chapter headers with === or similar patterns
            if not (
                re.match(r"^\s*=+\s*BAB\s+[IVX]+.*=+\s*$", line.strip(), re.IGNORECASE) or
                re.match(r"^\s*=+\s*Bab\s+\d+.*=+\s*$", line.strip(), re.IGNORECASE) or
                re.match(r"^\s*-+\s*BAB\s+[IVX]+.*-+\s*$", line.strip(), re.IGNORECASE) or
                re.match(r"^\s*-+\s*Bab\s+\d+.*-+\s*$", line.strip(), re.IGNORECASE)
            ):
                cleaned.append(line)
        return "\n".join(cleaned)

    def normalize_symbols(self, text: str) -> str:
        """Normalisasi simbol-simbol khusus"""
        # Replace bullet-like symbols with dash
        text = text.replace("⁍", "-")
        text = text.replace("\xa0", " ").replace("	", " ")
        return text
    
    def remove_figure_table_captions(self, text: str) -> str:
        """Hapus baris yang diawali Gambar/Tabel lalu diikuti angka"""
        lines = text.split("\n")
        cleaned = []
        for line in lines:
            if not re.match(r"^\s*(Gambar|Tabel)\s+\d+(\.\d+)?", line.strip()):
                cleaned.append(line)
        return "\n".join(cleaned)
    
    def remove_repeated_lines(self, text: str) -> str:
        """Menghapus baris yang berulang"""
        lines = text.split("\n")
        cleaned = []
        prev_line = ""
        for line in lines:
            if line.strip() != prev_line.strip():
                cleaned.append(line)
            prev_line = line
        return "\n".join(cleaned)
    
    def remove_duplicate_headings(self, text: str) -> str:
        """Menghapus heading duplikat seperti 'A. A.'"""
        return re.sub(r'\b([A-Z])\. \1\. ', r'\1. ', text)
    
    def remove_index_section(self, text: str) -> str:
        """Menghapus bagian indeks"""
        return re.sub(r'Indeks(.|\n)*?(?=Kunci\s+Jawaban|$)', '', text, flags=re.IGNORECASE)
    
    def remove_answer_keys_section(self, text: str) -> str:
        """Menghapus bagian kunci jawaban"""
        return re.sub(r'Kunci\s+Jawaban(.|\n)*$', '', text, flags=re.IGNORECASE)
    
    def remove_lines_with_excessive_symbols(self, text: str, threshold: int = 3) -> str:
        """
        Menghapus baris yang mengandung simbol berulang lebih dari threshold kali berturut-turut
        Contoh: 'Nama : ........' akan dihapus karena terlalu banyak titik berturut-turut
        """
        lines = text.split("\n")
        cleaned = []
        
        # Common symbols that often appear repetitively in forms/templates
        repetitive_symbols = ['.', '_', '-', '=', '*', '~', ':', ';', ',', ' ']
        
        for line in lines:
            should_remove = False
            
            # Check for excessive sequential symbols
            for symbol in repetitive_symbols:
                # Pattern to match symbol repeated more than threshold times
                pattern = re.escape(symbol) + f"{{{threshold},}}"
                if re.search(pattern, line):
                    should_remove = True
                    break
            
            # Additional patterns for common form-like structures
            form_patterns = [
                r'^\s*\w+\s*:\s*[._-]{6,}\s*$',  # "Nama: ......" or "Kelas: ___"
                r'^\s*[._-]{6,}\s*$',            # Lines with only dots/dashes/underscores
                r'^\s*\(\s*[._-]{6,}\s*\)\s*$',  # "(......)" patterns
                r'^\s*\d+\.\s*[._-]{6,}\s*$',   # "1. ......" numbered form items
            ]
            
            for pattern in form_patterns:
                if re.match(pattern, line.strip()):
                    should_remove = True
                    break
            
            if not should_remove:
                cleaned.append(line)
        
        return "\n".join(cleaned)
    
    def clean_text(self, text: str) -> str:
        """Fungsi utama untuk membersihkan teks"""
        text = self.remove_headers(text)
        text = self.remove_duplicate_headings(text)
        text = self.remove_repeated_lines(text)
        text = self.normalize_symbols(text)
        text = self.remove_figure_table_captions(text)
        text = self.remove_lines_with_excessive_symbols(text)
        text = self.remove_index_section(text)
        text = self.remove_answer_keys_section(text)
        return text.strip()
    
    def clean_text_for_save(self, text: str) -> str:
        """Fungsi untuk membersihkan teks yang akan disimpan ke file (tanpa chapter headers)"""
        text = self.clean_text(text)  # Apply all standard cleaning
        text = self.remove_chapter_headers(text)  # Additional: remove chapter headers for save
        return text.strip()
    
    def extract_per_bab(self, pdf_document, bab_list: List[Dict], offset: int = 0) -> List[Dict[str, Any]]:
        """Ekstraksi teks per bab dari PDF document"""
        extracted_texts = []
        
        for i in range(len(bab_list)):
            bab = bab_list[i]
            start = bab["halaman_buku"] + offset  # Mulai dari isi (bukan cover)
            end = (bab_list[i + 1]["halaman_buku"] + offset - 1) if i + 1 < len(bab_list) else len(pdf_document)
            
            teks = ""
            for page_num in range(start, end):
                if page_num < len(pdf_document):
                    page = pdf_document.load_page(page_num)
                    teks += page.get_text() + "\n"
            
            konten_bersih = self.clean_text(teks)
            
            extracted_texts.append({
                "bab": bab["bab"],
                "judul": bab["judul"],
                "konten": konten_bersih,
                "halaman_mulai": start,
                "halaman_selesai": end - 1,
                "total_karakter": len(konten_bersih)
            })
        
        return extracted_texts
    
    def print_extracted_text(self, extracted_texts: List[Dict[str, Any]]) -> None:
        """Fungsi untuk menampilkan hasil ekstraksi ke layar"""
        for item in extracted_texts:
            print(f"\n\n===== Bab {item['bab']}: {item['judul']} =====\n")
            print(item["konten"])
    
    def save_to_plain_text(self, extracted_texts: List[Dict[str, Any]], output_dir: str, base_filename: str = "extracted_text") -> None:
        """Fungsi untuk menyimpan hasil ke file .txt"""
        import os
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        for item in extracted_texts:
            filename = f"{base_filename}_bab_{item['bab']}_{item['judul'].replace(' ', '_')}.txt"
            filepath = os.path.join(output_dir, filename)
            
            # Use clean_text_for_save to remove chapter headers
            content_for_save = self.clean_text_for_save(item['konten'])
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"Bab {item['bab']}: {item['judul']}\n\n")
                f.write(content_for_save)
            print(f"Sukses: Bab {item['bab']} disimpan ke {filepath}")

# Instance global untuk digunakan di router
text_cleaner = TextCleaner()

# Legacy functions for backward compatibility
def remove_headers(text: str) -> str:
    return text_cleaner.remove_headers(text)

def normalize_symbols(text: str) -> str:
    return text_cleaner.normalize_symbols(text)

def remove_figure_table_captions(text: str) -> str:
    return text_cleaner.remove_figure_table_captions(text)

def remove_repeated_lines(text: str) -> str:
    return text_cleaner.remove_repeated_lines(text)

def remove_duplicate_headings(text: str) -> str:
    return text_cleaner.remove_duplicate_headings(text)

def remove_index_section(text: str) -> str:
    return text_cleaner.remove_index_section(text)

def remove_answer_keys_section(text: str) -> str:
    return text_cleaner.remove_answer_keys_section(text)

def remove_lines_with_excessive_symbols(text: str, threshold: int = 3) -> str:
    return text_cleaner.remove_lines_with_excessive_symbols(text, threshold)

def clean_text(text: str) -> str:
    return text_cleaner.clean_text(text)

def remove_chapter_headers(text: str) -> str:
    return text_cleaner.remove_chapter_headers(text)

def clean_text_for_save(text: str) -> str:
    return text_cleaner.clean_text_for_save(text)

def extract_per_bab(pdf_document, bab_list: List[Dict], offset: int = 0) -> List[Dict[str, Any]]:
    return text_cleaner.extract_per_bab(pdf_document, bab_list, offset)

def print_extracted_text(extracted_texts: List[Dict[str, Any]]) -> None:
    return text_cleaner.print_extracted_text(extracted_texts)

def save_to_plain_text(extracted_texts: List[Dict[str, Any]], output_dir: str, base_filename: str = "extracted_text") -> None:
    return text_cleaner.save_to_plain_text(extracted_texts, output_dir, base_filename)
