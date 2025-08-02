# Financial Planning Advisor

Aplikasi perencanaan keuangan pribadi berbasis AI yang memberikan analisis komprehensif dan rekomendasi keuangan yang dipersonalisasi.

## 🚀 Fitur Utama

### 📊 Analisis Keuangan Komprehensif
- **Net Worth Calculation**: Perhitungan kekayaan bersih
- **Financial Health Score**: Skor kesehatan keuangan (0-100)
- **Risk Assessment**: Penilaian tingkat risiko (LOW/MEDIUM/HIGH)
- **Multiple Financial Ratios**: 
  - Debt-to-Income Ratio
  - Liquidity Ratio
  - Savings Rate
  - Emergency Fund Ratio
  - Investment Ratio
  - Debt Ratio
  - Cash Flow Ratio

### 🤖 AI Powered Analysis
- **Personalized Recommendations**: Rekomendasi berdasarkan profil keuangan
- **Action Plan**: Rencana aksi yang dapat diimplementasikan
- **Risk Assessment**: Analisis risiko berdasarkan multiple indikator
- **Financial Health Scoring**: Sistem scoring yang komprehensif

### 🎯 Goal Planning & Projections
- **Financial Goal Setting**: Penetapan tujuan keuangan
- **Inflation-Adjusted Projections**: Proyeksi dengan memperhitungkan inflasi
- **Monthly Savings Calculation**: Perhitungan setoran bulanan yang diperlukan
- **Visual Goal Tracking**: Grafik perbandingan target vs proyeksi

### 💬 AI Chat Consultation
- **Interactive Chat**: Konsultasi langsung dengan AI Financial Advisor
- **Multiple AI Models**: Pilihan model AI (DeepSeek, Qwen, Gemma)
- **Context-Aware Responses**: Respons berdasarkan data keuangan pengguna

### 📄 Report Generation
- **PDF Report**: Laporan lengkap dalam format PDF
- **Comprehensive Analysis**: Analisis mendalam dengan rekomendasi
- **Professional Formatting**: Format laporan yang profesional

## 🛠️ Teknologi yang Digunakan

- **Frontend**: Streamlit
- **Data Processing**: NumPy, Pandas
- **Financial Calculations**: Custom Financial Functions
- **Data Display**: Pandas DataFrames (Clean Tables)
- **PDF Generation**: ReportLab (Professional Tables & Styling)
- **AI Integration**: OpenRouter API
- **Chat Interface**: Streamlit Chat Components

## 📦 Instalasi

1. Clone repository ini
2. Install dependencies:
```bash
pip install -r requirement.txt
```

3. Jalankan aplikasi:
```bash
streamlit run main.py
```

## 🚀 Deployment

### Streamlit Cloud
1. Fork repository ini ke GitHub
2. Buka [Streamlit Cloud](https://share.streamlit.io/)
3. Connect dengan GitHub repository
4. Deploy aplikasi dengan konfigurasi otomatis

### Local Development
```bash
# Install dependencies
pip install -r requirement.txt

# Run locally
streamlit run main.py

# Run with specific port
streamlit run main.py --server.port 8501
```

## 🔧 Dependencies

- `streamlit>=1.28.0`: Web framework
- `numpy>=1.24.0`: Numerical computing
- `pandas>=2.0.0`: Data manipulation and display
- `reportlab>=4.0.0`: Professional PDF generation
- `requests>=2.31.0`: HTTP requests

## 🐛 Fixes yang Dilakukan

### 1. Module Import Error
- **Issue**: `NameError: name 'st' is not defined` di `financial_calculator.py`
- **Fix**: Menambahkan `import streamlit as st` di `financial_calculator.py`

### 2. Circular Import Issue
- **Issue**: Circular reference dalam `financial_calculator.py` dengan `fc.future_value()`
- **Fix**: Mengubah pemanggilan fungsi menjadi direct call tanpa prefix module

### 3. Missing Dependencies
- **Issue**: File `requirement.txt` kosong
- **Fix**: Menambahkan semua dependencies yang diperlukan

### 4. Enhanced Financial Analysis
- **Improvement**: Menambahkan indikator keuangan tambahan
- **New Features**:
  - Emergency Fund Ratio
  - Investment Ratio
  - Debt Ratio
  - Cash Flow Ratio
  - Financial Health Score (0-100)
  - Risk Assessment (LOW/MEDIUM/HIGH)
  - Comprehensive AI Analysis
  - Action Plan Generation

### 5. Grafik Proyeksi Keuangan
- **Issue**: Grafik tidak muncul dengan benar
- **Fix**: 
  - Perbaikan fungsi `plot_goals()` dengan error handling yang lebih baik
  - Penambahan validasi data goals
  - Peningkatan visualisasi dengan warna dan label yang lebih baik
  - Fallback ke tabel jika grafik gagal

### 6. OpenRouter API Key Integration
- **Issue**: Tidak ada input untuk API key OpenRouter
- **Fix**:
  - Menambahkan input field untuk OpenRouter API Key
  - Mengupdate fungsi `get_ai_response()` untuk menerima API key
  - Menambahkan validasi API key sebelum menggunakan chat AI
  - Menambahkan expander untuk konfigurasi API key

### 7. PDF Report Unicode Error
- **Issue**: `UnicodeEncodeError: 'latin-1' codec can't encode character '\u2705'` saat mengunduh laporan
- **Fix**:
  - Menambahkan fungsi `clean_text_for_pdf()` untuk menghapus karakter Unicode
  - Mengganti emoji dengan teks yang kompatibel (✅ → [OK], ⚠️ → [WARNING], dll)
  - Menambahkan error handling dengan fallback encoding
  - Menambahkan informasi tambahan di laporan (Financial Health Score, Risk Assessment)
  - Menambahkan section Action Plan di laporan PDF

### 8. Input Format Enhancement & Arrow Character Fix
- **Issue**: 
  - Input angka tidak ada format titik ribuan
  - Error encoding karakter arrow (→) di PDF
- **Fix**:
  - Menambahkan help text dengan contoh format angka (10.000.000)
  - Menambahkan tips format angka di header form
  - Menambahkan locale setting untuk format Indonesia
  - Menambahkan fungsi `format_number_with_separator()`
  - Menambahkan replacement untuk karakter arrow (→ → ->)
  - Menambahkan help text di semua input field angka

### 9. Enhanced AI Chat & PDF Report Integration
- **Issue**: 
  - Chat history tidak tersimpan dengan baik
  - PDF report tidak mencakup hasil chat
  - Error encoding Unicode characters di PDF
- **Fix**:
  - **Persistent Chat Storage**: Chat history tersimpan di session state
  - **Clear Chat Feature**: Tombol untuk menghapus riwayat chat
  - **Chat Counter**: Menampilkan jumlah pesan dalam chat
  - **Enhanced PDF Report**: Menambahkan section "Riwayat Konsultasi AI"
  - **Comprehensive Unicode Handling**: Menambahkan 50+ karakter Unicode replacement
  - **Better Error Handling**: Fallback encoding dengan UTF-8
  - **Improved AI Prompts**: Instruksi untuk jawaban dalam bahasa Indonesia

### 10. Improved Chat UI & Report Download
- **Issue**: 
  - Chat tidak berlanjut ke bawah dengan baik
  - Tombol download report tidak mudah diakses
  - UI chat kurang terorganisir
- **Fix**:
  - **Continuous Chat Flow**: Chat berlanjut ke bawah dengan auto-scroll
  - **Bottom Report Section**: Tombol download report dipindah ke bawah
  - **Enhanced Chat Controls**: Clear chat, export chat, dan chat counter
  - **Better Chat Layout**: Section terpisah untuk riwayat dan input
  - **Export Chat Feature**: Tombol untuk mengekspor riwayat chat ke file
  - **Improved UI**: CSS styling untuk chat container yang lebih baik
  - **Auto-scroll**: Chat otomatis scroll ke bawah saat ada pesan baru

### 11. Automatic Currency Formatting
- **Issue**: 
  - Tips format angka yang mengganggu
  - Input keuangan tidak otomatis dengan pemisah ribuan
  - User experience kurang smooth
- **Fix**:
  - **Removed Tips Text**: Menghilangkan tulisan tips format angka
  - **Automatic Currency Input**: Semua input keuangan menggunakan text_input dengan format otomatis
  - **Currency Parser**: Fungsi `parse_currency_input()` untuk konversi string ke integer
  - **Better Help Text**: Help text yang lebih informatif untuk setiap field
  - **Default Values**: Nilai default dengan format yang benar (10.000.000)
  - **User-Friendly**: Input yang lebih natural dan mudah digunakan

### 12. Enhanced Goal Input & Risk Profile
- **Issue**: 
  - Target dana di tujuan keuangan tidak ada pemisah ribuan
  - Profil risiko hanya slider tanpa keterangan status
- **Fix**:
  - **Goal Amount Formatting**: Target dana otomatis dengan pemisah ribuan
  - **Goal Amount Display**: Menampilkan nilai yang sudah diformat di bawah input
  - **Risk Profile Selectbox**: Mengubah slider menjadi selectbox dengan keterangan
  - **Risk Level Descriptions**: 5 level risiko dengan keterangan lengkap
  - **Risk Profile Display**: Menampilkan profil risiko di hasil analisis
  - **Dynamic Asset Allocation**: Alokasi aset berdasarkan profil risiko user
  - **Color-coded Risk**: Emoji dan warna untuk setiap level risiko

### 13. Streamlit Cloud Deployment Fix
- **Issue**: 
  - `ModuleNotFoundError: numpy_financial` saat deployment di Streamlit Cloud
  - Dependency yang tidak diperlukan menyebabkan error
- **Fix**:
  - **Removed Unused Import**: Menghapus `numpy_financial` yang tidak digunakan
  - **Updated Requirements**: Menghapus `numpy-financial>=1.0.0` dari requirements.txt
  - **Streamlit Config**: Menambahkan `.streamlit/config.toml` untuk konfigurasi deployment
  - **Optimized Dependencies**: Hanya menggunakan library yang benar-benar diperlukan
  - **Deployment Ready**: Aplikasi siap untuk deployment di Streamlit Cloud

### 14. Code Consolidation & Optimization
- **Issue**: 
  - File terpisah menyebabkan kompleksitas yang tidak perlu
  - Import dependencies yang berlebihan
- **Fix**:
  - **Merged financial_calculator.py**: Menggabungkan semua fungsi ke main.py
  - **Removed financial_calculator.py**: Menghapus file yang tidak diperlukan
  - **Updated Function Calls**: Mengubah `fc.function()` menjadi `function()`
  - **Simplified Structure**: Struktur kode yang lebih sederhana dan mudah dikelola
  - **Reduced Dependencies**: Menghapus import yang tidak diperlukan
  - **Better Maintainability**: Kode yang lebih mudah dipelihara

### 15. Deployment Cache Issue Fix
- **Issue**: 
  - `ModuleNotFoundError: financial_calculator` saat deployment di Streamlit Cloud
  - File cache Python yang masih ada menyebabkan error
- **Fix**:
  - **Cleared Python Cache**: Menghapus folder `__pycache__` dan file cache
  - **Added .gitignore**: Mencegah file cache masuk ke repository
  - **Clean Deployment**: Memastikan deployment tanpa file cache yang mengganggu
  - **Cache Prevention**: File .gitignore mencegah cache files masuk ke git

### 16. Complete Code Consolidation
- **Issue**: 
  - Multiple file structure yang kompleks
  - Import dependencies yang berlebihan
  - Maintenance yang sulit
- **Fix**:
  - **Merged ai_chat.py**: Menggabungkan fungsi AI chat ke main.py
  - **Merged report_generator.py**: Menggabungkan fungsi PDF generation ke main.py
  - **Removed ai_chat.py**: File sudah tidak diperlukan
  - **Removed report_generator.py**: File sudah tidak diperlukan
  - **Updated Function Calls**: Mengubah `ai.function()` dan `rg.function()` menjadi `function()`
  - **Single File Application**: Semua fungsi dalam satu file main.py
  - **Simplified Dependencies**: Hanya import yang diperlukan
  - **Better Maintainability**: Kode yang lebih mudah dipelihara

### 17. Simplified Data Display (No Charts)
- **Issue**: 
  - Grafik interaktif yang kompleks dan berat
  - Dependency plotly yang tidak diperlukan
  - Loading time yang lambat
- **Fix**:
  - **Removed Plotly**: Menghapus library plotly dan matplotlib
  - **Replaced with Tables**: Mengganti grafik dengan tabel yang bersih
  - **Enhanced Table Display**: Tabel dengan format yang rapi dan informatif
  - **Added Summary Metrics**: Ringkasan target keuangan dengan metrics
  - **Simplified Dependencies**: Menghapus plotly dari requirements.txt
  - **Better Performance**: Loading time yang lebih cepat tanpa grafik
  - **Clean UI**: Interface yang lebih sederhana dan mudah dibaca

### 18. Enhanced PDF Generation with ReportLab
- **Issue**: 
  - FPDF memiliki keterbatasan dalam styling dan formatting
  - Tabel yang tidak rapi dan sulit dibaca
  - Tidak ada warna dan styling yang profesional
- **Fix**:
  - **Replaced FPDF with ReportLab**: Mengganti library PDF generation
  - **Professional Tables**: Tabel dengan styling yang rapi dan profesional
  - **Color-coded Elements**: Skor kesehatan dan risiko dengan warna
  - **Better Typography**: Font dan spacing yang lebih baik
  - **Enhanced Layout**: Layout yang lebih terstruktur dan mudah dibaca
  - **Improved Error Handling**: Error handling yang lebih robust
  - **Professional Styling**: Header, footer, dan styling yang konsisten

## 📊 Indikator Keuangan

### Indikator Utama
1. **Net Worth**: Kekayaan bersih (aset - liabilitas)
2. **Liquidity Ratio**: Rasio likuiditas dalam bulan
3. **Debt-to-Income Ratio**: Rasio utang terhadap pendapatan
4. **Savings Rate**: Persentase tabungan dari pendapatan

### Indikator Tambahan
1. **Emergency Fund Ratio**: Dana darurat dalam bulan pengeluaran
2. **Investment Ratio**: Persentase investasi dari total aset
3. **Debt Ratio**: Rasio utang terhadap total aset
4. **Cash Flow Ratio**: Rasio arus kas positif

## 🎯 Financial Health Score

Sistem scoring 0-100 berdasarkan:
- **Emergency Fund (25 points)**: 6+ bulan = 25, 3-6 bulan = 15, 1-3 bulan = 5
- **Debt-to-Income (20 points)**: <30% = 20, <40% = 15, <50% = 10, <60% = 5
- **Savings Rate (20 points)**: >30% = 20, >20% = 15, >10% = 10, >5% = 5
- **Investment Ratio (15 points)**: >50% = 15, >30% = 10, >10% = 5
- **Debt Ratio (20 points)**: <30% = 20, <50% = 15, <70% = 10, <90% = 5

## 🚨 Risk Assessment

- **LOW**: DTI < 0.4, Emergency Fund ≥ 6 bulan, Savings Rate ≥ 20%
- **MEDIUM**: DTI < 0.5, Emergency Fund ≥ 3 bulan, Savings Rate ≥ 10%
- **HIGH**: DTI ≥ 0.5, Emergency Fund < 3 bulan, Savings Rate < 10%

## 📝 Cara Penggunaan

1. **Input Data Klien**: Masukkan informasi profil dan data keuangan
2. **Set Financial Goals**: Tetapkan tujuan keuangan dengan prioritas
3. **Review Analysis**: Lihat hasil analisis dan rekomendasi AI
4. **Chat Consultation**: Konsultasi lebih lanjut dengan AI Advisor
5. **Download Report**: Unduh laporan lengkap dalam format PDF

### 🔑 Setup OpenRouter API Key

Untuk menggunakan fitur chat AI:
1. Daftar di [OpenRouter](https://openrouter.ai/)
2. Buat API key di [Keys Page](https://openrouter.ai/keys)
3. Masukkan API key di aplikasi (tab Chat → Konfigurasi API Key)
4. Pilih model AI yang diinginkan
5. Mulai konsultasi dengan AI Financial Advisor

### 💰 Format Input Angka

Untuk input data keuangan:
- **Automatic Formatting**: Input otomatis dengan pemisah ribuan
- **Natural Input**: Ketik langsung dengan format 10.000.000
- **Smart Parsing**: Sistem otomatis mengkonversi ke angka
- **Default Values**: Nilai default sudah dalam format yang benar
- **Help Text**: Panduan format di setiap field input
- **User-Friendly**: Tidak perlu tips tambahan, langsung bisa digunakan

### 🎯 Tujuan Keuangan

Untuk input tujuan keuangan:
- **Currency Formatting**: Target dana otomatis dengan pemisah ribuan
- **Real-time Display**: Nilai yang sudah diformat ditampilkan di bawah input
- **Goal Tracking**: Sistem melacak progress tujuan keuangan
- **Priority Setting**: Tetapkan prioritas untuk setiap tujuan

### 📊 Profil Risiko

Untuk pemilihan profil risiko:
- **5 Level Risiko**: Konservatif hingga Sangat Agresif
- **Detailed Descriptions**: Keterangan lengkap untuk setiap level
- **Color-coded**: Emoji dan warna untuk identifikasi cepat
- **Asset Allocation**: Alokasi aset otomatis berdasarkan profil risiko
- **Risk Assessment**: Analisis risiko yang dipersonalisasi

### 💬 Fitur AI Chat

Untuk konsultasi dengan AI Financial Advisor:
- **Persistent Chat**: Riwayat chat tersimpan selama sesi
- **Clear Chat**: Tombol untuk menghapus riwayat chat
- **Export Chat**: Tombol untuk mengekspor riwayat chat ke file
- **Chat Counter**: Menampilkan jumlah pesan dalam chat
- **Continuous Flow**: Chat berlanjut ke bawah dengan auto-scroll
- **API Key**: Masukkan OpenRouter API key untuk menggunakan chat
- **Model Selection**: Pilih model AI yang diinginkan
- **Context-Aware**: AI memiliki akses ke data keuangan pengguna
- **PDF Integration**: Riwayat chat termasuk dalam laporan PDF
- **Bottom Report**: Tombol download report dipindah ke bagian bawah

## 🤝 Kontribusi

Silakan berkontribusi dengan:
- Melaporkan bugs
- Menambahkan fitur baru
- Meningkatkan dokumentasi
- Optimasi performa

## 📄 License

MIT License
