import json

import folium
import joblib
import pandas as pd
import sklearn
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(page_title='Prediksi Risiko Karhutla', page_icon='🔥', layout='wide')


# ---------- Muat model dan data (sekali saja, lalu disimpan di cache) ----------
@st.cache_resource
def muat_model():
    return joblib.load('model_rf.joblib')


@st.cache_data
def muat_data():
    df = pd.read_csv('dataset_karhutla.csv', parse_dates=['tanggal'])
    with open('kab_provinsi.geojson', encoding='utf-8') as f:
        geo = json.load(f)
    return df, geo


paket = muat_model()
model, FITUR = paket['model'], paket['fitur']
df, geo = muat_data()

if paket.get('sklearn') and paket['sklearn'] != sklearn.__version__:
    st.warning(f"Versi scikit-learn berbeda: model dibuat dengan {paket['sklearn']}, "
               f"website memakai {sklearn.__version__}. Samakan versinya di requirements.txt.")

# Batas level risiko. Tentukan bersama kelompok dan jelaskan alasannya di laporan.
BATAS_SEDANG, BATAS_TINGGI = 0.3, 0.6


def level(p):
    if p >= BATAS_TINGGI:
        return 'Tinggi'
    if p >= BATAS_SEDANG:
        return 'Sedang'
    return 'Rendah'


def pusat_peta(geojson):
    """Titik tengah peta dihitung otomatis dari batas kabupaten."""
    xs, ys = [], []

    def kumpul(c):
        if isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for x in c:
                kumpul(x)

    for f in geojson['features']:
        kumpul(f['geometry']['coordinates'])
    return [(min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2]


tgl_awal, tgl_akhir = df['tanggal'].min().date(), df['tanggal'].max().date()

st.title('🔥 Prediksi Risiko Kebakaran Hutan dan Lahan')
st.caption('Kalimantan Tengah · Model Random Forest · Data: NASA FIRMS, NASA POWER, GADM')

tab1, tab2, tab3 = st.tabs(['Prediksi Manual', 'Peta Risiko', 'Tentang'])

# ---------- Tab 1: isi cuaca sendiri ----------
with tab1:
    st.subheader('Masukkan kondisi cuaca hari ini')
    st.write('Model menebak peluang munculnya titik api **besok** di sebuah kabupaten.')
    c1, c2 = st.columns(2)
    suhu = c1.number_input('Suhu maksimum (°C)', 20.0, 45.0, 33.0)
    lembap = c1.number_input('Kelembapan (%)', 30.0, 100.0, 70.0)
    hujan = c1.number_input('Curah hujan hari ini (mm)', 0.0, 200.0, 0.0)
    angin = c1.number_input('Kecepatan angin (m/s)', 0.0, 20.0, 2.0)
    h7 = c2.number_input('Total hujan 7 hari terakhir (mm)', 0.0, 500.0, 5.0)
    h30 = c2.number_input('Total hujan 30 hari terakhir (mm)', 0.0, 1500.0, 40.0)
    kering = c2.number_input('Hari berturut-turut tanpa hujan', 0, 120, 10)
    bulan = c2.selectbox('Bulan', list(range(1, 13)), index=8,
                         format_func=lambda b: ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli',
                                                'Agustus', 'September', 'Oktober', 'November', 'Desember'][b - 1])

    if st.button('Prediksi risiko', type='primary'):
        nilai = {'suhu_max': suhu, 'kelembapan': lembap, 'hujan': hujan, 'angin': angin,
                 'hujan_7': h7, 'hujan_30': h30, 'hari_tanpa_hujan': kering, 'bulan': bulan}
        X = pd.DataFrame([[nilai[f] for f in FITUR]], columns=FITUR)
        p = model.predict_proba(X)[0, 1]
        lv = level(p)
        st.metric('Tingkat risiko', lv, f'Peluang titik api besok {p:.0%}', delta_color='off')
        if lv == 'Tinggi':
            st.error('Risiko tinggi: perketat patroli dan larangan membakar lahan.')
        elif lv == 'Sedang':
            st.warning('Risiko sedang: tingkatkan pemantauan.')
        else:
            st.success('Risiko rendah.')
        st.caption('Faktor yang paling berpengaruh pada model:')
        st.bar_chart(pd.Series(model.feature_importances_, index=FITUR).sort_values(), horizontal=True)

# ---------- Tab 2: peta per kabupaten ----------
with tab2:
    st.subheader('Peta risiko per kabupaten')
    tgl = st.date_input('Pilih tanggal (kondisi cuaca hari itu → risiko besoknya)', tgl_akhir,
                        min_value=tgl_awal, max_value=tgl_akhir)
    hari = df[df['tanggal'] == pd.Timestamp(tgl)].copy()
    if hari.empty:
        st.info('Tidak ada data untuk tanggal ini.')
    else:
        hari['peluang'] = model.predict_proba(hari[FITUR])[:, 1]
        hari['risiko'] = hari['peluang'].apply(level)

        peta = folium.Map(location=pusat_peta(geo), zoom_start=7)
        folium.Choropleth(geo_data=geo, data=hari, columns=['kabupaten', 'peluang'],
                          key_on='feature.properties.NAME_2', fill_color='YlOrRd',
                          fill_opacity=0.8, line_opacity=0.4, nan_fill_color='lightgray',
                          legend_name='Peluang titik api besok').add_to(peta)
        folium.GeoJson(geo, style_function=lambda f: {'fillOpacity': 0, 'weight': 0},
                       tooltip=folium.GeoJsonTooltip(fields=['NAME_2'], aliases=['Kabupaten:'])).add_to(peta)
        st_folium(peta, height=550, use_container_width=True, returned_objects=[])

        tabel = (hari[['kabupaten', 'peluang', 'risiko']]
                 .sort_values('peluang', ascending=False).reset_index(drop=True))
        st.dataframe(tabel.style.format({'peluang': '{:.0%}'}), hide_index=True, width='stretch')

# ---------- Tab 3: penjelasan ----------
with tab3:
    st.markdown(f'''
**Tujuan:** membantu peringatan dini karhutla dengan menunjukkan kabupaten yang cuacanya
paling rawan memicu titik api keesokan harinya.

**Data:**
- Titik api satelit VIIRS S-NPP dari NASA FIRMS (hanya kebakaran vegetasi, tingkat keyakinan nominal/tinggi)
- Cuaca harian dari NASA POWER: suhu maksimum, kelembapan, curah hujan, kecepatan angin
- Batas kabupaten dari GADM
- Periode data: {tgl_awal:%d %b %Y} – {tgl_akhir:%d %b %Y}

**Model:** Random Forest, dilatih pada data tahun-tahun awal dan diuji pada tahun
{paket.get('tahun_uji', '-')} yang tidak pernah dilihat saat pelatihan.

**Level risiko:** Rendah (< {BATAS_SEDANG:.0%}), Sedang ({BATAS_SEDANG:.0%}–{BATAS_TINGGI:.0%}),
Tinggi (≥ {BATAS_TINGGI:.0%}) berdasarkan peluang dari model.

**Batasan:**
- Hanya alat bantu, tidak menggantikan peringatan resmi BMKG atau BNPB.
- Cuaca diambil dari satu titik per kabupaten, dan satelit bisa terhalang awan.
- Model tidak tahu faktor manusia (misalnya pembukaan lahan), dan hasilnya menunjukkan
  kerawanan wilayah, bukan siapa yang membakar.
''')
