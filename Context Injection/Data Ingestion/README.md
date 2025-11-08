# RAG Processing Pipeline

Simple step-by-step Context Injection processing pipeline: Extract → Preprocess → Chunk → Embed & Insert

## 🚀 Quick Start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start server**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Open API docs**
   ```
   http://localhost:8000/docs
   ```

## 📋 Step-by-Step Process

### Step 1: Extract PDF

**Option A: Simple extraction**
- **Endpoint**: `POST /step1/extract-pdf`
- **Input**: PDF file only
- **Output**: Raw extracted text

**Option B: Extract by chapters**
- **Endpoint**: `POST /step1/extract-by-chapter`
- **Input**: PDF file + chapter list + offset
- **Output**: Text per chapter

**Chapter format example**:
```json
[
    {"bab": "1", "judul": "Serunya Gerak di Tempat", "halaman_buku": 1},
    {"bab": "2", "judul": "Asyiknya Gerak Berpindah Tempat", "halaman_buku": 33},
    {"bab": "3", "judul": "Bergerak Menggunakan Benda", "halaman_buku": 71}
]
```
**Offset**: PDF page = book page + offset (example: offset = 8)

### Step 2: Preprocess Text

**Option A: Clean single text**
- **Endpoint**: `POST /step2/clean-text`
- **Input**: Raw text from Step 1A
- **Output**: Cleaned text with statistics

**Option B: Clean chapter texts**
- **Endpoint**: `POST /step2/clean-chapters` 
- **Input**: Chapters from Step 1B
- **Output**: Cleaned chapters with statistics

**Cleaning operations**:
- Remove headers (Bab X, Kelas VI, etc.)
- Remove duplicate headings
- Remove repeated lines
- Normalize symbols
- Remove figure/table captions
- Remove index and answer key sections

### Step 3: Chunk Text

**Option A: Chunk single text**
- **Endpoint**: `POST /step3/chunk-text`
- **Input**: Cleaned text from Step 2A
- **Output**: Chunks using both spacy and recursive methods

**Option B: Chunk chapter texts**
- **Endpoint**: `POST /step3/chunk-chapters`
- **Input**: Cleaned chapters from Step 2B
- **Output**: Chunks for each chapter using both methods

**Chunking methods**:
- **Spacy**: Sentence-based chunking
- **Recursive**: Paragraph → sentence → word splitting

### Step 4: Embed & Insert

**Option A: Single text**
- **Endpoint**: `POST /step4/embed-and-insert`
- **Input**: Chunks from Step 3A + table name + metadata
- **Output**: Inserts to `{table_name}_spacy` and `{table_name}_recursive`

**Option B: Chapters**
- **Endpoint**: `POST /step4/embed-and-insert-chapters`
- **Input**: Chapter chunks from Step 3B + table name + metadata
- **Output**: Inserts to both tables with chapter metadata

## 🗃️ Database Structure

Tables are automatically created as:
- `{table_name}_spacy` - for spacy chunks
- `{table_name}_recursive` - for recursive chunks

Each table contains:
- `content` (TEXT) - chunk text
- `metadata` (JSONB) - chapter/chunk metadata  
- `embedding` (vector) - Cohere embeddings

## 📝 Example Usage

### Complete workflow in `/docs`:

1. **Upload PDF** → `/step1/extract-by-chapter`
2. **Copy result** → paste to `/step2/clean-chapters`
3. **Copy result** → paste to `/step3/chunk-chapters`
4. **Copy result** → paste to `/step4/embed-and-insert-chapters`

### Example metadata:
```json
{
    "source": "textbook",
    "subject": "pendidikan_jasmani", 
    "grade_level": "1",
    "book_name": "Buku Penjaskes Kelas 1"
}
```

## �️ Configuration

Environment variables in `.env` (optional):
```
COHERE_API_KEY=your_cohere_key
SUPABASE_HOST=your_host
SUPABASE_PORT=6543
SUPABASE_DB=postgres
SUPABASE_USER=your_user
SUPABASE_PASSWORD=your_password
```

## 🧪 Testing

Use the `/docs` interface at `http://localhost:8000/docs` to test each step sequentially. Each step's output can be directly used as input for the next step.

## 📊 Output

Final result: Two database tables with embedded chunks ready for RAG retrieval:
- Spacy method chunks in `{table_name}_spacy`
- Recursive method chunks in `{table_name}_recursive`