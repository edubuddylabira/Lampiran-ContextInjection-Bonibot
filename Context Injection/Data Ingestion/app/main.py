from fastapi import FastAPI, UploadFile, Form, HTTPException, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.routers import step1_extract, step2_preprocess, step3_chunk, step4_embed_insert, manual
import datetime

app = FastAPI(
    title="Context Injection Processing Pipeline",
    description="Transform PDF documents into searchable vector embeddings",
    version="1.0.0",
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include routers for all steps
app.include_router(step1_extract.router, prefix="/step1", tags=["Step 1: Extract PDF"])
app.include_router(step2_preprocess.router, prefix="/step2", tags=["Step 2: Clean Text"])
app.include_router(step3_chunk.router, prefix="/step3", tags=["Step 3: Chunk Text"])
app.include_router(step4_embed_insert.router, prefix="/step4", tags=["Step 4: Embed & Store"])
app.include_router(manual.router)

@app.get("/")
def root():
    return {
        "message": "Context Injection Processing Pipeline 🚀",
        "description": "Transform PDF documents into searchable vector embeddings",
        "workflow": {
            "step1": {
                "title": "Extract PDF Text",
                "api": "/step1/extract-pdf or /step1/extract-by-chapter",
                "ui": "/step1/ui (upload PDF and copy text)"
            },
            "step2": {
                "title": "Clean Text",
                "api": "/step2/clean-chapters or /step2/simple-clean",
                "ui": "/step2/ui (paste text from step 1 and copy cleaned text)"
            },
            "step3": {
                "title": "Chunk Text",
                "api": "/step3/chunk-text or /step3/chunk-chapters",
                "ui": "/step3/ui (paste text from step 2 and copy chunked JSON)"
            },
            "step4": {
                "title": "Embed & Store",
                "api": "/step4/embed-simple or /step4/embed-and-insert",
                "ui": "/step4/ui (paste JSON from step 3 and submit with metadata)"
            }
        },
        "quick_access": {
            "dashboard": "/ui",
            "manual": "/manual",
            "manual_pdf": "/manual/download-pdf",
            "chatbot": "https://www.bonibot.ceee17.xyz/",
            "api_docs": "/docs"
        }
    }

@app.get("/ui", response_class=HTMLResponse)
async def get_dashboard():
    """
    Main dashboard with links to all steps and features
    """
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Context Injection Processing Pipeline - Dashboard</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                color: #333;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                text-align: center;
                background: rgba(255, 255, 255, 0.95);
                padding: 30px;
                border-radius: 15px;
                margin-bottom: 30px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
            }}
            .header h1 {{
                color: #2c3e50;
                font-size: 2.5em;
                margin-bottom: 10px;
                font-weight: 300;
            }}
            .header p {{
                color: #7f8c8d;
                font-size: 1.2em;
                margin: 10px 0;
            }}
            .steps-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                gap: 25px;
                margin: 30px 0;
            }}
            .step-card {{
                background: rgba(255, 255, 255, 0.95);
                padding: 25px 25px 35px 25px;
                border-radius: 15px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                transition: transform 0.3s ease, box-shadow 0.3s ease;
                border: 2px solid transparent;
                display: flex;
                flex-direction: column;
                height: 100%;
            }}
            .step-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
                border-color: #3498db;
            }}
            .step-number {{
                font-size: 2.5em;
                font-weight: bold;
                color: #3498db;
                margin-bottom: 10px;
            }}
            .step-title {{
                font-size: 1.4em;
                font-weight: 600;
                color: #2c3e50;
                margin-bottom: 15px;
            }}
            .step-description {{
                color: #7f8c8d;
                margin-bottom: 20px;
                line-height: 1.6;
                flex-grow: 1;
            }}
            .step-button {{
                margin-top: auto;
            }}
            .btn {{
                display: inline-block;
                padding: 12px 25px;
                background: #3498db;
                color: white;
                text-decoration: none;
                border-radius: 8px;
                font-weight: 600;
                transition: all 0.3s ease;
                border: none;
                cursor: pointer;
                margin: 5px;
            }}
            .btn:hover {{
                background: #2980b9;
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(52, 152, 219, 0.4);
            }}
            .btn-success {{
                background: #27ae60;
            }}
            .btn-success:hover {{
                background: #229954;
                box-shadow: 0 5px 15px rgba(39, 174, 96, 0.4);
            }}
            .btn-warning {{
                background: #f39c12;
            }}
            .btn-warning:hover {{
                background: #d68910;
                box-shadow: 0 5px 15px rgba(243, 156, 18, 0.4);
            }}
            .btn-info {{
                background: #17a2b8;
            }}
            .btn-info:hover {{
                background: #138496;
                box-shadow: 0 5px 15px rgba(23, 162, 184, 0.4);
            }}
            .btn-chatbot {{
                background: #28a745;
                color: white;
                text-decoration: none;
                padding: 12px 25px;
                border-radius: 8px;
                font-weight: 600;
                transition: all 0.3s ease;
                border: none;
                cursor: pointer;
                margin: 5px;
                display: inline-block;
            }}
            .btn-chatbot:hover {{
                background: #218838;
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(40, 167, 69, 0.4);
            }}
            .quick-actions {{
                background: rgba(255, 255, 255, 0.95);
                padding: 25px;
                border-radius: 15px;
                margin: 100px 0;
                text-align: center;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
            }}
            .quick-actions h3 {{
                color: #2c3e50;
                margin-bottom: 20px;
                font-size: 1.5em;
            }}
            .workflow-info {{
                background: rgba(255, 255, 255, 0.95);
                padding: 25px;
                border-radius: 15px;
                margin: 30px 0;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
            }}
            .workflow-info h3 {{
                color: #2c3e50;
                margin-bottom: 20px;
                font-size: 1.5em;
                text-align: center;
            }}
            .workflow-steps {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 10px;
                margin: 20px 0;
            }}
            .workflow-arrow {{
                font-size: 1.5em;
                color: #3498db;
                font-weight: bold;
            }}
            .workflow-step {{
                background: #ecf0f1;
                padding: 10px 15px;
                border-radius: 25px;
                color: #2c3e50;
                font-weight: 600;
                flex: 1;
                text-align: center;
                min-width: 120px;
            }}
            @media (max-width: 768px) {{
                .workflow-steps {{
                    flex-direction: column;
                }}
                .workflow-arrow {{
                    transform: rotate(90deg);
                }}
                .container {{
                    padding: 10px;
                }}
                .header h1 {{
                    font-size: 2em;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Context Injection Processing Pipeline</h1>
                <p>Ubah dokumen PDF menjadi vector database yang dapat dicari</p>
                <p style="font-size: 1em; color: #95a5a6;">Sistem lengkap untuk memproses buku pelajaran dan dokumen lainnya</p>
            </div>

            <div class="workflow-info">
                <h3>Alur Kerja</h3>
                <div class="workflow-steps">
                    <div class="workflow-step">📄 Upload PDF</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step">🧹 Bersihkan</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step">⚡ Chunk Teks</div>
                    <div class="workflow-arrow">→</div>
                    <div class="workflow-step">🎯 Simpan Database</div>
                </div>
            </div>

            <div class="steps-grid">
                <div class="step-card">
                    <div class="step-number">📄</div>
                    <div class="step-title">Langkah 1: Ekstrak PDF</div>
                    <div class="step-description">
                        Upload file PDF dan ekstrak teks. Pilih metode sederhana untuk dokumen umum atau metode per-bab untuk buku pelajaran.
                    </div>
                    <div class="step-button">
                        <a href="/step1/ui" class="btn">Mulai Ekstraksi</a>
                    </div>
                </div>

                <div class="step-card">
                    <div class="step-number">🧹</div>
                    <div class="step-title">Langkah 2: Bersihkan Teks</div>
                    <div class="step-description">
                        Bersihkan teks dari header, footer, dan elemen yang tidak diperlukan untuk mendapatkan konten yang berkualitas.
                    </div>
                    <div class="step-button">
                        <a href="/step2/ui" class="btn btn-success">Bersihkan Teks</a>
                    </div>
                </div>

                <div class="step-card">
                    <div class="step-number">⚡</div>
                    <div class="step-title">Langkah 3: Chunk Teks</div>
                    <div class="step-description">
                        Bagi teks menjadi potongan-potongan optimal untuk embedding. Pilih metode yang sesuai dengan jenis dokumen.
                    </div>
                    <div class="step-button">
                        <a href="/step3/ui" class="btn btn-warning">Chunk Teks</a>
                    </div>
                </div>

                <div class="step-card">
                    <div class="step-number">🎯</div>
                    <div class="step-title">Langkah 4: Embed & Simpan</div>
                    <div class="step-description">
                        Buat vector embedding dan simpan ke database. Isi metadata untuk memudahkan pencarian dan penggunaan.
                    </div>
                    <div class="step-button">
                        <a href="/step4/ui" class="btn btn-info">Embed & Simpan</a>
                    </div>
                </div>
            </div>

            <div class="quick-actions">
                <h3>Akses Cepat</h3>
                <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; align-items: center;">
                    <a href="/manual" class="btn">📖 Buku Manual</a>
                    <a href="/manual/download-pdf" class="btn btn-success">📥 Unduh Manual PDF</a>
                    <a href="/docs" class="btn btn-info">📋 API Documentation</a>
                    <a href="https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f" class="btn btn-chatbot" target="_blank">
                        🛠️ Buka Workflow N8n
                    </a>
                    <a href="https://www.bonibot.ceee17.xyz/" class="btn" target="_blank">
                        🤖 Buka Bonibot Chatbot
                    </a>
                </div>
            </div>

            <div style="text-align: center; margin: 30px 0; color: rgba(255,255,255,0.8);">
                <p>Context Injection Processing Pipeline v1.0 | {datetime.datetime.now().strftime('%Y')}</p>
                <p>Dikembangkan untuk memproses buku pelajaran menjadi vector database</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)