# Prediksi Risiko Karhutla Kalimantan Tengah (AoL Artificial Intelligence)

Proyek ini memprediksi apakah besok akan muncul titik api di setiap kabupaten/kota
di Kalimantan Tengah berdasarkan data cuaca harian, menggunakan Random Forest.

Website: https://karhutla-risk-ai.streamlit.app/

## Isi repository
| File | Fungsi |
|---|---|
| 01_olah_data.ipynb | Mengolah data NASA FIRMS, NASA POWER, dan GADM menjadi dataset_karhutla.csv |
| 02_model.ipynb | Melatih dan mengevaluasi model (baseline, Logistic Regression, Random Forest) |
| app.py | Website Streamlit (Prediksi Manual, Peta Risiko, Tentang) |
| requirements.txt | Daftar library untuk website |
| dataset_karhutla.csv | Dataset hasil pengolahan |
| kab_provinsi.geojson | Batas kabupaten Kalimantan Tengah |
| model_rf.joblib | Model Random Forest yang sudah dilatih |

## Cara menjalankan
### A. Pengolahan data dan model (Google Colab)
1. Buat folder di Google Drive: `My Drive/AoL AI Karhutla/01_Data/firms/`
2. Download data titik api VIIRS S-NPP (Indonesia) dari https://firms.modaps.eosdis.nasa.gov/download/
   dan simpan file CSV-nya di folder `firms`.
3. Download GADM Indonesia level 2 (GeoJSON) dari https://gadm.org/ dan simpan di `01_Data`.
4. Buka `01_olah_data.ipynb` di Colab, lalu Runtime → Run all.
5. Buka `02_model.ipynb` di Colab, lalu Runtime → Run all.
   Model tersimpan di `AoL AI Karhutla/02_Model/model_rf.joblib`.

### B. Website (di laptop)
1. Install Python 3.13.
2. Jalankan:
   pip install -r requirements.txt
   streamlit run app.py
3. Buka http://localhost:8501 di browser.

## Sumber data
NASA FIRMS (VIIRS S-NPP 375 m), NASA POWER (cuaca harian), GADM 4.1 (batas wilayah).

## Anggota kelompok
- Ignatius Kenneth Sforza (2902580910)
- Repie Jeremy Sebastian (2902574542)
- Darren Gunawan (2902574510)
