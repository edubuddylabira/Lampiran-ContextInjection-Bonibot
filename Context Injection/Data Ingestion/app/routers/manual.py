from fastapi import APIRouter, Response
from fastapi.responses import HTMLResponse
import datetime
import io
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.units import inch

router = APIRouter(prefix="/manual", tags=["Manual"])

def add_image_to_story(story, image_path, caption, normal_style):
    """
    Add an image to the PDF story if it exists
    """
    if os.path.exists(image_path):
        try:
            # Add the image with proper sizing
            img = Image(image_path)
            
            # Get original dimensions
            original_width = img.drawWidth
            original_height = img.drawHeight
            
            # Set maximum width to 4.5 inches (smaller for better fit)
            max_width = 4.5 * inch
            max_height = 3 * inch
            
            # Calculate scaling factor to maintain aspect ratio
            width_ratio = max_width / original_width
            height_ratio = max_height / original_height
            scale_factor = min(width_ratio, height_ratio)
            
            # Apply scaling
            img.drawWidth = original_width * scale_factor
            img.drawHeight = original_height * scale_factor
            
            story.append(Spacer(1, 6))
            story.append(img)
            story.append(Spacer(1, 6))
            story.append(Paragraph(f"<i>{caption}</i>", normal_style))
            story.append(Spacer(1, 12))
            
        except Exception as e:
            # If image can't be loaded, add a note
            print(f"Error loading image {image_path}: {e}")
            story.append(Paragraph(f"<i>[Gambar: {caption}]</i>", normal_style))
            story.append(Spacer(1, 6))
    else:
        # If image doesn't exist, add a placeholder
        print(f"Image not found: {image_path}")
        story.append(Paragraph(f"<i>[Gambar: {caption}]</i>", normal_style))
        story.append(Spacer(1, 6))

@router.get("/", response_class=HTMLResponse)
async def get_manual():
    """
    Tampilkan buku manual dalam format HTML
    """
    html_content = """
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Buku Manual - Context Injection Processing Pipeline</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                margin: 0;
                padding: 0;
                background-color: #f8f9fa;
                color: #333;
            }
            .container {
                max-width: 1000px;
                margin: 0 auto;
                padding: 20px;
                background-color: white;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }
            .header {
                text-align: center;
                border-bottom: 3px solid #007bff;
                padding-bottom: 20px;
                margin-bottom: 30px;
            }
            h1 {
                color: #007bff;
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            h2 {
                color: #0056b3;
                border-left: 4px solid #007bff;
                padding-left: 15px;
                margin-top: 30px;
            }
            h3 {
                color: #495057;
                margin-top: 25px;
            }
            .toc {
                background-color: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }
            .toc h2 {
                border-left: none;
                margin-top: 0;
            }
            .toc ul {
                list-style-type: none;
                padding-left: 0;
            }
            .toc li {
                padding: 5px 0;
                border-bottom: 1px dotted #dee2e6;
            }
            .toc a {
                text-decoration: none;
                color: #007bff;
                font-weight: 500;
            }
            .toc a:hover {
                text-decoration: underline;
            }
            .section {
                margin: 30px 0;
                padding: 20px;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                background-color: #ffffff;
            }
            .screenshot-placeholder {
                background-color: #e9ecef;
                border: 2px dashed #6c757d;
                padding: 20px;
                text-align: center;
                margin: 20px 0;
                border-radius: 8px;
                color: #6c757d;
                font-style: italic;
            }
            .screenshot-placeholder img {
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                margin-top: 10px;
            }
            .screenshot-placeholder .placeholder-text {
                display: block;
                margin-bottom: 10px;
            }
            .screenshot-placeholder.has-image {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                padding: 15px;
            }
            .screenshot-placeholder.has-image .placeholder-text {
                font-size: 0.9em;
                color: #6c757d;
                margin-bottom: 15px;
            }
            .workflow {
                background-color: #e7f3ff;
                padding: 15px;
                border-radius: 8px;
                margin: 15px 0;
                border-left: 4px solid #007bff;
            }
            .tip {
                background-color: #d4edda;
                border: 1px solid #c3e6cb;
                padding: 15px;
                border-radius: 8px;
                margin: 15px 0;
            }
            .warning {
                background-color: #fff3cd;
                border: 1px solid #ffeaa7;
                padding: 15px;
                border-radius: 8px;
                margin: 15px 0;
            }
            ul {
                padding-left: 25px;
            }
            li {
                margin: 8px 0;
            }
            .download-section {
                text-align: center;
                background-color: #f8f9fa;
                padding: 30px;
                border-radius: 8px;
                margin: 30px 0;
            }
            .download-btn {
                display: inline-block;
                background-color: #007bff;
                color: white;
                padding: 12px 25px;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
                margin: 10px;
                transition: background-color 0.3s;
            }
            .download-btn:hover {
                background-color: #0056b3;
            }
            .chatbot-btn {
                display: inline-block;
                background-color: #28a745;
                color: white;
                padding: 12px 25px;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
                margin: 10px;
                transition: background-color 0.3s;
            }
            .chatbot-btn:hover {
                background-color: #1e7e34;
            }
            .nav-links {
                text-align: center;
                margin: 20px 0;
            }
            .nav-btn {
                display: inline-block;
                background-color: #6c757d;
                color: white;
                padding: 10px 20px;
                text-decoration: none;
                border-radius: 5px;
                margin: 5px;
                transition: background-color 0.3s;
            }
            .nav-btn:hover {
                background-color: #545b62;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Buku Manual Penggunaan</h1>
                <p><strong>Context Injection Processing Pipeline</strong></p>
                <p>Panduan Lengkap Mengubah PDF menjadi Vector Database</p>
            </div>

            <div class="nav-links">
                <a href="/ui" class="nav-btn">🏠 Kembali ke Dashboard</a>
                <a href="/manual/download-pdf" class="download-btn">📥 Unduh PDF</a>
                <a href="https://www.bonibot.ceee17.xyz/" class="chatbot-btn" target="_blank">🤖 Buka Bonibot</a>
            </div>

            <div class="toc">
                <h2>Daftar Isi</h2>
                <ul>
                    <li><a href="#pengenalan">1. Pengenalan Sistem</a></li>
                    <li><a href="#memulai">2. Memulai Penggunaan</a></li>
                    <li><a href="#langkah1">3. Langkah 1: Ekstraksi Teks dari PDF</a></li>
                    <li><a href="#langkah2">4. Langkah 2: Pembersihan Teks</a></li>
                    <li><a href="#langkah3">5. Langkah 3: Pembagian Teks</a></li>
                    <li><a href="#langkah4">6. Langkah 4: Embedding dan Penyimpanan</a></li>
                    <li><a href="#langkah5">7. Langkah 5: Jalankan Workflow N8n</a></li>
                    <li><a href="#alur">8. Alur Kerja Lengkap</a></li>
                    <li><a href="#troubleshoot">9. Mengatasi Masalah</a></li>
                    <li><a href="#tips">10. Tips dan Trik</a></li>
                </ul>
            </div>

            <div class="section" id="pengenalan">
                <h2>1. Pengenalan Sistem</h2>
                
                <h3>Apa itu Context Injection Processing Pipeline?</h3>
                <p>Context Injection Processing Pipeline adalah sistem yang digunakan untuk mengubah dokumen PDF (terutama buku pelajaran) menjadi database vector yang dapat dicari dan digunakan untuk aplikasi AI seperti chatbot pendidikan.</p>

            
                <h3>Cara Kerja Sistem</h3>
                <div class="workflow">
                    <strong>Alur Pemrosesan:</strong><br>
                    PDF → Ekstrak Teks → Bersihkan Teks → Bagi Menjadi Potongan → Buat Embedding → Simpan ke Database → Jalankan Workflow N8n (Context Injection)
                </div>

                <h3>Fitur Utama</h3>
                <ul>
                    <li>Interface web yang mudah digunakan</li>
                    <li>Proses copy-paste yang sederhana antar langkah</li>
                    <li>Khusus untuk memproses buku pelajaran per bab</li>
                    <li>Berbagai pilihan metode pemrosesan</li>
                    <li>Penyimpanan otomatis ke database</li>
                </ul>
            </div>

            <div class="section" id="memulai">
                <h2>2. Memulai Penggunaan</h2>
                
                <h3>Cara Mengakses Aplikasi</h3>
                <ol>
                    <li>Buka browser web Anda</li>
                    <li>Ketik alamat aplikasi di address bar</li>
                    <li>Anda akan melihat halaman utama dengan 4 langkah</li>
                </ol>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Tampilan halaman utama dengan 4 langkah pemrosesan]</span>
                    <img src="/static/screenshots/Tampilan Beranda.png" alt="Screenshot Step 1">
                </div>

                <h3>Tampilan Halaman Utama</h3>
                <p>Di halaman utama, Anda akan melihat 4 langkah pemrosesan:</p>
                <ul>
                    <li><strong>Langkah 1:</strong> 📄 Ekstrak Teks PDF</li>
                    <li><strong>Langkah 2:</strong> 🧹 Bersihkan Teks</li>
                    <li><strong>Langkah 3:</strong> ⚡ Chunk Teks</li>
                    <li><strong>Langkah 4:</strong> 🎯 Embedding dan Simpan</li>
                </ul>
            </div>

            <div class="section" id="langkah1">
                <h2>3. Langkah 1: Ekstraksi Teks dari PDF</h2>
                
                <h3>Tujuan</h3>
                <p>Mengambil teks dari file PDF untuk diproses di langkah selanjutnya.</p>

                <h3>Ekstraks Teks Sederhana</h3>
                <p><>Extract semua teks dari PDF</p>
                
                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Form upload PDF di Simple Extraction]</span>
                    <img src="/static/screenshots/step1.png" alt="Simple Extraction Form">
                </div>

                <ol>
                    <li>Klik tab 'Simple Extraction'</li>
                    <li>Klik 'Choose File' dan pilih file PDF</li>
                    <li>Klik tombol 'Extract Simple Text'</li>
                    <li>Tunggu proses selesai</li>
                    <li>Klik 'Copy Text for Step 2' untuk menyalin hasil</li>
                </ol>

                <h3>Metode Chapter (Per Bab)</h3>
                <p><strong>Cocok untuk:</strong> Buku pelajaran dengan struktur bab yang jelas</p>
                
                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Form Chapter Extraction dengan contoh JSON]</span>
                    <img src="/static/screenshots/step1(2).png" alt="Chapter Extraction Form">
                </div>

                <ol>
                    <li>Klik tab 'Chapter Extraction'</li>
                    <li>Upload file PDF</li>
                    <li>Isi daftar bab dalam format JSON</li>
                    <li>Atur Page Offset (biasanya 8)</li>
                    <li>Klik 'Extract by Chapters'</li>
                    <li>Copy hasil untuk Step 2</li>
                </ol>

                <div class="tip">
                    <strong>Tips:</strong> Page Offset adalah selisih antara nomor halaman di PDF dengan nomor halaman di buku. Misalnya jika Bab 1 ada di halaman 10 di PDF tapi di buku tertulis halaman 2, maka offset = 8.
                </div>
   
                <h3>Hasil dari Step 1</h3>
                
                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Step 1 Result]</span>
                    <img src="/static/screenshots/step1-result.png" alt="step 1 result">
                </div>
   
            </div>

            <div class="section" id="langkah2">
                <h2>4. Langkah 2: Pembersihan Teks</h2>
                
                <h3>Tujuan</h3>
                <p>Membersihkan teks hasil ekstraksi dari elemen yang tidak diperlukan seperti header, footer, dan format yang mengganggu.</p>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Area input teks di Langkah 2 dengan tombol Clean Text]</span>
                    <img src="/static/screenshots/step2.png" alt="Step 2 Text Cleaning">
                </div>

                <h3>Cara Menggunakan</h3>
                <ol>
                    <li>Dari Langkah 1, copy teks yang sudah diekstrak</li>
                    <li>Buka Langkah 2</li>
                    <li>Paste teks di area 'Input Text'</li>
                    <li>Pilih jenis pembersihan (Standard atau For Save)</li>
                    <li>Klik 'Clean Text'</li>
                    <li>Copy hasil dengan 'Copy Cleaned Text'</li>
                </ol>

                <h3>Apa yang Dibersihkan</h3>
                <ul>
                    <li>Header dokumen (Bab, Kelas, dll)</li>
                    <li>Heading duplikat (A. A.)</li>
                    <li>Baris yang berulang</li>
                    <li>Caption gambar dan tabel</li>
                    <li>Template form dengan simbol berlebihan</li>
                    <li>Bagian indeks</li>
                    <li>Kunci jawaban</li>
                </ul>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Hasil sebelum dan sesudah pembersihan teks]</span>
                    <img src="/static/screenshots/Hasil sebelum dan sesudah pembersihan teks.png" alt="Before and After Text Cleaning">
                </div>
            </div>

            <div class="section" id="langkah3">
                <h2>5. Langkah 3: Pembagian Teks</h2>
                
                <h3>Tujuan</h3>
                <p>Membagi teks yang sudah dibersihkan menjadi potongan-potongan kecil yang optimal untuk membuat embedding.</p>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Interface Langkah 3 dengan pilihan metode chunking]</span>
                    <img src="/static/screenshots/step3.png" alt="Step 3 Chunking Interface">
                </div>

                <h3>Metode Pembagian</h3>
                <div class="workflow">
                    <p><strong>Sentence:</strong> Berdasarkan kalimat, cocok untuk teks umum</p>
                    <p><strong>Recursive:</strong> Berdasarkan paragraf lalu kalimat, lebih konsisten</p>
                    <p><strong>Both:</strong> Bandingkan kedua metode untuk memilih yang terbaik</p>
                </div>

                <h3>Parameter Penting</h3>
                <p><strong>Chunk Size:</strong> Ukuran potongan (350-500 karakter)</p>
                <ul>
                    <li>Potongan besar = lebih banyak konteks tapi kurang presisi</li>
                    <li>Potongan kecil = lebih presisi tapi kurang konteks</li>
                </ul>

                <p><strong>Overlap:</strong> Tumpang tindih antar potongan (50-100 karakter)</p>
                <ul>
                    <li>Memastikan kontinuitas antar potongan</li>
                    <li>Mencegah hilangnya informasi di batas potongan</li>
                </ul>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Hasil chunking dengan statistik jumlah chunks]</span>
                    <img src="/static/screenshots/preview-chunking.png" alt="Chunking Results with Statistics">
                </div>
            </div>

            <div class="section" id="langkah4">
                <h2>6. Langkah 4: Embedding dan Penyimpanan</h2>
                
                <h3>Tujuan</h3>
                <p>Membuat vector embedding dari potongan teks dan menyimpannya ke database untuk pencarian semantik.</p>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Form metadata di Langkah 4]</span>
                    <img src="/static/screenshots/step4.png" alt="Step 4 Metadata Form">
                </div>

                <h3>Informasi yang Diperlukan</h3>
                <ul>
                    <li><strong>Table Name:</strong> Nama tabel database (contoh: 'buku_matematika')</li>
                    <li><strong>Chunking Method:</strong> Pilih metode yang digunakan di Langkah 3</li>
                    <li><strong>Subject Name:</strong> Mata pelajaran (contoh: 'Matematika')</li>
                    <li><strong>Grade Level:</strong> Tingkat kelas (contoh: 'Kelas 10')</li>
                    <li><strong>File Name:</strong> Nama file asli</li>
                </ul>

                <h3>Proses yang Terjadi</h3>
                <ol>
                    <li>Potongan teks dikirim ke layanan AI untuk membuat embedding</li>
                    <li>Vector embedding dibuat untuk setiap potongan</li>
                    <li>Data disimpan ke database dengan metadata</li>
                    <li>Anda mendapat konfirmasi dan statistik</li>
                </ol>

                <h3>Data Berhasil Disimpan pada Supabase</h3>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Pesan Step 4 Berhasil]</span>
                    <img src="/static/screenshots/step4-result.png" alt="Step 4 Result">
                </div>

                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: Hasil di Supabase]</span>
                    <img src="/static/screenshots/supabase.png" alt="Supabase Database Result">
                </div>
                
            </div>

            <div class="section" id="alur">
                <h2>7.  Langkah 5: Context Injection (Dilanjutkan pada N8n)</h2>

                <h3>Jalankan Workflow pada N8n(https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f)</h3>
                <div class="screenshot-placeholder">
                    <span class="placeholder-text">[Screenshot: n8n Workflow]</span>
                    <img src="/static/screenshots/n8n.png" alt="n8n Workflow">
                </div>
            </div>

            <div class="section" id="alur">
                <h2>8. Alur Kerja Lengkap</h2>
                
                <h3>Untuk Dokumen Sederhana</h3>
                <div class="workflow">
                    <p><strong>Langkah 1:</strong> Simple Extraction → Upload PDF → Copy teks</p>
                    <p><strong>Langkah 2:</strong> Standard cleaning → Copy teks bersih</p>
                    <p><strong>Langkah 3:</strong> Sentence chunking → Copy untuk Langkah 4</p>
                    <p><strong>Langkah 4:</strong> Isi metadata → Generate embedding</p>
                    <p><strong>Langkah 5:</strong> Jalankan Workflow N8n (https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f) </p>
                </div>

                <h3>Untuk Buku Pelajaran</h3>
                <div class="workflow">
                    <p><strong>Langkah 1:</strong> Chapter Extraction → Definisikan bab → Copy teks terstruktur</p>
                    <p><strong>Langkah 2:</strong> Standard cleaning → Copy teks bersih</p>
                    <p><strong>Langkah 3:</strong> Coba kedua metode → Pilih yang terbaik → Copy untuk Langkah 4</p>
                    <p><strong>Langkah 4:</strong> Isi metadata lengkap → Generate embedding</p>
                    <p><strong>Langkah 5:</strong> Jalankan Workflow N8n (https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f) </p>
                </div>

                <h3>Perkiraan Waktu</h3>
                <ul>
                    <li><strong>Langkah 1:</strong> 1-3 menit</li>
                    <li><strong>Langkah 2:</strong> 30 detik - 1 menit</li>
                    <li><strong>Langkah 3:</strong> 1-2 menit</li>
                    <li><strong>Langkah 4:</strong> 2-10 menit</li>
                    <li><strong>Langkah 5:</strong> +- 1 Jam (978 Data)</li>
                </ul>
            </div>

            <div class="section" id="troubleshoot">
                <h2>9. Mengatasi Masalah</h2>
                
                <h3>Masalah Umum dan Solusi</h3>

                <h4>Upload PDF Gagal</h4>
                <div class="warning">
                    <ul>
                        <li>Periksa ukuran file (harus di bawah 50MB)</li>
                        <li>Pastikan file adalah PDF yang valid</li>
                        <li>Coba refresh halaman</li>
                    </ul>
                </div>

                <h4>Tidak Ada Teks yang Diekstrak</h4>
                <div class="warning">
                    <ul>
                        <li>PDF mungkin berbasis gambar (hasil scan) - perlu OCR</li>
                        <li>PDF mungkin dilindungi password</li>
                        <li>Coba metode ekstraksi yang berbeda</li>
                    </ul>
                </div>

                <h4>Hasil Chunking Tidak Sesuai</h4>
                <div class="warning">
                    <ul>
                        <li>Coba ubah ukuran chunk size</li>
                        <li>Ganti metode chunking</li>
                        <li>Periksa apakah teks sudah dibersihkan dengan baik</li>
                    </ul>
                </div>
            </div>

            <div class="section" id="tips">
                <h2>10. Tips dan Trik</h2>
                
                <h3>Tips Terbaik</h3>
                <div class="tip">
                    <ul>
                        <li><strong>Mulai dengan dokumen kecil</strong> untuk test</li>
                        <li><strong>Simpan progress:</strong> Copy hasil dari setiap langkah</li>
                        <li><strong>Gunakan nama yang jelas</strong> untuk tabel dan metadata</li>
                        <li><strong>Test berbagai parameter</strong> untuk hasil optimal</li>
                        <li><strong>Dokumentasikan setting</strong> yang berhasil untuk dokumen serupa</li>
                    </ul>
                </div>

                <h3>Rekomendasi Parameter</h3>
                <ul>
                    <li><strong>Untuk buku pelajaran:</strong> Chunk size 400-500, Overlap 75-100</li>
                    <li><strong>Untuk artikel ilmiah:</strong> Chunk size 300-400, Overlap 50-75</li>
                </ul>

                <h3>Penggunaan Chatbot Bonibot</h3>
                <div class="tip">
                    <p>Setelah data berhasil disimpan ke database, Anda dapat menggunakan chatbot Bonibot untuk mencari informasi dari dokumen yang sudah diproses. Klik tombol "Buka Bonibot" untuk mengakses chatbot.</p>
                </div>
            </div>

            <div class="download-section">
                <h2>Siap Memulai?</h2>
                <p>Anda sekarang sudah memiliki semua informasi yang diperlukan untuk menggunakan Context Injection Processing Pipeline dengan efektif.</p>
                
                <a href="/ui" class="nav-btn">🏠 Kembali ke Dashboard</a>
                <a href="/manual/download-pdf" class="download-btn">📥 Unduh Manual PDF</a>
                <a href="https://www.bonibot.ceee17.xyz/" class="chatbot-btn" target="_blank">🤖 Buka Bonibot</a>
                
                <p style="margin-top: 20px; font-size: 0.9em; color: #6c757d;">
                    Manual Versi 1.0 | Dibuat pada """ + datetime.datetime.now().strftime('%d %B %Y') + """
                </p>
            </div>
        </div>
        
        <script>
        // Handle image loading for screenshot placeholders
        document.addEventListener('DOMContentLoaded', function() {
            const placeholders = document.querySelectorAll('.screenshot-placeholder');
            
            placeholders.forEach(function(placeholder) {
                const img = placeholder.querySelector('img');
                const placeholderText = placeholder.querySelector('.placeholder-text');
                
                if (img) {
                    // Show image by default
                    img.style.display = 'block';
                    
                    // Test if image exists
                    img.onload = function() {
                        // Image loaded successfully
                        console.log('Image loaded successfully:', img.src);
                        placeholder.classList.add('has-image');
                        if (placeholderText) {
                            placeholderText.style.display = 'none';
                        }
                    };
                    
                    img.onerror = function() {
                        // Image failed to load, show placeholder text
                        console.log('Image failed to load:', img.src);
                        img.style.display = 'none';
                        placeholder.classList.remove('has-image');
                        if (placeholderText) {
                            placeholderText.style.display = 'block';
                        }
                    };
                    
                    // Force reload to trigger load/error events
                    const originalSrc = img.src;
                    img.src = '';
                    img.src = originalSrc;
                }
            });
        });
        </script>
    </body>
    </html>
    """
    return html_content

@router.get("/download-pdf")
async def download_manual_pdf():
    """
    Unduh buku manual dalam format PDF
    """
    # Create a BytesIO buffer to hold the PDF
    buffer = io.BytesIO()
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=22,
        spaceAfter=25,
        alignment=TA_CENTER,
        textColor='#2c3e50'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceBefore=18,
        spaceAfter=10,
        textColor='#34495e'
    )
    
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=13,
        spaceBefore=12,
        spaceAfter=6,
        textColor='#34495e'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        alignment=TA_JUSTIFY
    )
    
    # Story list to hold the content
    story = []
    
    # Title page
    story.append(Paragraph("Buku Manual Penggunaan", title_style))
    story.append(Paragraph("Context Injection Processing Pipeline", heading_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Panduan Lengkap Mengubah PDF menjadi Vector Database", normal_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Jessen Chayadi - 535220023", normal_style))
    story.append(PageBreak())
    
    # Daftar Isi
    story.append(Paragraph("Daftar Isi", heading_style))
    story.append(Spacer(1, 12))
    
    toc_items = [
        "1. Pengenalan Sistem",
        "2. Memulai Penggunaan", 
        "3. Langkah 1: Ekstraksi Teks dari PDF",
        "4. Langkah 2: Pembersihan Teks",
        "5. Langkah 3: Pembagian Teks",
        "6. Langkah 4: Embedding dan Penyimpanan",
        "7. Langkah 5: Jalankan Workflow N8n",
        "8. Alur Kerja Lengkap",
        "9. Mengatasi Masalah",
        "10. Tips dan Trik"
    ]
    
    for item in toc_items:
        story.append(Paragraph(item, normal_style))
    
    story.append(PageBreak())
    
    # Bagian 1: Pengenalan Sistem
    story.append(Paragraph("1. Pengenalan Sistem", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Apa itu Context Injection Processing Pipeline?", subheading_style))
    story.append(Paragraph(
        "Context Injection Processing Pipeline adalah sistem yang digunakan untuk mengubah dokumen PDF "
        "(terutama buku pelajaran) menjadi database vector yang dapat dicari dan digunakan untuk aplikasi AI "
        "seperti chatbot pendidikan.",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Cara Kerja Sistem", subheading_style))
    story.append(Paragraph(
        "PDF → Ekstrak Teks → Bersihkan Teks → Bagi Menjadi Potongan → Buat Embedding → Simpan ke Database → Jalankan Workflow N8n (Context Injection)",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Fitur Utama", subheading_style))
    features = [
        "Interface web yang mudah digunakan",
        "Proses copy-paste yang sederhana antar langkah",
        "Khusus untuk memproses buku pelajaran per bab",
        "Berbagai pilihan metode pemrosesan",
        "Penyimpanan otomatis ke database"
    ]
    
    for feature in features:
        story.append(Paragraph(f"• {feature}", normal_style))
    
    story.append(PageBreak())
    
    # Bagian 2: Memulai Penggunaan
    story.append(Paragraph("2. Memulai Penggunaan", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Cara Mengakses Aplikasi", subheading_style))
    story.append(Paragraph(
        "1. Buka browser web Anda<br/>"
        "2. Ketik alamat aplikasi di address bar<br/>"
        "3. Anda akan melihat halaman utama dengan 4 langkah",
        normal_style
    ))
    
    # Add main dashboard screenshot
    add_image_to_story(story, "app/static/screenshots/Tampilan Beranda.png", 
                      "Tampilan halaman utama dengan 4 langkah pemrosesan", normal_style)
    
    story.append(Paragraph("Tampilan Halaman Utama", subheading_style))
    story.append(Paragraph("Di halaman utama, Anda akan melihat 4 langkah pemrosesan:", normal_style))
    story.append(Paragraph("• Langkah 1: Ekstrak Teks PDF", normal_style))
    story.append(Paragraph("• Langkah 2: Bersihkan Teks", normal_style))
    story.append(Paragraph("• Langkah 3: Chunk Teks", normal_style))
    story.append(Paragraph("• Langkah 4: Embedding dan Simpan", normal_style))
    
    story.append(PageBreak())
    
    # Bagian 3: Langkah 1
    story.append(Paragraph("3. Langkah 1: Ekstraksi Teks dari PDF", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Tujuan", subheading_style))
    story.append(Paragraph(
        "Mengambil teks dari file PDF untuk diproses di langkah selanjutnya.",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Ekstraksi Teks Sederhana", subheading_style))
    story.append(Paragraph("Extract semua teks dari PDF", normal_style))
    
    # Add simple extraction screenshot
    add_image_to_story(story, "app/static/screenshots/step1.png", 
                      "Form upload PDF di Simple Extraction", normal_style)
    
    story.append(Paragraph(
        "1. Klik tab 'Simple Extraction'<br/>"
        "2. Klik 'Choose File' dan pilih file PDF<br/>"
        "3. Klik tombol 'Extract Simple Text'<br/>"
        "4. Tunggu proses selesai<br/>"
        "5. Klik 'Copy Text for Step 2' untuk menyalin hasil",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Metode Chapter (Per Bab)", subheading_style))
    story.append(Paragraph("Cocok untuk: Buku pelajaran dengan struktur bab yang jelas", normal_style))
    
    # Add chapter extraction screenshot
    add_image_to_story(story, "app/static/screenshots/step1(2).png", 
                      "Form Chapter Extraction dengan contoh JSON", normal_style)
    story.append(Paragraph(
        "1. Klik tab 'Chapter Extraction'<br/>"
        "2. Upload file PDF<br/>"
        "3. Isi daftar bab dalam format JSON<br/>"
        "4. Atur Page Offset (biasanya 8)<br/>"
        "5. Klik 'Extract by Chapters'<br/>"
        "6. Copy hasil untuk Step 2",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph(
        "Tips: Page Offset adalah selisih antara nomor halaman di PDF dengan nomor halaman di buku. "
        "Misalnya jika Bab 1 ada di halaman 10 di PDF tapi di buku tertulis halaman 2, maka offset = 8.",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Hasil dari Step 1", subheading_style))
    
    # Add step 1 result screenshot
    add_image_to_story(story, "app/static/screenshots/step1-result.png", 
                      "Step 1 Result", normal_style)
    
    story.append(PageBreak())
    
    # Bagian 4: Langkah 2
    story.append(Paragraph("4. Langkah 2: Pembersihan Teks", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Tujuan", subheading_style))
    story.append(Paragraph(
        "Membersihkan teks hasil ekstraksi dari elemen yang tidak diperlukan seperti header, footer, "
        "dan format yang mengganggu.",
        normal_style
    ))
    
    # Add step 2 interface screenshot
    add_image_to_story(story, "app/static/screenshots/step2.png", 
                      "Area input teks di Langkah 2 dengan tombol Clean Text", normal_style)
    
    story.append(Paragraph("Cara Menggunakan", subheading_style))
    story.append(Paragraph(
        "1. Dari Langkah 1, copy teks yang sudah diekstrak<br/>"
        "2. Buka Langkah 2<br/>"
        "3. Paste teks di area 'Input Text'<br/>"
        "4. Pilih jenis pembersihan (Standard atau For Save)<br/>"
        "5. Klik 'Clean Text'<br/>"
        "6. Copy hasil dengan 'Copy Cleaned Text'",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Apa yang Dibersihkan", subheading_style))
    cleaning_items = [
        "Header dokumen (Bab, Kelas, dll)",
        "Heading duplikat (A. A.)",
        "Baris yang berulang",
        "Caption gambar dan tabel",
        "Template form dengan simbol berlebihan",
        "Bagian indeks",
        "Kunci jawaban"
    ]
    
    for item in cleaning_items:
        story.append(Paragraph(f"• {item}", normal_style))
    
    # Add before/after cleaning comparison screenshot
    add_image_to_story(story, "app/static/screenshots/Hasil sebelum dan sesudah pembersihan teks.png", 
                      "Contoh hasil pembersihan teks", normal_style)
    
    story.append(PageBreak())
    
    # Bagian 5: Langkah 3
    story.append(Paragraph("5. Langkah 3: Pembagian Teks", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Tujuan", subheading_style))
    story.append(Paragraph(
        "Membagi teks yang sudah dibersihkan menjadi potongan-potongan kecil yang optimal untuk membuat embedding.",
        normal_style
    ))
    
    # Add step 3 interface screenshot
    add_image_to_story(story, "app/static/screenshots/step3.png", 
                      "Interface Langkah 3 dengan pilihan metode chunking", normal_style)
    
    story.append(Paragraph("Metode Pembagian", subheading_style))
    story.append(Paragraph(
        "Sentence: Berdasarkan kalimat, cocok untuk teks umum. "
        "Recursive: Berdasarkan paragraf lalu kalimat, lebih konsisten. "
        "Both: Bandingkan kedua metode untuk memilih yang terbaik.",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Parameter Penting", subheading_style))
    story.append(Paragraph(
        "Chunk Size: Ukuran potongan (350-500 karakter). Potongan besar = lebih banyak konteks "
        "tapi kurang presisi. Potongan kecil = lebih presisi tapi kurang konteks.",
        normal_style
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Overlap: Tumpang tindih antar potongan (50-100 karakter). Memastikan kontinuitas antar potongan.",
        normal_style
    ))
    
    # Add chunking results screenshot
    add_image_to_story(story, "app/static/screenshots/preview-chunking.png", 
                      "Preview Hasil Chunk", normal_style)
    
    # Bagian 6: Langkah 4
    story.append(Paragraph("6. Langkah 4: Embedding dan Penyimpanan", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Tujuan", subheading_style))
    story.append(Paragraph(
        "Membuat vector embedding dari potongan teks dan menyimpannya ke database untuk pencarian semantik.",
        normal_style
    ))
    
    # Add step 4 metadata form screenshot
    add_image_to_story(story, "app/static/screenshots/step4.png", 
                      "Form metadata di Langkah 4", normal_style)
    
    story.append(Paragraph("Informasi yang Diperlukan", subheading_style))
    story.append(Paragraph("• Table Name: Nama tabel database (contoh: 'buku_matematika')", normal_style))
    story.append(Paragraph("• Chunking Method: Pilih metode yang digunakan di Langkah 3", normal_style))
    story.append(Paragraph("• Subject Name: Mata pelajaran (contoh: 'Matematika')", normal_style))
    story.append(Paragraph("• Grade Level: Tingkat kelas (contoh: 'Kelas 10')", normal_style))
    story.append(Paragraph("• File Name: Nama file asli", normal_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Proses yang Terjadi", subheading_style))
    story.append(Paragraph(
        "1. Potongan teks dikirim ke layanan AI untuk membuat embedding<br/>"
        "2. Vector embedding dibuat untuk setiap potongan<br/>"
        "3. Data disimpan ke database dengan metadata<br/>"
        "4. Anda mendapat konfirmasi dan statistik",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Data Berhasil Disimpan pada Supabase", subheading_style))
    
    # Add step 4 result screenshots
    add_image_to_story(story, "app/static/screenshots/step4-result.png", 
                      "Pesan Step 4 Berhasil", normal_style)
    
    add_image_to_story(story, "app/static/screenshots/supabase.png", 
                      "Hasil di Supabase", normal_style)
    
    story.append(PageBreak())
    
    # Bagian 7: Langkah 5
    story.append(Paragraph("7. Langkah 5: Context Injection (Dilanjutkan pada N8n)", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Jalankan Workflow pada N8n", subheading_style))
    story.append(Paragraph(
        "Setelah data berhasil disimpan ke database, langkah selanjutnya adalah menjalankan workflow N8n "
        "untuk melakukan context injection. Akses workflow di: "
        "https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f",
        normal_style
    ))
    
    # Add N8n workflow screenshot
    add_image_to_story(story, "app/static/screenshots/n8n.png", 
                      "n8n Workflow", normal_style)
    
    story.append(PageBreak())
    
    # Bagian 8: Alur Kerja
    story.append(Paragraph("8. Alur Kerja Lengkap", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Untuk Dokumen Sederhana", subheading_style))
    story.append(Paragraph(
        "Langkah 1: Simple Extraction → Upload PDF → Copy teks<br/>"
        "Langkah 2: Standard cleaning → Copy teks bersih<br/>"
        "Langkah 3: Sentence chunking → Copy untuk Langkah 4<br/>"
        "Langkah 4: Isi metadata → Generate embedding<br/>"
        "Langkah 5: Jalankan Workflow N8n (https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f)",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Untuk Buku Pelajaran", subheading_style))
    story.append(Paragraph(
        "Langkah 1: Chapter Extraction → Definisikan bab → Copy teks terstruktur<br/>"
        "Langkah 2: Standard cleaning → Copy teks bersih<br/>"
        "Langkah 3: Coba kedua metode → Pilih yang terbaik → Copy untuk Langkah 4<br/>"
        "Langkah 4: Isi metadata lengkap → Generate embedding<br/>"
        "Langkah 5: Jalankan Workflow N8n (https://grub-robust-positively.ngrok-free.app/workflow/LZC8htopQ2YSL21f)",
        normal_style
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Perkiraan Waktu", subheading_style))
    story.append(Paragraph("• Langkah 1: 1-3 menit", normal_style))
    story.append(Paragraph("• Langkah 2: 30 detik - 1 menit", normal_style))
    story.append(Paragraph("• Langkah 3: 1-2 menit", normal_style))
    story.append(Paragraph("• Langkah 4: 2-10 menit", normal_style))
    story.append(Paragraph("• Langkah 5: +- 1 Jam (978 Data)", normal_style))
    
    story.append(PageBreak())
    
    # Bagian 9: Mengatasi Masalah
    story.append(Paragraph("9. Mengatasi Masalah", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Masalah Umum dan Solusi", subheading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Upload PDF Gagal", subheading_style))
    story.append(Paragraph("• Periksa ukuran file (harus di bawah 50MB)", normal_style))
    story.append(Paragraph("• Pastikan file adalah PDF yang valid", normal_style))
    story.append(Paragraph("• Coba refresh halaman", normal_style))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("Tidak Ada Teks yang Diekstrak", subheading_style))
    story.append(Paragraph("• PDF mungkin berbasis gambar (hasil scan) - perlu OCR", normal_style))
    story.append(Paragraph("• PDF mungkin dilindungi password", normal_style))
    story.append(Paragraph("• Coba metode ekstraksi yang berbeda", normal_style))
    story.append(Spacer(1, 8))
    
    story.append(Paragraph("Hasil Chunking Tidak Sesuai", subheading_style))
    story.append(Paragraph("• Coba ubah ukuran chunk size", normal_style))
    story.append(Paragraph("• Ganti metode chunking", normal_style))
    story.append(Paragraph("• Periksa apakah teks sudah dibersihkan dengan baik", normal_style))
    story.append(Spacer(1, 8))
    
    story.append(PageBreak())
    
    # Bagian 10: Tips dan Trik
    story.append(Paragraph("10. Tips dan Trik", heading_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Tips Terbaik", subheading_style))
    story.append(Paragraph("• Mulai dengan dokumen kecil untuk test", normal_style))
    story.append(Paragraph("• Simpan progress: Copy hasil dari setiap langkah", normal_style))
    story.append(Paragraph("• Gunakan nama yang jelas untuk tabel dan metadata", normal_style))
    story.append(Paragraph("• Test berbagai parameter untuk hasil optimal", normal_style))
    story.append(Paragraph("• Dokumentasikan setting yang berhasil untuk dokumen serupa", normal_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Rekomendasi Parameter", subheading_style))
    story.append(Paragraph("• Untuk buku pelajaran: Chunk size 400-500, Overlap 75-100", normal_style))
    story.append(Paragraph("• Untuk artikel ilmiah: Chunk size 300-400, Overlap 50-75", normal_style))
    # story.append(Paragraph("• Untuk dokumen teknis: Recursive chunking lebih baik", normal_style))
    # story.append(Paragraph("• Untuk teks naratif: Sentence chunking lebih cocok", normal_style))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Penggunaan Chatbot Bonibot", subheading_style))
    story.append(Paragraph(
        "Setelah data berhasil disimpan ke database, Anda dapat menggunakan chatbot Bonibot "
        "untuk mencari informasi dari dokumen yang sudah diproses. Akses Bonibot di: "
        "https://www.bonibot.ceee17.xyz/",
        normal_style
    ))
    
    story.append(PageBreak())
    
    # Footer
    story.append(Paragraph("Siap Memulai?", heading_style))
    story.append(Paragraph(
        "Anda sekarang sudah memiliki semua informasi yang diperlukan untuk menggunakan Context Injection "
        "Processing Pipeline dengan efektif. Kunjungi dashboard aplikasi untuk mulai memproses dokumen Anda.",
        normal_style
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"Manual Versi 1.0 | Dibuat pada {datetime.datetime.now().strftime('%d %B %Y')}",
        normal_style
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"Jessen Chayadi - 535220023",
        normal_style
    ))
    
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"https://www.skripsi.ceee17.xyz/manual/",
        normal_style
    ))
    
    # Build the PDF
    doc.build(story)
    
    # Get the PDF data
    pdf_data = buffer.getvalue()
    buffer.close()
    
    # Return the PDF as a response
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=Manual_Context_Injection_Pipeline_{datetime.datetime.now().strftime('%Y%m%d')}.pdf"
        }
    )