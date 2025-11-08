import os
from dotenv import load_dotenv

load_dotenv()  # opsional, jika pakai .env file

# API Key & DB Config
COHERE_API_KEY = os.getenv(
    "COHERE_API_KEY",
    "kUvNF1azjT6QKNFIa1p5d81tQeF0ZamzAb7JyXp9"
)
DB_CONFIG = {
    "host": os.getenv(
        "SUPABASE_HOST",
        "aws-0-ap-southeast-1.pooler.supabase.com"
    ),
    "port": int(os.getenv("SUPABASE_PORT", 6543)),
    "dbname": os.getenv("SUPABASE_DB", "postgres"),
    "user": os.getenv("SUPABASE_USER", "postgres.bwmfkhwqplymhnwnkwmz"),
    "password": os.getenv("SUPABASE_PASSWORD", "AM!5Y.pvr%6J?Vk")
}
