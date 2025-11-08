import re
from typing import List, Tuple, Dict, Any
from langchain_text_splitters import SpacyTextSplitter, RecursiveCharacterTextSplitter

class Chunker:
    """Service untuk memecah teks menjadi chunk-chunk yang sesuai untuk embedding"""
    
    def __init__(self):
        pass
    
    def split_with_sentence(self, text: str, chunk_size: int = 350, chunk_overlap: int = 50) -> List[Tuple[str, int, int]]:
        """
        Split text menggunakan SpacyTextSplitter berdasarkan kalimat (sentence-based)
        
        Args:
            text: Teks yang akan di-chunk
            chunk_size: Ukuran maksimal chunk
            chunk_overlap: Overlap antar chunk
            
        Returns:
            List[(chunk_text, line_from, line_to)]
        """
        try:
            # Ganti newline yang tidak diikuti newline lain menjadi spasi
            text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
            
            splitter = SpacyTextSplitter(
                pipeline="sentencizer",
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            raw_chunks = splitter.split_text(text)
            
            chunks = []
            line_num = 1
            for chunk in raw_chunks:
                lines = chunk.split("\n")
                chunks.append((chunk.strip(), line_num, line_num + len(lines) - 1))
                line_num += len(lines)
            
            return chunks
            
        except Exception as e:
            # Fallback ke manual split jika spacy gagal
            return self._manual_sentence_split(text, chunk_size, chunk_overlap)
    
    def split_with_recursive(self, text: str, chunk_size: int = 350, chunk_overlap: int = 70) -> List[Tuple[str, int, int]]:
        """
        Split text menggunakan RecursiveCharacterTextSplitter (paragraph -> sentence -> word)
        
        Args:
            text: Teks yang akan di-chunk
            chunk_size: Ukuran maksimal chunk
            chunk_overlap: Overlap antar chunk
            
        Returns:
            List[(chunk_text, line_from, line_to)]
        """
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ".", " ", ""]
        )
        raw_chunks = splitter.split_text(text)
        
        chunks = []
        line_num = 1
        for chunk in raw_chunks:
            lines = chunk.split("\n")
            chunks.append((chunk, line_num, line_num + len(lines) - 1))
            line_num += len(lines)
        
        return chunks
    
    # Keep old method names for backward compatibility
    def split_with_spacy(self, text: str, chunk_size: int = 350, chunk_overlap: int = 50) -> List[Tuple[str, int, int]]:
        """Backward compatibility - delegates to split_with_sentence"""
        return self.split_with_sentence(text, chunk_size, chunk_overlap)
    
    def _manual_sentence_split(self, text: str, chunk_size: int, chunk_overlap: int) -> List[Tuple[str, int, int]]:
        """Manual sentence splitting sebagai fallback"""
        sentences = re.split(r'[.!?]+\s+', text)
        chunks = []
        current_chunk = ""
        line_num = 1
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                # Save current chunk
                lines = current_chunk.split("\n")
                chunks.append((current_chunk.strip(), line_num, line_num + len(lines) - 1))
                line_num += len(lines)
                
                # Start new chunk with overlap
                if chunk_overlap > 0:
                    overlap_text = current_chunk[-chunk_overlap:]
                    current_chunk = overlap_text + " " + sentence
                else:
                    current_chunk = sentence
            else:
                current_chunk += " " + sentence
        
        # Add remaining chunk
        if current_chunk.strip():
            lines = current_chunk.split("\n")
            chunks.append((current_chunk.strip(), line_num, line_num + len(lines) - 1))
        
        return chunks
    
    def preview_chunk_results(self, chunks: List[Tuple[str, int, int]], sample_count: int = 3) -> Dict[str, Any]:
        """
        Preview hasil chunking untuk validasi
        
        Args:
            chunks: List chunk hasil splitting
            sample_count: Jumlah sample yang ditampilkan
            
        Returns:
            Dictionary berisi statistik dan sample chunks
        """
        total_chunks = len(chunks)
        total_words = sum(len(chunk[0].split()) for chunk in chunks)
        avg_words_per_chunk = total_words / total_chunks if total_chunks > 0 else 0
        
        samples = []
        for i, (chunk_text, line_from, line_to) in enumerate(chunks[:sample_count], start=1):
            samples.append({
                "chunk_number": i,
                "line_range": f"{line_from}-{line_to}",
                "word_count": len(chunk_text.split()),
                "char_count": len(chunk_text),
                "preview": chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text
            })
        
        return {
            "total_chunks": total_chunks,
            "total_words": total_words,
            "average_words_per_chunk": round(avg_words_per_chunk, 2),
            "samples": samples
        }

# Instance global untuk digunakan di router
chunker = Chunker()