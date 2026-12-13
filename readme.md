# Evaluasi Performa Large Language Model (LLM) pada Pertanyaan Dasar AI & Machine Learning

Dokumentasi teknis untuk proyek Tugas Kelompok ke-2 (Week 4) — *Artificial Intelligence Development Frameworks* (BINUS Online).  
Dokumen ini merangkum progres sistem yang sudah dibangun saat ini, komponen yang tersedia untuk tahap berikutnya, serta cara penggunaannya.

---

## 1. Progres Saat Ini

Hingga tahap ini, dua komponen fondasi sistem evaluasi otomatis telah selesai dibangun dan diverifikasi:

1. **Gold Dataset (`evaluation/gold.json`) — Selesai**
   - Berisi **25 pasangan `query` dan `answer`** dalam bahasa Inggris yang mencakup 5 subtopik: *Artificial Intelligence*, *Machine Learning*, *Deep Learning*, *Large Language Model*, serta *Training dan Model Evaluation*.
   - Setiap jawaban referensi disusun singkat, objektif, dan spesifik sebagai acuan pembanding.

2. **Evaluation Engine (`evaluation/evaluator.py` & `evaluation/__init__.py`) — Selesai & Teruji**
   - Menghitung skor kemiripan antara jawaban LLM dan `gold.json` menggunakan `difflib.SequenceMatcher` (rentang `0.0` hingga `1.0`) setelah normalisasi *strip* dan *lowercase*.
   - Memetakan `gold.json` ke dalam *dictionary* berbasis `query` ($O(1)$) agar pencocokan cepat, aman terhadap perbedaan huruf besar/spasi, serta tidak *crash* jika ada input kosong (`None`) atau `query` yang tidak terdaftar.
   - Sudah lolos seluruh skenario pengujian mandiri pada `test_evaluator.py` (`[PASS] Semua pengujian lulus!`).

3. **Kerangka Tahap Berikutnya (`runner.py` & `report.json`) — Siap Diintegrasikan**
   - `runner.py` dan `report.json` sudah tersedia di *root* proyek sebagai titik integrasi untuk eksekusi inferensi model, pencatatan *observability*, dan analisis kegagalan (*failure detection*).

### Struktur Direktori Saat Ini

```text
project_root/
├── evaluation/
│   ├── __init__.py        # Package initializer
│   ├── gold.json          # 25 Q&A referensi
│   └── evaluator.py       # Evaluation Engine (SequenceMatcher)
├── runner.py              # Kerangka runner untuk tahap eksekusi model
├── report.json            # File output hasil evaluasi
├── test_evaluator.py      # Unit test mandiri untuk evaluator.py
└── README.md              # Dokumentasi progres & penggunaan
```

---

## 2. Komponen yang Tersedia untuk Tahap Berikutnya

Seluruh fungsi pada `evaluation/evaluator.py` sudah siap diimpor langsung ke script lain maupun dijalankan dari terminal:

| Fungsi / Komponen | Input | Output | Kegunaan |
| :--- | :--- | :--- | :--- |
| `similarity(a, b)` | `a: str`, `b: str` | `float` (`0.0`–`1.0`) | Menghitung rasio kemiripan karakter mentah dengan `SequenceMatcher`. |
| `evaluate(pred, gold)` | `pred: str`, `gold: str` | `float` (`0.0`–`1.0`) | Menormalisasi teks (*strip* & *lowercase*) lalu menghitung skor kemiripan. |
| `load_gold(gold_path=None)` | `gold_path` (opsional) | `dict[str, str]` | Memuat `evaluation/gold.json` menjadi mapping `{query_lower: answer}`. |
| `evaluate_predictions(preds, ...)` | `preds: list[dict]` | `list[dict]` + `report.json` | Mengevaluasi *batch* prediksi terhadap `gold.json` dan menyimpannya ke JSON. |
| `save_report(results, output_path)` | `results: list[dict]` | `Path` | Menyimpan daftar hasil evaluasi ke berkas JSON (`indent=2`). |

### Format Data yang Didukung

**Input (`preds`) yang diterima oleh `evaluate_predictions`:**
```json
[
  {
    "query": "What is overfitting?",
    "response": "Overfitting is when a model learns noise instead of patterns.",
    "latency": 0.85,
    "prompt_type": "zero_shot"
  }
]
```
*(Key `"prompt_type"` juga mendukung fallback `"prompt"`.)*

**Output (`results` & `report.json`) yang dihasilkan:**
```json
[
  {
    "query": "What is overfitting?",
    "score": 1.0,
    "latency": 0.85,
    "prompt": "zero_shot"
  }
]
```

---

## 3. Cara Penggunaan

### A. Menggunakan sebagai Modul Python (di `runner.py` atau Notebook)

```python
from evaluation.evaluator import evaluate_predictions

preds = [
    {
        "query": "What is overfitting?",
        "response": "Overfitting is when a model learns noise instead of patterns.",
        "latency": 0.85,
        "prompt_type": "zero_shot",
    }
]

# Menghitung skor seluruh prediksi dan otomatis menyimpan ke report.json
results = evaluate_predictions(preds)
```

Jika hanya ingin menghitung skor satu pasangan teks secara langsung:
```python
from evaluation.evaluator import evaluate

score = evaluate(
    pred="Overfitting is when a model learns noise.",
    gold="Overfitting is when a model learns noise instead of patterns.",
)
```

### B. Menjalankan Lewat Terminal (CLI)

1. **Cek kesiapan modul & jumlah soal di `gold.json`:**
   ```bash
   python evaluation/evaluator.py
   ```
2. **Mengevaluasi file prediksi JSON secara langsung:**
   ```bash
   python evaluation/evaluator.py --preds predictions.json --output report.json
   ```

