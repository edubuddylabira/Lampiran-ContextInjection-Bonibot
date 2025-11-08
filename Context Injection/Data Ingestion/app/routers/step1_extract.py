from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.pdf_extractor import pdf_extractor
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter()

class ChapterInfo(BaseModel):
    bab: str
    judul: str
    halaman_buku: int

class ExtractResponse(BaseModel):
    filename: str
    extracted_text: str
    text_length: int
    status: str

class ChapterExtractResponse(BaseModel):
    filename: str
    chapters: List[Dict[str, Any]]
    total_chapters: int
    total_characters: int
    status: str

@router.post("/extract-pdf", response_model=ExtractResponse)
async def extract_pdf_simple(file: UploadFile = File(...)):
    """
    Step 1A: Extract raw text from PDF (simple extraction)
    
    Input: PDF file only
    Output: Raw extracted text
    """
    
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be PDF format")
    
    try:
        logger.info(f"Processing file: {file.filename}")
        content = await file.read()
        
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="PDF file is empty")
        
        # Extract raw text
        extracted_text = await pdf_extractor.extract_text_from_bytes(content)
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters from {file.filename}")
        
        return ExtractResponse(
            filename=file.filename,
            extracted_text=extracted_text,
            text_length=len(extracted_text),
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error extracting PDF {file.filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Extraction error: {str(e)}")
    
    finally:
        await file.close()

@router.post("/extract-by-chapter", response_model=ChapterExtractResponse)
async def extract_pdf_by_chapter(
    file: UploadFile = File(...),
    bab_list: str = Form(...),
    offset: int = Form(8)
):
    """
    Step 1B: Extract text from PDF by chapters
    
    Input: 
    - PDF file
    - Chapter list (JSON): [{"bab": "1", "judul": "Title", "halaman_buku": 1}]
    - Offset: PDF page = book page + offset
    
    Output: Extracted text per chapter
    """
    
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be PDF format")
    
    try:
        # Parse chapter list
        try:
            chapter_data = json.loads(bab_list)
            chapters = [ChapterInfo(**ch) for ch in chapter_data]
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid chapter list format: {str(e)}")
        
        logger.info(f"Processing file by chapters: {file.filename}")
        content = await file.read()
        
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="PDF file is empty")

        chapter_dicts = [chapter.dict() for chapter in chapters]

        service_result = await pdf_extractor.extract_text_by_chapters(
            content,
            chapter_dicts,
            offset,
        )

        logger.info(
            "Successfully extracted %d chapters from %s",
            len(service_result["chapters"]),
            file.filename,
        )

        return ChapterExtractResponse(
            filename=file.filename,
            chapters=service_result["chapters"],
            total_chapters=len(service_result["chapters"]),
            total_characters=service_result["total_characters"],
            status="success"
        )
        
    except ValueError as e:
        logger.error(f"Invalid input while extracting chapters for {file.filename}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error extracting PDF by chapters {file.filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chapter extraction error: {str(e)}")
    
    finally:
        await file.close()

@router.get("/example-chapter-format")
async def get_example_chapter_format():
    """
    Get example format for chapter list input
    """
    return {
        "example_bab_list": [
            {"bab": "1", "judul": "Serunya Gerak di Tempat", "halaman_buku": 1},
            {"bab": "2", "judul": "Asyiknya Gerak Berpindah Tempat", "halaman_buku": 33},
            {"bab": "3", "judul": "Bergerak Menggunakan Benda", "halaman_buku": 71},
            {"bab": "4", "judul": "Bermain Bersama", "halaman_buku": 105},
            {"bab": "5", "judul": "Sehat dan Bugar", "halaman_buku": 131},
            {"bab": "6", "judul": "Sehat dan Aman", "halaman_buku": 151}
        ],
        "example_offset": 8,
        "note": "PDF page = book page + offset"
    }


@router.get("/", response_class=HTMLResponse)
@router.get("/ui", response_class=HTMLResponse)
async def get_extraction_ui():
    """
    Simple UI for PDF extraction - upload PDF and get text ready to copy to Step 2
    """
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Step 1: PDF Extraction</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            textarea { width: 100%; height: 300px; margin: 10px 0; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
            input[type="file"] { padding: 8px; margin: 5px; border: 1px solid #ddd; border-radius: 4px; }
            input[type="text"], input[type="number"] { padding: 8px; margin: 5px; border: 1px solid #ddd; border-radius: 4px; width: 200px; }
            button { background-color: #17a2b8; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; margin: 5px; }
            button:hover { background-color: #138496; }
            .container { max-width: 1000px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .result { background-color: #d1ecf1; padding: 15px; margin: 10px 0; border-left: 4px solid #17a2b8; border-radius: 4px; }
            .stats { background-color: #e7f3ff; padding: 10px; margin: 10px 0; border-radius: 4px; }
            .step-nav { background-color: #2c3e50; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0; }
            .form-group { margin: 15px 0; }
            .tabs { display: flex; margin: 20px 0; }
            .tab { padding: 10px 20px; background-color: #f8f9fa; border: 1px solid #ddd; cursor: pointer; }
            .tab.active { background-color: #17a2b8; color: white; }
            .tab-content { display: none; }
            .tab-content.active { display: block; }
        </style>
    </head>
    <body>
        <div class="container">
            <div style="background: #007bff; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h1 style="margin: 0;">📄 Step 1: PDF Text Extraction</h1>
                    <div>
                        <a href="/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">🏠 Home</a>
                        <a href="/step2/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">Step 2 →</a>
                    </div>
                </div>
                <p style="margin: 10px 0 0 0;">Upload your PDF and extract text ready for Step 2</p>
            </div>
            
            <div style="margin-bottom: 20px;">
                <h3>📄 Upload PDF → Extract Text → Copy to Step 2</h3>
                <p><strong>Choose your extraction method:</strong></p>
                <ul>
                    <li><strong>Simple:</strong> Extract all text from PDF (good for simple documents)</li>
                    <li><strong>By Chapter:</strong> Extract text organized by chapters (recommended for textbooks)</li>
                </ul>
            </div>
            
            <div class="tabs">
                <div class="tab active" onclick="switchTab('simple')">📄 Simple Extraction</div>
                <div class="tab" onclick="switchTab('chapter')">📚 Chapter Extraction</div>
            </div>
            
            <!-- Simple Extraction Tab -->
            <div id="simple-tab" class="tab-content active">
                <form id="simpleForm" enctype="multipart/form-data">
                    <div class="form-group">
                        <label for="simpleFile"><strong>Select PDF File:</strong></label>
                        <input type="file" id="simpleFile" accept=".pdf" required>
                    </div>
                    <button type="submit">📄 Extract Simple Text</button>
                </form>
            </div>
            
            <!-- Chapter Extraction Tab -->
            <div id="chapter-tab" class="tab-content">
                <form id="chapterForm" enctype="multipart/form-data">
                    <div class="form-group">
                        <label for="chapterFile"><strong>Select PDF File:</strong></label>
                        <input type="file" id="chapterFile" accept=".pdf" required>
                    </div>
                    
                    <div class="form-group">
                        <label for="chapterList"><strong>Chapter List (JSON format):</strong></label>
                        <textarea id="chapterList" placeholder='[{"bab": "1", "judul": "Chapter Title", "halaman_buku": 1}]'>[
    {"bab": "1", "judul": "Serunya Gerak di Tempat", "halaman_buku": 1},
    {"bab": "2", "judul": "Asyiknya Gerak Berpindah Tempat", "halaman_buku": 33},
    {"bab": "3", "judul": "Bergerak Menggunakan Benda", "halaman_buku": 71}
]</textarea>
                    </div>
                    
                    <div class="form-group">
                        <label for="offset"><strong>Page Offset:</strong></label>
                        <input type="number" id="offset" value="8" min="0">
                        <small>PDF page = book page + offset</small>
                    </div>
                    
                    <button type="submit">📚 Extract by Chapters</button>
                    <button type="button" onclick="loadExample()">📋 Load Example</button>
                </form>
            </div>
            
            <div id="result" style="display: none;">
                <h3>✅ Extraction Complete!</h3>
                <div class="stats">
                    <strong>File:</strong> <span id="resultFilename"></span><br>
                    <strong>Text Length:</strong> <span id="resultLength"></span> characters<br>
                    <strong>Extraction Type:</strong> <span id="resultType"></span>
                </div>
                <div class="result">
                    <label for="outputText"><strong>Extracted Text (ready for Step 2):</strong></label>
                    <textarea id="outputText" readonly></textarea>
                    <br>
                    <button onclick="copyToClipboard()">📋 Copy Text for Step 2</button>
                    <button onclick="downloadText()">💾 Download as TXT</button>
                </div>
            </div>
            
            <div style="margin-top: 30px; padding: 15px; background-color: #fff3cd; border-radius: 4px;">
                <h4>💡 Tips:</h4>
                <ul>
                    <li><strong>Simple Extraction:</strong> Best for documents without clear chapter structure</li>
                    <li><strong>Chapter Extraction:</strong> Best for textbooks with defined chapters and page numbers</li>
                    <li><strong>Page Offset:</strong> Difference between PDF page number and book page number</li>
                    <li><strong>Copy Text:</strong> Use the copy button to easily transfer text to Step 2</li>
                </ul>
            </div>
        </div>
        
        <script>
            let extractedData = null;
            
            function switchTab(tabName) {
                // Hide all tabs
                document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
                document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
                
                // Show selected tab
                document.getElementById(tabName + '-tab').classList.add('active');
                event.target.classList.add('active');
            }
            
            document.getElementById('simpleForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const fileInput = document.getElementById('simpleFile');
                if (!fileInput.files[0]) {
                    alert('Please select a PDF file');
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                
                try {
                    const response = await fetch('/step1/extract-pdf', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        throw new Error('Extraction failed');
                    }
                    
                    const result = await response.json();
                    extractedData = result;
                    
                    displayResult(result.filename, result.extracted_text, result.text_length, 'Simple');
                    
                } catch (error) {
                    alert('Error extracting PDF: ' + error.message);
                }
            });
            
            document.getElementById('chapterForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const fileInput = document.getElementById('chapterFile');
                const chapterList = document.getElementById('chapterList').value;
                const offset = document.getElementById('offset').value;
                
                if (!fileInput.files[0]) {
                    alert('Please select a PDF file');
                    return;
                }
                
                try {
                    JSON.parse(chapterList); // Validate JSON
                } catch (e) {
                    alert('Invalid JSON format in chapter list');
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                formData.append('bab_list', chapterList);
                formData.append('offset', offset);
                
                try {
                    const response = await fetch('/step1/extract-by-chapter', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        throw new Error('Chapter extraction failed');
                    }
                    
                    const result = await response.json();
                    extractedData = result;
                    
                    // Format chapter text for display
                    let combinedText = '';
                    result.chapters.forEach(chapter => {
                        combinedText += `=== BAB ${chapter.bab}: ${chapter.judul} ===\\n\\n`;
                        combinedText += chapter.raw_text + '\\n\\n';
                    });
                    
                    displayResult(result.filename, combinedText, result.total_characters, 'By Chapters');
                    
                } catch (error) {
                    alert('Error extracting PDF by chapters: ' + error.message);
                }
            });
            
            function displayResult(filename, text, length, type) {
                document.getElementById('resultFilename').textContent = filename;
                document.getElementById('resultLength').textContent = length.toLocaleString();
                document.getElementById('resultType').textContent = type;
                document.getElementById('outputText').value = text;
                document.getElementById('result').style.display = 'block';
            }
            
            function copyToClipboard() {
                const outputText = document.getElementById('outputText');
                outputText.select();
                document.execCommand('copy');
                alert('✅ Text copied to clipboard! You can now paste it in Step 2.');
            }
            
            function downloadText() {
                const text = document.getElementById('outputText').value;
                const filename = document.getElementById('resultFilename').textContent;
                const blob = new Blob([text], { type: 'text/plain' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = filename.replace('.pdf', '_extracted.txt');
                a.click();
                window.URL.revokeObjectURL(url);
            }
            
            function loadExample() {
                document.getElementById('chapterList').value = `[
    {"bab": "1", "judul": "Serunya Gerak di Tempat", "halaman_buku": 1},
    {"bab": "2", "judul": "Asyiknya Gerak Berpindah Tempat", "halaman_buku": 33},
    {"bab": "3", "judul": "Bergerak Menggunakan Benda", "halaman_buku": 71},
    {"bab": "4", "judul": "Bermain Bersama", "halaman_buku": 105},
    {"bab": "5", "judul": "Sehat dan Bugar", "halaman_buku": 131},
    {"bab": "6", "judul": "Sehat dan Aman", "halaman_buku": 151}
]`;
            }
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)

@router.get("/help")
async def get_step1_help():
    """
    Help guide for Step 1: PDF Extraction
    """
    return {
        "step": 1,
        "title": "PDF Text Extraction",
        "description": "Extract text from PDF documents in different formats",
        "endpoints": {
            "/extract-pdf": {
                "description": "Simple PDF text extraction",
                "input": "PDF file",
                "output": "Raw extracted text",
                "use_case": "For simple documents without chapter structure"
            },
            "/extract-by-chapter": {
                "description": "Extract PDF text organized by chapters",
                "input": "PDF file + chapter list + page offset",
                "output": "Text organized by chapters",
                "use_case": "For textbooks with defined chapter structure"
            },
            "/ui": {
                "description": "User-friendly web interface for PDF extraction",
                "input": "Upload PDF with optional chapter configuration",
                "output": "Extracted text ready to copy to Step 2",
                "use_case": "For easy manual workflow"
            },
            "/example-chapter-format": {
                "description": "Get example format for chapter list",
                "output": "JSON format example for chapter configuration"
            }
        },
        "workflow": [
            "1. Upload your PDF file",
            "2. Choose extraction method (simple or by chapters)",
            "3. For chapters: provide chapter list and page offset",
            "4. Copy extracted text to Step 2"
        ],
        "chapter_format": {
            "structure": [{"bab": "chapter_number", "judul": "chapter_title", "halaman_buku": "page_number"}],
            "page_offset": "PDF page = book page + offset",
            "example": "See /example-chapter-format endpoint"
        },
        "ui_url": "/step1/ui"
    }