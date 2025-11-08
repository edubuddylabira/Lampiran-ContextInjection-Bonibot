from fastapi import APIRouter, HTTPException, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.text_cleaner import text_cleaner
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class ChapterTextInput(BaseModel):
    chapters: List[Dict[str, Any]]  # From step1 chapter extraction output
    for_save: bool = False  # Optional: if True, removes chapter headers for saving

class CleanedChaptersResponse(BaseModel):
    chapters: List[Dict[str, Any]]
    total_chapters: int
    total_original_chars: int
    total_cleaned_chars: int
    overall_reduction_percentage: float
    status: str

@router.post("/clean-chapters", response_model=CleanedChaptersResponse)
async def clean_chapter_texts(input_data: ChapterTextInput):
    """
    Step 2: Clean chapter-extracted text from Step 1B
    
    Input: Chapters from step1 extract-by-chapter
    Output: Cleaned chapters ready for chunking
    """
    
    try:
        if not input_data.chapters:
            raise HTTPException(status_code=400, detail="Chapters list cannot be empty")
        
        cleaned_chapters = []
        total_original_chars = 0
        total_cleaned_chars = 0
        
        for chapter in input_data.chapters:
            if "raw_text" not in chapter:
                raise HTTPException(status_code=400, detail="Chapter must contain 'raw_text' field")
            
            original_text = chapter["raw_text"]
            original_length = len(original_text)
            total_original_chars += original_length
            
            # Apply cleaning based on the for_save parameter
            if input_data.for_save:
                cleaned_text = text_cleaner.clean_text_for_save(original_text)
            else:
                cleaned_text = text_cleaner.clean_text(original_text)
            cleaned_length = len(cleaned_text)
            total_cleaned_chars += cleaned_length
            
            reduction_percentage = ((original_length - cleaned_length) / original_length * 100) if original_length > 0 else 0
            
            cleaned_chapter = {
                "bab": chapter.get("bab", ""),
                "judul": chapter.get("judul", ""),
                "cleaned_text": cleaned_text,
                "original_char_count": original_length,
                "cleaned_char_count": cleaned_length,
                "reduction_percentage": round(reduction_percentage, 2),
                "start_page": chapter.get("start_page"),
                "end_page": chapter.get("end_page")
            }
            
            cleaned_chapters.append(cleaned_chapter)
        
        overall_reduction_percentage = ((total_original_chars - total_cleaned_chars) / total_original_chars * 100) if total_original_chars > 0 else 0
        
        logger.info(f"Successfully cleaned {len(cleaned_chapters)} chapters")
        
        return CleanedChaptersResponse(
            chapters=cleaned_chapters,
            total_chapters=len(cleaned_chapters),
            total_original_chars=total_original_chars,
            total_cleaned_chars=total_cleaned_chars,
            overall_reduction_percentage=round(overall_reduction_percentage, 2),
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error cleaning chapters: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Cleaning error: {str(e)}")

@router.get("/", response_class=HTMLResponse)
@router.get("/ui", response_class=HTMLResponse)
async def get_cleaning_ui():
    """
    Simple UI for text cleaning - copy text from Step 1 and get cleaned result
    """
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Step 2: Text Cleaning</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            textarea { width: 100%; height: 200px; margin: 10px 0; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
            button { background-color: #4CAF50; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; margin: 5px; }
            button:hover { background-color: #45a049; }
            .container { max-width: 900px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .result { background-color: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #4CAF50; border-radius: 4px; }
            .stats { background-color: #e7f3ff; padding: 10px; margin: 10px 0; border-radius: 4px; }
            .step-nav { background-color: #2c3e50; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div style="background: #4CAF50; color: white; padding: 15px; margin: -30px -30px 20px -30px; border-radius: 8px 8px 0 0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h1 style="margin: 0;">🧹 Step 2: Text Cleaning</h1>
                    <div>
                        <a href="/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">🏠 Home</a>
                        <a href="/step1/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">← Step 1</a>
                        <a href="/step3/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">Step 3 →</a>
                    </div>
                </div>
                <p style="margin: 10px 0 0 0;">Clean your extracted text to remove unnecessary content</p>
            </div>
            
            <div style="margin-bottom: 20px;">
                <h3>🔄 Copy text from Step 1 → Clean it → Copy to Step 3</h3>
                <p><strong>Instructions:</strong></p>
                <ol>
                    <li>Go to Step 1 and extract your PDF text</li>
                    <li>Copy the extracted text and paste it below</li>
                    <li>Click "Clean Text" to process it</li>
                    <li>Copy the cleaned result to use in Step 3</li>
                </ol>
            </div>
            
            <form id="cleanForm">
                <label for="inputText"><strong>Input Text (from Step 1):</strong></label>
                <textarea id="inputText" placeholder="Paste your raw text here..."></textarea>
                <br>
                <button type="submit">🧹 Clean Text</button>
                <button type="button" onclick="clearAll()">🗑️ Clear All</button>
            </form>
            
            <div id="result" style="display: none;">
                <h3>✅ Cleaned Text:</h3>
                <div class="stats">
                    <strong>Statistics:</strong> 
                    Original: <span id="originalCount"></span> characters | 
                    Cleaned: <span id="cleanedCount"></span> characters | 
                    Reduction: <span id="reduction"></span>%
                </div>
                <div class="result">
                    <textarea id="outputText" readonly></textarea>
                    <br>
                    <button onclick="copyToClipboard()">📋 Copy Cleaned Text</button>
                    <button onclick="downloadText()">💾 Download as TXT</button>
                </div>
            </div>
            
            <div style="margin-top: 30px; padding: 15px; background-color: #fff3cd; border-radius: 4px;">
                <h4>💡 What does text cleaning do?</h4>
                <ul>
                    <li>Removes extra whitespace and line breaks</li>
                    <li>Fixes encoding issues (like weird characters)</li>
                    <li>Removes unwanted symbols and formatting</li>
                    <li>Normalizes text for better processing</li>
                </ul>
            </div>
        </div>
        
        <script>
            document.getElementById('cleanForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const inputText = document.getElementById('inputText').value;
                if (!inputText.trim()) {
                    alert('Please enter some text to clean');
                    return;
                }
                
                const originalLength = inputText.length;
                document.getElementById('originalCount').textContent = originalLength.toLocaleString();
                
                try {
                    // Convert plain text input to chapter format for clean-chapters endpoint
                    const chapterData = {
                        chapters: [{
                            bab: "1",
                            judul: "Imported Text",
                            raw_text: inputText,
                            start_page: 1,
                            end_page: 1
                        }],
                        for_save: false
                    };
                    
                    const response = await fetch('/step2/clean-chapters', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(chapterData)
                    });
                    
                    if (!response.ok) {
                        throw new Error('Cleaning failed');
                    }
                    
                    const result = await response.json();
                    const cleanedText = result.chapters[0].cleaned_text;
                    
                    document.getElementById('outputText').value = cleanedText;
                    document.getElementById('cleanedCount').textContent = result.total_cleaned_chars.toLocaleString();
                    
                    const reduction = result.overall_reduction_percentage;
                    document.getElementById('reduction').textContent = reduction.toFixed(1);
                    
                    document.getElementById('result').style.display = 'block';
                    
                } catch (error) {
                    alert('Error cleaning text: ' + error.message);
                }
            });
            
            function copyToClipboard() {
                const outputText = document.getElementById('outputText');
                outputText.select();
                document.execCommand('copy');
                alert('✅ Cleaned text copied to clipboard! You can now paste it in Step 3.');
            }
            
            function downloadText() {
                // Get the original input text for clean-for-save processing
                const inputText = document.getElementById('inputText').value;
                
                if (!inputText.trim()) {
                    alert('Please enter some text first');
                    return;
                }
                
                // Use clean-chapters endpoint with for_save=true to get text without chapter headers
                const chapterData = {
                    chapters: [{
                        bab: "1",
                        judul: "Imported Text",
                        raw_text: inputText,
                        start_page: 1,
                        end_page: 1
                    }],
                    for_save: true
                };
                
                fetch('/step2/clean-chapters', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(chapterData)
                })
                .then(response => response.json())
                .then(result => {
                    const cleanedText = result.chapters[0].cleaned_text;
                    const blob = new Blob([cleanedText], { type: 'text/plain' });
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'cleaned_text_for_save.txt';
                    a.click();
                    window.URL.revokeObjectURL(url);
                })
                .catch(error => {
                    // Fallback to current displayed text if cleaning fails
                    console.warn('Clean-for-save failed, using current text:', error);
                    const text = document.getElementById('outputText').value;
                    const blob = new Blob([text], { type: 'text/plain' });
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'cleaned_text.txt';
                    a.click();
                    window.URL.revokeObjectURL(url);
                });
            }
            
            function clearAll() {
                document.getElementById('inputText').value = '';
                document.getElementById('result').style.display = 'none';
            }
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)

@router.get("/help")
async def get_step2_help():
    """
    Help guide for Step 2: Text Cleaning
    """
    return {
        "step": 2,
        "title": "Text Cleaning",
        "description": "Clean chapter-extracted text to remove unnecessary content",
        "input_from": "Step 1B (extract-by-chapter)",
        "endpoints": {
            "/clean-chapters": {
                "description": "Clean chapters from Step 1B output or plain text",
                "input": "JSON with chapters array and optional for_save boolean",
                "output": "Cleaned chapters ready for Step 3 or saving",
                "use_case": "For both programmatic processing and manual text cleaning",
                "parameters": {
                    "chapters": "Array of chapter objects with raw_text field",
                    "for_save": "Optional boolean - if true, removes chapter headers for file saving"
                }
            },
            "/ui": {
                "description": "User-friendly web interface for text cleaning",
                "input": "Copy-paste text",
                "output": "Cleaned text with copy button",
                "use_case": "For easy manual workflow"
            }
        },
        "workflow": [
            "1. Use output from Step 1B or copy raw text",
            "2. Use /clean-chapters endpoint with for_save parameter or /ui for cleaning",
            "3. Get cleaned result ready for Step 3 or file saving"
        ],
        "cleaning_functions": [
            "Remove document headers (Bab, Kelas, etc.)",
            "Remove duplicate headings (A. A.)",
            "Remove repeated lines",
            "Normalize symbols and encoding",
            "Remove figure/table captions",
            "Remove lines with excessive symbols (forms, templates)",
            "Remove index sections",
            "Remove answer key sections",
            "Remove chapter headers (for file saving)"
        ],
        "ui_url": "/step2/ui"
    }