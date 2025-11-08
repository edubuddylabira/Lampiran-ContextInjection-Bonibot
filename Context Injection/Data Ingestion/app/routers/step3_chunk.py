from fastapi import APIRouter, HTTPException, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging

from app.services.chunker import chunker

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Step 3: Chunking"])

class ChunkResult(BaseModel):
    chunk_id: int
    text: str
    line_from: int
    line_to: int
    character_count: int
    word_count: int

class TextChunkInput(BaseModel):
    text: str = Field(..., description="Text to be chunked")
    method: str = Field(..., description="Chunking method: 'sentence', 'recursive', or 'both'")
    chunk_size: int = Field(default=350, ge=100, le=1000, description="Maximum characters per chunk")
    chunk_overlap: int = Field(default=50, ge=0, le=200, description="Characters to overlap between chunks")
    format: str = Field(default="detailed", description="Response format: 'simple' or 'detailed'")

class TextChunkResponse(BaseModel):
    sentence_chunks: Optional[List[ChunkResult]] = None
    recursive_chunks: Optional[List[ChunkResult]] = None
    chunks: Optional[List[str]] = None  # For simple format
    sentence_stats: Optional[Dict[str, float]] = None
    recursive_stats: Optional[Dict[str, float]] = None
    chunk_count: Optional[int] = None
    method: str
    chunk_size: int
    chunk_overlap: int
    status: str

class ChapterTextChunkInput(BaseModel):
    chapters: List[Dict[str, Any]] = Field(..., description="List of chapters with cleaned text")
    chunk_size: int = Field(default=350, ge=100, le=1000, description="Maximum characters per chunk")
    chunk_overlap: int = Field(default=50, ge=0, le=200, description="Characters to overlap between chunks")

class ChunkStatistics(BaseModel):
    total_chunks: int
    avg_chunk_size: float
    total_characters: int

class ChapterChunkResult(BaseModel):
    bab: str
    judul: str
    sentence_chunks: List[ChunkResult]
    recursive_chunks: List[ChunkResult]
    sentence_chunk_count: int
    recursive_chunk_count: int
    original_length: int
    cleaned_length: int

class ChapterChunkResponse(BaseModel):
    chapters: List[ChapterChunkResult]
    total_sentence_chunks: int
    total_recursive_chunks: int
    sentence_stats: ChunkStatistics
    recursive_stats: ChunkStatistics
    status: str

@router.post("/chunk-text", response_model=TextChunkResponse)
async def chunk_text(input_data: TextChunkInput):
    """
    Step 3: Universal text chunking endpoint
    
    Supports:
    - JSON input with all parameters
    - Form input for UI compatibility 
    - Single method or both methods
    - Simple or detailed response format
    """
    
    # Validate input before processing
    if not input_data.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    if input_data.method not in ["sentence", "recursive", "both"]:
        raise HTTPException(status_code=400, detail="Method must be 'sentence', 'recursive', or 'both'")
    
    try:
        logger.info(f"Chunking text with method: {input_data.method}, size: {len(input_data.text)} characters")
        
        sentence_chunks = None
        recursive_chunks = None
        sentence_results = []
        recursive_results = []
        
        # Apply chunking based on method
        if input_data.method in ["sentence", "both"]:
            sentence_chunks = chunker.split_with_sentence(
                input_data.text,
                input_data.chunk_size,
                input_data.chunk_overlap
            )
            
            sentence_results = [
                ChunkResult(
                    chunk_id=i + 1,
                    text=chunk_text,
                    line_from=line_from,
                    line_to=line_to,
                    character_count=len(chunk_text),
                    word_count=len(chunk_text.split())
                )
                for i, (chunk_text, line_from, line_to) in enumerate(sentence_chunks)
            ]
        
        if input_data.method in ["recursive", "both"]:
            recursive_chunks = chunker.split_with_recursive(
                input_data.text,
                input_data.chunk_size,
                input_data.chunk_overlap
            )
            
            recursive_results = [
                ChunkResult(
                    chunk_id=i + 1,
                    text=chunk_text,
                    line_from=line_from,
                    line_to=line_to,
                    character_count=len(chunk_text),
                    word_count=len(chunk_text.split())
                )
                for i, (chunk_text, line_from, line_to) in enumerate(recursive_chunks)
            ]
        
        # Calculate stats
        sentence_stats = None
        recursive_stats = None
        
        if sentence_results:
            sentence_stats = {
                "total_chunks": len(sentence_results),
                "avg_chunk_size": sum(r.character_count for r in sentence_results) / len(sentence_results),
                "total_characters": sum(r.character_count for r in sentence_results)
            }
        
        if recursive_results:
            recursive_stats = {
                "total_chunks": len(recursive_results),
                "avg_chunk_size": sum(r.character_count for r in recursive_results) / len(recursive_results),
                "total_characters": sum(r.character_count for r in recursive_results)
            }
        
        # Format response based on requested format
        if input_data.format == "simple":
            # Return simple format for UI compatibility
            if input_data.method == "sentence":
                chunks = [chunk_text for chunk_text, _, _ in sentence_chunks]
                chunk_count = len(chunks)
            elif input_data.method == "recursive":
                chunks = [chunk_text for chunk_text, _, _ in recursive_chunks]
                chunk_count = len(chunks)
            else:  # both
                # For "both", return sentence chunks in simple format by default
                chunks = [chunk_text for chunk_text, _, _ in sentence_chunks]
                chunk_count = len(chunks)
            
            return TextChunkResponse(
                chunks=chunks,
                chunk_count=chunk_count,
                method=input_data.method,
                chunk_size=input_data.chunk_size,
                chunk_overlap=input_data.chunk_overlap,
                status="success"
            )
        else:
            # Return detailed format
            sentence_count = len(sentence_results) if sentence_results else 0
            recursive_count = len(recursive_results) if recursive_results else 0
            logger.info(f"Chunking completed. Sentence: {sentence_count} chunks, Recursive: {recursive_count} chunks")
            
            return TextChunkResponse(
                sentence_chunks=sentence_results,
                recursive_chunks=recursive_results,
                sentence_stats=sentence_stats,
                recursive_stats=recursive_stats,
                method=input_data.method,
                chunk_size=input_data.chunk_size,
                chunk_overlap=input_data.chunk_overlap,
                status="success"
            )
        
    except HTTPException as http_exc:
        # Re-raise HTTP exceptions (like validation errors) as-is
        raise http_exc
    except Exception as e:
        logger.error(f"Error chunking text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chunking error: {str(e)}")

# Form-based endpoint for UI compatibility
@router.post("/chunk-text-form")
async def chunk_text_form(
    text: str = Form(...),
    method: str = Form(...),
    chunk_size: int = Form(350),
    chunk_overlap: int = Form(50)
):
    """
    Form-based endpoint for UI - delegates to main chunk-text endpoint
    """
    
    # Convert form data to Pydantic model and delegate
    input_data = TextChunkInput(
        text=text,
        method=method,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        format="simple"
    )
    
    return await chunk_text(input_data)


@router.get("/", response_class=HTMLResponse)
@router.get("/ui", response_class=HTMLResponse)
async def get_chunking_ui():
    """
    Enhanced web interface for text chunking with preview modal and copy options
    """
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Step 3: Text Chunking</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .form-group { margin-bottom: 15px; }
            textarea, input, select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
            textarea { height: 200px; resize: vertical; }
            button { background-color: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin-right: 10px; }
            button:hover { background-color: #0056b3; }
            .btn-secondary { background-color: #6c757d; }
            .btn-secondary:hover { background-color: #545b62; }
            .btn-success { background-color: #28a745; }
            .btn-success:hover { background-color: #218838; }
            .btn-warning { background-color: #ffc107; color: #000; }
            .btn-warning:hover { background-color: #e0a800; }
            .btn-danger { background-color: #dc3545; }
            .btn-danger:hover { background-color: #c82333; }
            .result { background-color: #f8f9fa; padding: 15px; border-radius: 4px; margin-top: 20px; }
            .stats { background-color: #e7f3ff; padding: 10px; margin: 10px 0; border-radius: 4px; }
            .step-nav { background-color: #2c3e50; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0; }
            .chunk-item { background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 15px; margin: 8px 0; border-radius: 4px; }
            .chunk-item .chunk-buttons { margin-top: 10px; }
            .chunk-item .chunk-buttons button { margin-right: 5px; font-size: 12px; padding: 5px 10px; }
            .params { display: flex; gap: 15px; align-items: center; margin: 15px 0; }
            
            /* Modal styles */
            .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); }
            .modal-content { background-color: white; margin: 5% auto; padding: 20px; border-radius: 8px; width: 85%; max-width: 900px; max-height: 80%; overflow-y: auto; position: relative; }
            .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 1px solid #dee2e6; }
            .modal-title { font-size: 18px; font-weight: bold; }
            .close { font-size: 28px; font-weight: bold; cursor: pointer; color: #aaa; }
            .close:hover { color: #000; }
            .modal-text { background-color: #f8f9fa; padding: 15px; border-radius: 4px; font-family: monospace; white-space: pre-wrap; word-wrap: break-word; line-height: 1.5; border: 1px solid #dee2e6; max-height: 400px; overflow-y: auto; }
            .modal-stats { background-color: #e7f3ff; padding: 10px; margin-bottom: 15px; border-radius: 4px; font-size: 14px; }
            .modal-buttons { margin-top: 15px; }
            
            /* Copy All section */
            .copy-all-section { background-color: #fff3cd; padding: 15px; margin: 20px 0; border-radius: 4px; border: 1px solid #ffeaa7; }
            .copy-format { margin: 10px 0; }
            .copy-format label { font-weight: bold; margin-right: 10px; }
            .copy-options { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 10px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div style="background: #007bff; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h1 style="margin: 0;">⚡ Step 3: Text Chunking</h1>
                    <div>
                        <a href="/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">🏠 Home</a>
                        <a href="/step2/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">← Step 2</a>
                        <a href="/step4/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">Step 4 →</a>
                    </div>
                </div>
                <p style="margin: 10px 0 0 0;">Split your cleaned text into smaller chunks for better processing</p>
            </div>
            
            <div style="margin-bottom: 20px;">
                <h3>⚡ Copy cleaned text from Step 2 → Chunk it → Copy to Step 4</h3>
                <p><strong>Instructions:</strong></p>
                <ol>
                    <li>Copy the cleaned text from Step 2 and paste it below</li>
                    <li>Choose your chunking method and parameters</li>
                    <li>Click "Chunk Text" to split it into smaller pieces</li>
                    <li>Preview individual chunks or copy all chunks for Step 4</li>
                </ol>
            </div>
            
            <form id="chunkForm">
                <label for="inputText"><strong>Input Text (from Step 2):</strong></label>
                <textarea id="inputText" placeholder="Paste your cleaned text here..."></textarea>
                
                <div class="params">
                    <label><strong>Method:</strong></label>
                    <select id="method">
                        <option value="sentence">Sentence (sentence-based)</option>
                        <option value="recursive">Recursive (paragraph-sentence-word)</option>
                    </select>
                    
                    <label><strong>Chunk Size:</strong></label>
                    <input type="number" id="chunkSize" value="350" min="100" max="1000">
                    
                    <label><strong>Overlap:</strong></label>
                    <input type="number" id="chunkOverlap" value="50" min="0" max="200">
                </div>
                
                <button type="submit">⚡ Chunk Text</button>
                <button type="button" onclick="clearAll()">🗑️ Clear All</button>
            </form>
            
            <div id="result" style="display: none;">
                <h3>✅ Text Chunks:</h3>
                <div class="stats">
                    <strong>Results:</strong> 
                    Created <span id="chunkCount"></span> chunks using <span id="usedMethod"></span> method
                    (Size: <span id="usedSize"></span>, Overlap: <span id="usedOverlap"></span>)
                </div>
                
                <!-- Copy All Section -->
                <div class="copy-all-section">
                    <h4>📋 Copy Chunks for Step 4:</h4>
                    <p>Choose how you want to copy the chunks for use in Step 4 (Embedding & Database):</p>
                    <div class="copy-options">
                        <div>
                            <button onclick="copyAllChunks('simple')" class="btn-success">📋 Copy All (Simple)</button>
                            <small style="display: block; margin-top: 5px;">Plain text separated by newlines</small>
                        </div>
                        <div>
                            <button onclick="copyAllChunks('separated')" class="btn-success">📋 Copy All (Separated)</button>
                            <small style="display: block; margin-top: 5px;">With chunk separators for clarity</small>
                        </div>
                        <div>
                            <button onclick="copyAllChunks('json')" class="btn-warning">📋 Copy as JSON</button>
                            <small style="display: block; margin-top: 5px;">Structured format with metadata</small>
                        </div>
                        <div>
                            <button onclick="downloadChunks()" class="btn-secondary">💾 Download JSON</button>
                            <small style="display: block; margin-top: 5px;">Save to file for later use</small>
                        </div>
                    </div>
                </div>
                
                <div class="result">
                    <h4>Individual Chunks:</h4>
                    <div id="chunksList"></div>
                </div>
            </div>
            
            <div style="margin-top: 30px; padding: 15px; background-color: #fff3cd; border-radius: 4px;">
                <h4>💡 Chunking Methods:</h4>
                <ul>
                    <li><strong>Sentence:</strong> Splits text by sentences, good for natural language flow</li>
                    <li><strong>Recursive:</strong> Splits by paragraphs→sentences→words, consistent chunk sizes</li>
                </ul>
                <p><strong>Chunk Size:</strong> Target characters per chunk | <strong>Overlap:</strong> Characters shared between chunks</p>
            </div>
        </div>
        
        <!-- Preview Modal -->
        <div id="previewModal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <div class="modal-title" id="modalTitle">Chunk Preview</div>
                    <span class="close" onclick="closeModal()">&times;</span>
                </div>
                <div class="modal-stats" id="modalStats"></div>
                <div class="modal-text" id="modalText"></div>
                <div class="modal-buttons">
                    <button onclick="copyModalChunk()" class="btn-success">📋 Copy This Chunk</button>
                    <button onclick="closeModal()" class="btn-secondary">Close</button>
                </div>
            </div>
        </div>
        
        <script>
            let allChunks = [];
            let currentModalChunk = '';
            
            document.getElementById('chunkForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const inputText = document.getElementById('inputText').value;
                if (!inputText.trim()) {
                    alert('Please enter some text to chunk');
                    return;
                }
                
                const method = document.getElementById('method').value;
                const chunkSize = document.getElementById('chunkSize').value;
                const chunkOverlap = document.getElementById('chunkOverlap').value;
                
                try {
                    const formData = new FormData();
                    formData.append('text', inputText);
                    formData.append('method', method);
                    formData.append('chunk_size', chunkSize);
                    formData.append('chunk_overlap', chunkOverlap);
                    
                    const response = await fetch('/step3/chunk-text-form', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        throw new Error('Chunking failed');
                    }
                    
                    const result = await response.json();
                    allChunks = result.chunks;
                    
                    document.getElementById('chunkCount').textContent = result.chunk_count;
                    document.getElementById('usedMethod').textContent = result.method;
                    document.getElementById('usedSize').textContent = result.chunk_size;
                    document.getElementById('usedOverlap').textContent = result.chunk_overlap;
                    
                    displayChunks(result.chunks);
                    document.getElementById('result').style.display = 'block';
                    
                } catch (error) {
                    alert('Error chunking text: ' + error.message);
                }
            });
            
            function displayChunks(chunks) {
                const chunksList = document.getElementById('chunksList');
                chunksList.innerHTML = '';
                
                chunks.forEach((chunk, index) => {
                    const chunkDiv = document.createElement('div');
                    chunkDiv.className = 'chunk-item';
                    chunkDiv.innerHTML = `
                        <strong>Chunk ${index + 1}:</strong> 
                        <small style="color: #666;">(${chunk.length} characters, ${chunk.split(' ').length} words)</small>
                        <br><div style="margin: 8px 0; font-size: 14px; color: #555;">${chunk.substring(0, 150)}${chunk.length > 150 ? '...' : ''}</div>
                        <div class="chunk-buttons">
                            <button onclick="previewChunk(${index})" class="btn-warning">👁️ Preview Full Text</button>
                            <button onclick="copyChunk(${index})" class="btn-success">📋 Copy Chunk</button>
                        </div>
                    `;
                    chunksList.appendChild(chunkDiv);
                });
            }
            
            function previewChunk(index) {
                const chunk = allChunks[index];
                currentModalChunk = chunk;
                
                document.getElementById('modalTitle').textContent = `Chunk ${index + 1} Preview`;
                document.getElementById('modalStats').innerHTML = `
                    <strong>Statistics:</strong> ${chunk.length} characters | ${chunk.split(' ').length} words | ${chunk.split('\\n').length} lines
                `;
                document.getElementById('modalText').textContent = chunk;
                document.getElementById('previewModal').style.display = 'block';
            }
            
            function copyModalChunk() {
                navigator.clipboard.writeText(currentModalChunk).then(() => {
                    alert('✅ Chunk copied to clipboard!');
                    closeModal();
                });
            }
            
            function closeModal() {
                document.getElementById('previewModal').style.display = 'none';
            }
            
            // Close modal when clicking outside
            window.onclick = function(event) {
                const modal = document.getElementById('previewModal');
                if (event.target === modal) {
                    closeModal();
                }
            }
            
            function copyChunk(index) {
                navigator.clipboard.writeText(allChunks[index]).then(() => {
                    alert(`✅ Chunk ${index + 1} copied to clipboard!`);
                });
            }
            
            function copyAllChunks(format = 'simple') {
                let textToCopy = '';
                
                switch(format) {
                    case 'simple':
                        textToCopy = allChunks.join('\\n\\n');
                        break;
                    case 'separated':
                        textToCopy = allChunks.map((chunk, index) => 
                            `--- CHUNK ${index + 1} ---\\n${chunk}`
                        ).join('\\n\\n');
                        break;
                    case 'json':
                        const jsonData = {
                            chunks: allChunks.map((chunk, index) => ({
                                id: index + 1,
                                text: chunk,
                                length: chunk.length,
                                words: chunk.split(' ').length
                            })),
                            total_chunks: allChunks.length,
                            total_length: allChunks.reduce((sum, chunk) => sum + chunk.length, 0)
                        };
                        textToCopy = JSON.stringify(jsonData, null, 2);
                        break;
                }
                
                navigator.clipboard.writeText(textToCopy).then(() => {
                    alert(`✅ All chunks copied to clipboard in ${format} format! You can now paste them in Step 4.`);
                });
            }
            
            function downloadChunks() {
                const data = {
                    chunks: allChunks.map((chunk, index) => ({
                        id: index + 1,
                        text: chunk,
                        length: chunk.length,
                        words: chunk.split(' ').length
                    })),
                    total_chunks: allChunks.length,
                    total_length: allChunks.reduce((sum, chunk) => sum + chunk.length, 0),
                    created_at: new Date().toISOString()
                };
                
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'text_chunks.json';
                a.click();
                window.URL.revokeObjectURL(url);
                alert('✅ Chunks downloaded as JSON file!');
            }
            
            function clearAll() {
                document.getElementById('inputText').value = '';
                document.getElementById('result').style.display = 'none';
                allChunks = [];
            }
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)

# Keep the original endpoints for backward compatibility
@router.post("/chunk-chapters", response_model=ChapterChunkResponse)
async def chunk_chapter_texts(input_data: ChapterTextChunkInput):
    """
    Step 3B: Chunk cleaned chapters using both methods
    
    Input: Chapters with cleaned text from step 2B
    Output: Chunks for each chapter using both methods
    """
    
    try:
        if not input_data.chapters:
            raise HTTPException(status_code=400, detail="Chapters list cannot be empty")
        
        chunked_chapters = []
        total_sentence_chunks = 0
        total_recursive_chunks = 0
        
        for chapter in input_data.chapters:
            if "cleaned_text" not in chapter:
                raise HTTPException(status_code=400, detail="Each chapter must have 'cleaned_text' field")
            
            cleaned_text = chapter["cleaned_text"]
            
            # Apply both chunking methods
            sentence_chunks = chunker.split_with_sentence(
                cleaned_text,
                input_data.chunk_size,
                input_data.chunk_overlap
            )
            
            recursive_chunks = chunker.split_with_recursive(
                cleaned_text,
                input_data.chunk_size, 
                input_data.chunk_overlap
            )
            
            # Format chunks for this chapter
            sentence_formatted = [
                ChunkResult(
                    chunk_id=i + 1,
                    text=chunk_text,
                    line_from=line_from,
                    line_to=line_to,
                    character_count=len(chunk_text),
                    word_count=len(chunk_text.split())
                )
                for i, (chunk_text, line_from, line_to) in enumerate(sentence_chunks)
            ]
            
            recursive_formatted = [
                ChunkResult(
                    chunk_id=i + 1, 
                    text=chunk_text,
                    line_from=line_from,
                    line_to=line_to,
                    character_count=len(chunk_text),
                    word_count=len(chunk_text.split())
                )
                for i, (chunk_text, line_from, line_to) in enumerate(recursive_chunks)
            ]
            
            chunked_chapter = ChapterChunkResult(
                bab=chapter.get("bab", ""),
                judul=chapter.get("judul", ""),
                sentence_chunks=sentence_formatted,
                recursive_chunks=recursive_formatted,
                sentence_chunk_count=len(sentence_formatted),
                recursive_chunk_count=len(recursive_formatted),
                original_length=chapter.get("original_char_count", 0),
                cleaned_length=chapter.get("cleaned_char_count", 0)
            )
            
            chunked_chapters.append(chunked_chapter)
            total_sentence_chunks += len(sentence_formatted)
            total_recursive_chunks += len(recursive_formatted)
        
        # Calculate overall statistics
        all_sentence_chars = sum(
            sum(chunk.character_count for chunk in chapter.sentence_chunks) 
            for chapter in chunked_chapters
        )
        all_recursive_chars = sum(
            sum(chunk.character_count for chunk in chapter.recursive_chunks) 
            for chapter in chunked_chapters
        )
        
        sentence_stats = ChunkStatistics(
            total_chunks=total_sentence_chunks,
            avg_chunk_size=all_sentence_chars / total_sentence_chunks if total_sentence_chunks > 0 else 0,
            total_characters=all_sentence_chars
        )
        
        recursive_stats = ChunkStatistics(
            total_chunks=total_recursive_chunks,
            avg_chunk_size=all_recursive_chars / total_recursive_chunks if total_recursive_chunks > 0 else 0,
            total_characters=all_recursive_chars
        )
        
        logger.info(f"Chapter chunking completed. Total sentence chunks: {total_sentence_chunks}, Total recursive chunks: {total_recursive_chunks}")
        
        return ChapterChunkResponse(
            chapters=chunked_chapters,
            total_sentence_chunks=total_sentence_chunks,
            total_recursive_chunks=total_recursive_chunks,
            sentence_stats=sentence_stats,
            recursive_stats=recursive_stats,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error chunking chapters: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chapter chunking error: {str(e)}")

@router.get("/help")
async def get_step3_help():
    """
    Help guide for Step 3: Text Chunking
    """
    return {
        "step": 3,
        "title": "Text Chunking",
        "description": "Split cleaned text into smaller chunks for better embedding and retrieval",
        "input_from": "Step 2 (cleaned text)",
        "endpoints": {
            "/chunk-text": {
                "description": "Universal chunking endpoint for all use cases",
                "input": "JSON with text, method, parameters, and format preference",
                "output": "Chunks in simple or detailed format",
                "methods": ["sentence", "recursive", "both"],
                "formats": ["simple", "detailed"],
                "use_case": "Primary endpoint for all chunking needs"
            },
            "/chunk-text-form": {
                "description": "Form-based wrapper for UI compatibility",
                "input": "Form data (text, method, parameters)",
                "output": "Simple chunks format",
                "use_case": "Used by the web UI interface"
            },
            "/chunk-chapters": {
                "description": "Batch chunking for multiple chapters",
                "input": "Multiple chapters from Step 2",
                "output": "Chunks for each chapter",
                "use_case": "For processing multiple chapters at once"
            },
            "/ui": {
                "description": "Enhanced web interface with preview and copy options",
                "input": "Interactive form with real-time preview",
                "output": "Visual chunks with multiple export formats",
                "use_case": "User-friendly interface for manual workflow"
            }
        },
        "workflow": [
            "1. Copy cleaned text from Step 2",
            "2. Choose chunking method (sentence, recursive, or both for comparison)",
            "3. Set chunk size and overlap parameters",
            "4. Preview individual chunks in modal",
            "5. Copy chunks to Step 4 in preferred format"
        ],
        "chunking_methods": {
            "sentence": "Respects sentence boundaries, better for natural language",
            "recursive": "Splits by paragraphs→sentences→words, better for consistent sizes",
        },
        "copy_formats": {
            "simple": "Plain text separated by newlines",
            "separated": "With clear chunk separators",
            "json": "Structured format with metadata"
        },
        "ui_url": "/step3/ui"
    }