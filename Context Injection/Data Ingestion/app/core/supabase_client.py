import psycopg2
import psycopg2.extras
from psycopg2.extras import Json
from app.core.config import DB_CONFIG
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    """Client untuk menghandle operasi database Supabase"""
    
    def __init__(self):
        self.db_config = DB_CONFIG
    
    def get_connection(self):
        """Mendapatkan koneksi database"""
        try:
            return psycopg2.connect(**self.db_config)
        except Exception as e:
            logger.error(f"Error connecting to database: {str(e)}")
            raise Exception(f"Database connection failed: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test koneksi ke database"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.close()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def insert_chunks(self, chunks_data: List[Dict[str, Any]], table_name: str) -> bool:
        """
        Insert chunks ke table Supabase
        
        Args:
            chunks_data: List berisi data chunks dengan format:
                        [{"content": str, "metadata": dict, "embedding": list}]
            table_name: Nama table tujuan
            
        Returns:
            bool: Status success
        """
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            for chunk_data in chunks_data:
                content = chunk_data.get("content", "")
                metadata = chunk_data.get("metadata", {})
                embedding = chunk_data.get("embedding", None)
                
                if embedding:
                    cur.execute(f"""
                        INSERT INTO {table_name} (content, metadata, embedding)
                        VALUES (%s, %s, %s)
                    """, (content, Json(metadata), embedding))
                else:
                    cur.execute(f"""
                        INSERT INTO {table_name} (content, metadata)
                        VALUES (%s, %s)
                    """, (content, Json(metadata)))
            
            conn.commit()
            cur.close()
            conn.close()
            
            logger.info(f"Successfully inserted {len(chunks_data)} chunks to {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error inserting chunks to {table_name}: {str(e)}")
            raise Exception(f"Insert failed: {str(e)}")
    
    def insert_chunks_to_supabase(self, chunks, base_metadata, bab_metadata, table_name):
        """Legacy function untuk backward compatibility"""
        conn = self.get_connection()
        cur = conn.cursor()
        
        for chunk_text, line_from, line_to, embedding in chunks:
            metadata = {
                **base_metadata,
                **bab_metadata,
                "loc": {"lines": {"from": line_from, "to": line_to}}
            }
            cur.execute(f"""
                INSERT INTO {table_name} (content, metadata, embedding)
                VALUES (%s, %s, %s)
            """, (chunk_text, Json(metadata), embedding))
        
        conn.commit()
        cur.close()
        conn.close()
    
    def get_available_tables(self) -> List[str]:
        """Mendapatkan list table yang tersedia"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
            """)

            tables = [row[0] for row in cur.fetchall()]

            cur.close()
            conn.close()

            return tables

        except Exception as e:
            logger.error(f"Error getting available tables: {str(e)}")
            raise Exception(f"Failed to get tables: {str(e)}")

    def get_table_count(self, table_name: str) -> int:
        """Mendapatkan jumlah record di table"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cur.fetchone()[0]

            cur.close()
            conn.close()

            return count

        except Exception as e:
            logger.error(f"Error getting count for table {table_name}: {str(e)}")
            raise Exception(f"Failed to get count: {str(e)}")

    def clear_table(self, table_name: str) -> bool:
        """Menghapus semua data di table"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute(f"DELETE FROM {table_name}")
            deleted_count = cur.rowcount

            conn.commit()
            cur.close()
            conn.close()

            logger.info(f"Deleted {deleted_count} records from {table_name}")
            return True

        except Exception as e:
            logger.error(f"Error clearing table {table_name}: {str(e)}")
            raise Exception(f"Failed to clear table: {str(e)}")

    def search_similar(self, query_embedding: List[float], table_name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search similar content berdasarkan embedding"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            cur.execute(f"""
                SELECT content, metadata, embedding <-> %s as distance 
                FROM {table_name} 
                ORDER BY embedding <-> %s 
                LIMIT %s
            """, (query_embedding, query_embedding, limit))

            results = cur.fetchall()

            cur.close()
            conn.close()

            return [dict(row) for row in results]

        except Exception as e:
            logger.error(f"Error searching similar content: {str(e)}")
            raise Exception(f"Search failed: {str(e)}")

# Instance global untuk digunakan di router
supabase_client = SupabaseClient()

# Legacy functions untuk backward compatibility
def get_connection():
    return supabase_client.get_connection()

def insert_chunks_to_supabase(chunks, base_metadata, bab_metadata, table_name):
    return supabase_client.insert_chunks_to_supabase(chunks, base_metadata, bab_metadata, table_name)
