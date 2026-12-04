# GeoSiaga
**Analyze. Predict. Prepare.**

> AI-Powered Natural Disaster Classification and Visualization Dashboard for Sumatra.

**Judul Penelitian:**
*"Analisis dan Visualisasi Klasifikasi Jenis Bencana Alam di Sumatra Menggunakan Decision Tree, Random Forest, dan Naive Bayes."*

---

## 1. Deskripsi & Tujuan Aplikasi
**GeoSiaga** adalah dashboard berbasis Python dan Streamlit untuk menganalisis, memvisualisasikan, dan mengklasifikasikan jenis bencana alam di 10 provinsi wilayah Sumatra menggunakan tiga algoritma Machine Learning: **Decision Tree**, **Random Forest**, dan **Gaussian Naive Bayes**.

Tujuan utama aplikasi ini adalah membantu mahasiswa, peneliti, akademisi, dan pengambil keputusan memahami karakteristik, tren, distribusi wilayah, serta performa klasifikasi bencana alam sebagai informasi pendukung mitigasi bencana.

## 2. Teknologi yang Digunakan
- **Framework:** Python 3.11+, Streamlit
- **Data Processing:** Pandas, NumPy, OpenPyXL
- **Machine Learning:** Scikit-learn, Joblib
- **Data Visualization:** Plotly Express, Plotly Graph Objects, Matplotlib, Seaborn
- **Geospatial Visualization:** Folium, Streamlit-Folium
- **AI Chatbot:** Google Gemini REST API (opsional via `.env`) + Pandas Rule-Based Fallback

## 3. Struktur Folder
```text
GeoSiaga/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── data/
│   └── Data bencana di pulau Sumatra 2020-2026.xlsx
├── assets/
│   ├── logo.png
│   └── style.css
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Data_Exploration.py
│   ├── 3_Data_Visualization.py
│   ├── 4_Machine_Learning.py
│   ├── 5_Prediction.py
│   ├── 6_Geospatial_Map.py
│   ├── 7_AI_Chatbot.py
│   └── 8_About.py
├── utils/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── eda.py
│   ├── model_trainer.py
│   ├── model_evaluator.py
│   ├── prediction.py
│   ├── visualization.py
│   ├── geospatial.py
│   ├── chatbot.py
│   └── helpers.py
├── models/
│   └── .gitkeep
└── geo_data/
    └── .gitkeep
```

## 4. Persyaratan & Cara Instalasi

### Membuat Virtual Environment
```bash
python -m venv .venv
```
Aktifkan virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### Menginstal Dependencies
```bash
pip install -r requirements.txt
```

## 5. Cara Memasukkan Dataset
Pastikan file dataset Excel ditempatkan di:
```text
data/Data bencana di pulau Sumatra 2020-2026.xlsx
```
dengan nama sheet `Sheet1`.

## 6. Cara Menjalankan Aplikasi
```bash
streamlit run app.py
```

## 7. Cara Training Model & Menggunakan Fitur Prediksi
1. Buka menu **Machine Learning** pada sidebar.
2. Pilih skenario eksperimen:
   - **Eksperimen 1:** Fitur Waktu & Wilayah (`Provinsi`, `Kabupaten`, `Tahun`, `Bulan`, `Minggu`).
   - **Eksperimen 2:** Fitur Waktu, Wilayah, dan Dampak Pascakejadian.
3. Atur proporsi *train-test split*, *random state*, dan algoritma, lalu klik **Latih Model Sekarang**.
4. Model otomatis dievaluasi dan disimpan ke folder `models/`.
5. Buka menu **Prediction** untuk melakukan klasifikasi satu kejadian atau membandingkan ketiga algoritma sekaligus.

## 8. Cara Mengaktifkan API Chatbot (Opsional)
Secara default, **GeoSiaga AI Assistant** berjalan penuh secara lokal menggunakan *Dataset Rule-Based Engine* berbasis Pandas. Jika ingin mengaktifkan mode Gemini API:
1. Salin `.env.example` menjadi `.env`.
2. Isi `GEMINI_API_KEY=<api_key_anda>`.
3. Restart aplikasi Streamlit.

## 9. Troubleshooting
- **Dataset tidak ditemukan:** Pastikan file `Data bencana di pulau Sumatra 2020-2026.xlsx` berada di dalam folder `data/`.
- **Halaman Prediction menampilkan peringatan model belum tersedia:** Latih model terlebih dahulu melalui halaman **Machine Learning**.
- **Peta menampilkan marker centroid:** Dataset tidak memiliki kolom koordinat kejadian (`latitude`/`longitude`). Letakkan file batas provinsi `.geojson` di folder `geo_data/` jika ingin mengaktifkan mode *choropleth*.
