# Prediksi Risiko Karhutla – Kalimantan Tengah

Website MVP proyek AoL Artificial Intelligence (Random Forest).

## Isi folder
| File | Asal |
|---|---|
| `app.py` | Kode website |
| `requirements.txt` | Daftar library |
| `model_rf.joblib` | Drive `02_Model/` (hasil notebook 02_model) |
| `dataset_karhutla.csv` | Drive `01_Data/` (hasil notebook 01_olah_data) |
| `kab_provinsi.geojson` | Drive `01_Data/` (hasil notebook 01_olah_data) |

## Menjalankan di laptop
```
pip install -r requirements.txt
streamlit run app.py
```

## Sumber data
NASA FIRMS (VIIRS S-NPP), NASA POWER, GADM.
