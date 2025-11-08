import cohere
from typing import List
from app.core.config import COHERE_API_KEY
import logging

logger = logging.getLogger(__name__)

class Embedder:
    """Service untuk menggenerate embedding dari teks menggunakan Cohere"""
    
    def __init__(self):
        try:
            self.co = cohere.Client(COHERE_API_KEY)
            logger.info("Cohere client berhasil diinisialisasi")
        except Exception as e:
            logger.error(f"Error inisialisasi Cohere client: {str(e)}")
            raise Exception(f"Gagal menginisialisasi Cohere client: {str(e)}")
    
    def generate_embeddings(self, text_list: List[str], input_type: str = "search_document") -> List[List[float]]:
        """
        Generate embeddings untuk list teks (alias untuk embed_texts untuk kompatibilitas)
        
        Args:
            text_list: List teks yang akan di-embed
            input_type: Tipe input untuk Cohere ("search_document", "search_query", "classification", "clustering")
            
        Returns:
            List embeddings (List[List[float]])
        """
        return self.embed_texts(text_list, input_type)
    
    def embed_texts(self, text_list: List[str], input_type: str = "search_document") -> List[List[float]]:
        """
        Generate embeddings untuk list teks
        
        Args:
            text_list: List teks yang akan di-embed
            input_type: Tipe input untuk Cohere ("search_document", "search_query", "classification", "clustering")
            
        Returns:
            List embeddings (List[List[float]])
        """
        try:
            if not text_list:
                return []
            
            # Filter teks kosong
            filtered_texts = [text for text in text_list if text.strip()]
            
            if not filtered_texts:
                return []
            
            logger.info(f"Generating embeddings untuk {len(filtered_texts)} teks")
            
            response = self.co.embed(
                texts=filtered_texts,
                model="embed-multilingual-v3.0",
                input_type=input_type
            )
            
            logger.info(f"Berhasil generate {len(response.embeddings)} embeddings")
            return response.embeddings
            
        except Exception as e:
            logger.error(f"Error saat generate embeddings: {str(e)}")
            raise Exception(f"Gagal generate embeddings: {str(e)}")
    
    def embed_single_text(self, text: str, input_type: str = "search_document") -> List[float]:
        """
        Generate embedding untuk single teks
        
        Args:
            text: Teks yang akan di-embed
            input_type: Tipe input untuk Cohere
            
        Returns:
            Single embedding (List[float])
        """
        if not text.strip():
            raise ValueError("Teks tidak boleh kosong")
        
        embeddings = self.embed_texts([text], input_type)
        return embeddings[0] if embeddings else []
    
    def get_embedding_dimension(self) -> int:
        """
        Mendapatkan dimensi embedding dari model Cohere
        
        Returns:
            Dimensi embedding (int)
        """
        try:
            # Test dengan teks dummy untuk mendapatkan dimensi
            test_embedding = self.embed_single_text("test")
            return len(test_embedding)
        except Exception as e:
            logger.error(f"Error mendapatkan dimensi embedding: {str(e)}")
            # Default dimension untuk embed-multilingual-v3.0
            return 1024

# Instance global untuk digunakan di router
embedder = Embedder()