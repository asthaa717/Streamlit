import numpy as np
import streamlit as st

NAMA, NIM = "Asthagina Delia Putri", "20244920001"

# Label bahasa Indonesia untuk menyusun kalimat otomatis (bukan bagian kode analisis)
LABEL = {"price": {"low": "harga rendah", "medium": "harga menengah", "high": "harga tinggi"},
         "variety": {"black": "teh hitam", "green": "teh hijau", "red": "teh merah"},
         "kind": {"bags": "teh celup", "granulated": "teh granul", "leafy": "teh daun"},
         "aroma": {"yes": "beraroma", "no": "tanpa aroma"}}
RANK = ["paling menentukan", "berada pada urutan kedua", "menempati urutan ketiga", "paling kecil bobotnya"]
KOMENTAR = {"variety": "pengembangan produk perlu dimulai dari pemilihan jenis teh",
            "kind": "berkaitan dengan proses produksi serta kemasan",
            "price": "penting bagi sebagian individu, tetapi arah preferensinya tidak seragam",
            "aroma": "lebih tepat menjadi pembeda tambahan"}

st.set_page_config(page_title="UAS Analisis Conjoint", layout="centered")
st.markdown("""<style>
.stApp,[data-testid='stHeader'],[data-testid='stToolbar']{background:#fff !important}
.stApp,.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp li,.stApp th,.stApp td,.stApp .katex{color:#000 !important}
.stApp table{background:#fff !important;border-collapse:collapse;font-size:14px}
.stApp th,.stApp td{background:#fff !important;border:1px solid #ccc !important;padding:4px 10px}
.gulir{max-height:360px;overflow:auto;margin-bottom:1rem}
.output{background:#fff !important;color:#000 !important;border:1px solid #ccc;padding:10px;overflow:auto;font-size:12px}
[data-testid='stCode'],[data-testid='stCode'] pre{background:#fff !important}
[data-testid='stCode']{border:1px solid #ccc;border-radius:6px}
</style>""", unsafe_allow_html=True)


def koma(x, n=3):
    """Format angka dengan koma desimal dan minus tipografis, untuk teks narasi."""
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def tabel(df, index=True):
    """Pembungkus tampilan: DataFrame -> tabel HTML yang bisa digulir."""
    isi = df.to_html(index=index, border=0, float_format=lambda x: f"{x:.3f}")
    st.markdown(f"<div class='gulir'>{isi}</div>", unsafe_allow_html=True)


def jalankan(kode):
    # Kode yang ditampilkan sama persis dengan kode yang dijalankan
    st.code(kode.strip(), language="python")
    exec(kode, globals())


st.title("Analisis Conjoint of Data Preferensi Konsumen Teh")
st.write(f"**Nama:** {NAMA}  \n**NIM:** {NIM}  \nUAS Analisis Multivariat, Kelas A1")

st.header("1. Teori")
st.subheader("1a. Pengertian Analisis Conjoint")
st.write("""Analisis conjoint adalah teknik multivariat dekompositional untuk memahami bagaimana responden membentuk preferensi terhadap suatu produk atau jasa. Responden mengevaluasi profil yang merupakan kombinasi level dari beberapa atribut, kemudian penilaian total tersebut diuraikan menjadi utilitas parsial (*part-worth*) setiap level (Hair et al., 2019). Dalam penelitian mutakhir, pendekatan ini digunakan untuk mengidentifikasi atribut yang paling penting bagi konsumen serta menjadi dasar segmentasi pasar (Ong et al., 2023), dan dapat diterapkan melalui eksperimen pilihan untuk menemukan kombinasi atribut produk minuman yang paling disukai (Lin et al., 2023).

Model aditif yang mendasarinya adalah:""")
st.latex(r"Y_{rj}=\beta_{0r}+\sum_{a=1}^{A}\sum_{l=1}^{L_a}\beta_{ral}\,x_{jal}+\varepsilon_{rj},\qquad \sum_{l}\beta_{ral}=0")
st.write("""dengan $Y_{rj}$ rating responden $r$ terhadap profil $j$, $x_{jal}$ kode level $l$ atribut $a$, dan $\\beta_{ral}$ utilitas parsialnya.

**Pustaka**

*Jurnal*
- Lin, X., Yang, J., & Chen, Q. (2023). College students’ preferences for milk tea: Results from a choice experiment. *Foods, 12*(7), 1491. https://doi.org/10.3390/foods12071491
- Ong, A. K. S., Prasetyo, Y. T., Esteller, A. J. D., Bruno, J. E., Lagorza, K. C. O., Oli, L. E. T., Chuenyindee, T., Thana, K., Persada, S. F., & Nadlifatin, R. (2023). Consumer preference analysis on the attributes of samgyeopsal Korean cuisine and its market segmentation: Integrating conjoint analysis and K-means clustering. *PLOS ONE, 18*(2), e0281948. https://doi.org/10.1371/journal.pone.0281948

*Buku*
- Hair, J. F., Black, W. C., Babin, B. J., & Anderson, R. E. (2019). *Multivariate data analysis* (8th ed.). Cengage.""")

st.subheader("1b & 1c. Dataset dan tautannya")
st.write("""Dataset yang digunakan adalah tea dari paket R `conjoint` (Bąk & Bartłomowicz), berisi penilaian 100 responden terhadap 13 profil teh. Berkas asli berformat `.rda` dikonversi ke CSV tanpa mengubah nilainya; seluruh analisis dilakukan dengan Python.

- Berkas data: https://github.com/cran/conjoint/blob/master/data/tea.rda
- Halaman paket: https://CRAN.R-project.org/package=conjoint""")

st.caption("Catatan: `tabel()` hanyalah pembungkus untuk menampilkan DataFrame sebagai tabel, dan `st` adalah Streamlit; keduanya dipakai pada seluruh blok kode di bawah.")
jalankan(r'''
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
import streamlit as st

DIR = Path(__file__).parent  # folder aplikasi
ATR = {"price": "Harga", "variety": "Varietas", "kind": "Bentuk", "aroma": "Aroma"}
LEVEL = {"price": ["low", "medium", "high"], "variety": ["black", "green", "red"],
         "kind": ["bags", "granulated", "leafy"], "aroma": ["yes", "no"]}
RUMUS = "rating ~ " + " + ".join(f"C({a}, Sum)" for a in ATR)

profil = pd.read_csv(DIR / "tea_profiles.csv")
rating = pd.read_csv(DIR / "tea_ratings.csv")
st.write("**Head data profil produk (5 baris pertama)**")
tabel(profil.head(), index=False)
st.write("**Head data rating (5 responden pertama)**")
tabel(rating.head(), index=False)
''')

st.subheader("1d. Kesesuaian dataset")
st.write("""**Konteks produk.** Produk yang dikaji adalah teh, barang konsumsi sehari-hari yang dibedakan konsumen melalui harga, jenis teh, bentuk penyajian, dan aroma secara bersamaan.

**Atribut dan level**

| Atribut | Level | Keterangan |
|---|---|---|
| Harga (price) | low, medium, high | Kategori harga rendah, menengah, tinggi |
| Varietas (variety) | black, green, red | Teh hitam, teh hijau, teh merah |
| Bentuk (kind) | bags, granulated, leafy | Teh celup, teh granul, teh daun |
| Aroma (aroma) | yes, no | Beraroma atau tidak beraroma |

**Penyajian data rating.** Sebanyak 100 responden memberikan *rating* 0–10 terhadap 13 profil produk (makin tinggi makin disukai), sehingga terdapat 1.300 penilaian. Data profil berisi kombinasi atribut setiap produk, sedangkan data rating disusun dalam format *wide*: satu baris untuk satu responden dan satu kolom untuk satu profil. Data ini berupa rating, bukan data pilihan.

**Alasan kesesuaian.** (1) Atributnya diskret dengan level yang jelas; (2) responden menilai profil secara utuh sehingga terjadi pertukaran (*trade-off*) antaratribut; (3) setiap responden menilai semua profil sehingga utilitas individual dapat diestimasi; dan (4) 13 profil merupakan rancangan fraksional dari 3×3×3×2 = 54 kombinasi, sehingga beban responden berkurang.""")

st.header("2. Pembersihan dan Persiapan Data")
st.subheader("2a. Missing values dan validitas")
jalankan(r'''
cek = pd.DataFrame({"Pemeriksaan": ["Missing pada profil", "Missing pada rating", "Responden duplikat", "Rating di luar 0–10"],
    "Jumlah": [int(profil.isna().sum().sum()), int(rating.isna().sum().sum()), int(rating.respondent.duplicated().sum()),
               int((~rating.drop(columns="respondent").isin(range(11))).sum().sum())]})
tabel(cek, index=False)
''')
st.write("Tidak ditemukan data hilang, duplikasi responden, maupun nilai di luar skala, sehingga tidak diperlukan imputasi atau penghapusan amatan.")
st.subheader("2b. Tipe data")
jalankan(r'''
def persiapan(profil, rating):
    # Wide -> long: satu baris = satu penilaian responden atas satu profil
    data = rating.melt("respondent", var_name="profile", value_name="rating")
    data["profile"] = data["profile"].str.replace("profil", "").astype(int)
    data = data.merge(profil, on="profile", validate="many_to_one")
    for atribut, level in LEVEL.items():
        data[atribut] = pd.Categorical(data[atribut], categories=level)
    data["rating"] = data["rating"].astype(int)
    return data.sort_values(["respondent", "profile"]).reset_index(drop=True)

data = persiapan(profil, rating)
tabel(data.dtypes.astype(str).rename("tipe").to_frame())
''')
st.write("Atribut ditetapkan sebagai `category`, sedangkan rating bertipe bilangan bulat dan diperlakukan sebagai skala interval.")
st.subheader("2c. Encoding")
st.write("Digunakan effect coding (`C(atribut, Sum)`): jumlah utilitas dalam satu atribut sama dengan nol, sehingga setiap nilai dibaca sebagai penyimpangan dari rata-rata. Level acuan secara komputasi diberi kode −1.")
jalankan(r'''
matriks = smf.ols(RUMUS, data.astype({a: str for a in ATR}))  # effect coding
tabel(pd.DataFrame(matriks.exog, columns=matriks.exog_names).head())
''')
st.subheader("2d. Restrukturisasi data")
st.write(f"Data diubah dari format *wide* (100 × 14) menjadi *long* ({len(data)} baris), lalu digabungkan dengan atribut profil.")
jalankan(r'''
data = persiapan(profil, rating)  # melt + merge, lihat fungsi pada 2b
tabel(data.head(), index=False)
''')
st.subheader("2e. Kode persiapan data")
st.write("Kode persiapan data disisipkan langsung pada bagian 2a sampai 2d.")

st.header("3. Implementasi Analisis Conjoint")
st.subheader("3a. Pemilihan model")
st.write("""Model yang digunakan adalah rating-based conjoint dengan regresi Ordinary Least Squares (OLS). *Conditional logit* tidak dipilih karena mensyaratkan data pilihan diskret dalam *choice set*, sedangkan dataset ini berupa rating. Mengubah rating menjadi pilihan akan memerlukan asumsi tambahan dan menghilangkan informasi.

Estimasi dilakukan pada dua tingkat: agregat (utilitas parsial pasar, dengan *standard error* klaster per responden karena 13 penilaian dari satu orang tidak saling bebas) dan individual (tingkat kepentingan atribut).""")
jalankan(r'''
def part_worth(model):
    # Effect coding: utilitas level terakhir = negatif jumlah level lainnya
    hasil = {}
    for a in ATR:
        level = sorted(LEVEL[a])
        nilai = [model.params[f"C({a}, Sum)[S.{x}]"] for x in level[:-1]]
        hasil[a] = dict(zip(level, nilai + [-sum(nilai)]))
    return hasil

def kepentingan(pw):
    rentang = {a: max(v.values()) - min(v.values()) for a, v in pw.items()}
    return {a: 100 * r / sum(rentang.values()) for a, r in rentang.items()}

def estimasi(data):
    d = data.astype({a: str for a in ATR})
    # Model agregat, standard error klaster per responden
    agregat = smf.ols(RUMUS, d).fit(cov_type="cluster", cov_kwds={"groups": d["respondent"]})
    # Model individual: satu regresi untuk setiap responden
    imp, r2 = [], []
    for _, g in d.groupby("respondent"):
        m = smf.ols(RUMUS, g).fit()
        imp.append(kepentingan(part_worth(m)))
        r2.append(m.rsquared)
    return agregat, pd.DataFrame(imp), np.array(r2)

model, imp_ind, r2 = estimasi(data)
''')
st.write("**Output Python: ringkasan model agregat**")
jalankan(r'''
tabel(pd.DataFrame({"Statistik": ["Jumlah observasi", "R-squared", "Adj. R-squared", "F-statistic", "Prob (F-statistic)",
                                 "Log-likelihood", "AIC", "BIC", "Jenis standard error"],
    "Nilai": [f"{int(model.nobs)}", f"{model.rsquared:.3f}", f"{model.rsquared_adj:.3f}", f"{model.fvalue:.2f}",
              f"{model.f_pvalue:.2e}", f"{model.llf:.1f}", f"{model.aic:.1f}", f"{model.bic:.1f}", "Klaster per responden"]}), index=False)
''')
st.write(f"""Uji bersama signifikan (p < 0,001), tetapi R² agregat hanya {koma(model.rsquared)}. Hal ini mengindikasikan selera antarresponden sangat beragam: median R² model individual mencapai {koma(np.median(r2))}. Perlu dicatat bahwa model individual hanya memiliki 5 derajat bebas galat, sehingga R²-nya cenderung optimistis.""")
st.write("**Output Python: koefisien regresi**")
jalankan(r'''
nama = {"Intercept": "Konstanta"}
for a in ATR:
    for l in LEVEL[a]:
        nama[f"C({a}, Sum)[S.{l}]"] = f"{ATR[a]}: {l}"
ci = model.conf_int()
tabel(pd.DataFrame({"Parameter": [nama[i] for i in model.params.index],
    "Koefisien": [f"{v:.4f}" for v in model.params], "Std. error": [f"{v:.3f}" for v in model.bse],
    "z": [f"{v:.3f}" for v in model.tvalues], "p-value": ["<0.001" if v < 0.001 else f"{v:.3f}" for v in model.pvalues],
    "Batas bawah 95%": [f"{v:.3f}" for v in ci[0]], "Batas atas 95%": [f"{v:.3f}" for v in ci[1]]}), index=False)
''')
st.write("Level yang tidak muncul pada tabel koefisien (level acuan) diperoleh dari negatif jumlah koefisien level lain; hasilnya disajikan pada 3b.")

st.subheader("3b. Utilitas parsial")
jalankan(r'''
pw = part_worth(model)
utilitas = pd.DataFrame([{"Atribut": ATR[a], "Level": l, "Utilitas": pw[a][l]} for a in ATR for l in LEVEL[a]])
tabel(utilitas, index=False)
st.write(f"Konstanta: {model.params['Intercept']:.3f}.")
''')
st.subheader("3c. Tingkat kepentingan relatif")
st.latex(r"I_{ra}=\frac{\max_l\beta_{ral}-\min_l\beta_{ral}}{\sum_a(\max_l\beta_{ral}-\min_l\beta_{ral})}\times100\%,\qquad I_a=\frac{1}{100}\sum_{r=1}^{100}I_{ra}")
jalankan(r'''
imp = imp_ind.mean().sort_values(ascending=False)
imp_agg = pd.Series(kepentingan(pw))
tabel(pd.DataFrame({"Rata-rata individual (%), acuan utama": imp,
                    "Dari utilitas agregat (%), pembanding": imp_agg[imp.index]}).rename(index=ATR))
''')
st.write("""Kedua cara menghasilkan urutan berbeda. Pada cara agregat, preferensi yang berlawanan antarresponden saling meniadakan (terutama pada harga), sehingga kepentingannya tampak kecil. Oleh karena itu, rata-rata kepentingan individual dijadikan dasar kesimpulan, sedangkan utilitas agregat digunakan untuk menentukan arah preferensi level.""")
st.subheader("3d. Kode analisis conjoint")
st.write("Kode analisis disisipkan langsung pada bagian 3a sampai 3c.")

st.header("4. Interpretasi Hasil dan Kesimpulan")
st.subheader("4a. Visualisasi")
jalankan(r'''
fig, axes = plt.subplots(2, 2, figsize=(9, 6.5), sharey=True)
for ax, a in zip(axes.flat, ATR):
    v = [pw[a][l] for l in LEVEL[a]]
    bars = ax.bar(LEVEL[a], v, color=["#1F6F50" if x > 0 else "#B5533C" for x in v])
    ax.bar_label(bars, fmt="%.2f", padding=2)
    ax.axhline(0, color="black", lw=.8); ax.set_title(ATR[a]); ax.set_ylim(-1.15, 1.05)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Utilitas parsial"); fig.tight_layout(); st.pyplot(fig)
fig, ax = plt.subplots(figsize=(8, 3.5))
bars = ax.barh([ATR[a] for a in imp.index][::-1], imp.values[::-1], color="#1F6F50")
ax.bar_label(bars, fmt="%.1f%%", padding=3); ax.set_xlim(0, 40)
ax.set_title("Tingkat kepentingan relatif (rata-rata individual)")
ax.spines[["top", "right"]].set_visible(False); st.pyplot(fig)
''')
st.subheader("4b. Interpretasi utilitas parsial")
jalankan(r'''
makna = {"price": "Harga rendah sedikit lebih disukai, tetapi efeknya lemah dan tidak monoton",
         "variety": "Teh hitam merupakan pilihan utama pasar",
         "kind": "Teh daun diminati, teh granul cenderung dihindari",
         "aroma": "Teh beraroma menambah daya tarik"}
baris = []
for a in ATR:
    suka, tidak = max(pw[a], key=pw[a].get), min(pw[a], key=pw[a].get)
    baris.append({"Atribut": ATR[a], "Paling disukai": f"{suka} ({pw[a][suka]:.3f})",
                  "Paling tidak disukai": f"{tidak} ({pw[a][tidak]:.3f})", "Makna praktis": makna[a]})
tabel(pd.DataFrame(baris), index=False)
''')
st.write("Selisih harga *medium* dan *high* sangat kecil, sehingga tidak dapat disimpulkan bahwa konsumen lebih menyukai harga tinggi daripada harga menengah. Signifikansi tiap koefisien dapat diperiksa pada output 3a.")
st.subheader("4c. Interpretasi tingkat kepentingan")
jalankan(r'''
urut = " > ".join(f"{ATR[a]} ({v:.1f}%)" for a, v in imp.items())
st.write(f"**Urutan:** {urut}.")
dom = imp_ind.idxmax(axis=1).value_counts().rename(index=ATR)
st.write("**Atribut dominan tiap responden (jumlah orang):**")
tabel(dom.rename("responden").to_frame())
''')
st.write(" ".join(f"{ATR[a]} {RANK[i]}: {KOMENTAR[a]}." for i, a in enumerate(imp.index)))
st.subheader("4d. Profil produk ideal")
jalankan(r'''
ideal = {a: max(pw[a], key=pw[a].get) for a in ATR}
skor = model.params["Intercept"] + sum(pw[a][l] for a, l in ideal.items())
st.write("**Profil ideal:** " + ", ".join(f"{ATR[a]} = {l}" for a, l in ideal.items()) + f". Prediksi rating: {skor:.2f} dari 10.")
aktual = data.groupby("profile").rating.mean()
pred = profil.assign(prediksi=model.predict(profil), aktual=profil["profile"].map(aktual))
tabel(pred.sort_values("aktual", ascending=False), index=False)
top = pred.loc[pred.aktual.idxmax()]
''')
st.write(f"""Profil ideal tersebut tidak termasuk dalam 13 profil yang diuji, sehingga skornya merupakan ekstrapolasi model aditif. Di antara profil yang diuji, rata-rata aktual tertinggi adalah profil {int(top.profile)} ({top['price']}, {top['variety']}, {top['kind']}, aroma {top['aroma']}) sebesar {top.aktual:.2f}, lebih tinggi daripada prediksi modelnya ({top.prediksi:.2f}). Kemungkinan terdapat interaksi antaratribut yang tidak ditangkap model. Karena itu, profil ideal sebaiknya diuji pasar berdampingan dengan profil {int(top.profile)}.""")

# ---- Nilai-nilai yang dipakai pada teks rekomendasi dan kesimpulan (semua dari output di atas) ----
p_harga = model.pvalues["C(price, Sum)[S.low]"]
sig_harga = "signifikan" if p_harga < 0.05 else "belum signifikan"
u_harga = pw["price"]["low"]
lab = lambda a, l: LABEL[a][l]
terbaik = {a: max(pw[a], key=pw[a].get) for a in ("variety", "kind", "aroma")}
terburuk = {a: min(pw[a], key=pw[a].get) for a in ("variety", "kind", "aroma")}
urut_terbaik = sorted(terbaik, key=lambda a: -pw[a][terbaik[a]])
kombinasi_utama = f"{lab('variety', terbaik['variety'])}, {lab('kind', terbaik['kind'])}, dan {lab('aroma', terbaik['aroma'])}"
rincian_utilitas = ", ".join(f"{lab(a, terbaik[a])} ({koma(pw[a][terbaik[a]])})" for a in urut_terbaik)
profil_top = f"{lab('variety', top['variety'])}, {lab('kind', top['kind'])}, {lab('aroma', top['aroma'])}, {lab('price', top['price'])}"
dua_terburuk = sorted(((pw[a][terburuk[a]], a) for a in ("variety", "kind")))
nama_terburuk = [lab(a, terburuk[a]) for _, a in dua_terburuk]
rincian_terburuk = " dan ".join(f"{lab(a, terburuk[a])} ({koma(u)})" for u, a in dua_terburuk)
sebaran_dominan = ", ".join(f"{n} orang paling mengutamakan {k.lower()}" for k, n in dom.items())
urut_imp = [f"{ATR[a].lower()} ({koma(v, 1)}%)" for a, v in imp.items()]

st.subheader("4e. Rekomendasi strategis")
st.markdown(f"""
**1. Jadikan {kombinasi_utama} sebagai kandidat produk utama.**

Ketiga karakteristik ini memiliki nilai utilitas tertinggi pada atributnya masing-masing, yaitu {rincian_utilitas}. Artinya, konsumen secara umum cenderung memberikan penilaian lebih tinggi pada produk dengan karakteristik tersebut. Perusahaan dapat memulai pengembangan produk dari kombinasi ini.

**2. Uji produk utama bersama profil {int(top.profile)}.**

Di antara 13 profil yang dinilai, profil {int(top.profile)} ({profil_top}) memperoleh rata-rata rating tertinggi ({koma(top.aktual, 2)}), sedangkan model memprediksi {koma(top.prediksi, 2)}. Oleh karena itu, kombinasi pada rekomendasi 1 dan profil {int(top.profile)} sebaiknya diuji langsung kepada konsumen sebelum perusahaan menentukan pilihan akhir.

**3. Kurangi prioritas pada {" dan ".join(nama_terburuk)}.**

{rincian_terburuk[0].upper() + rincian_terburuk[1:]} memiliki nilai utilitas paling rendah pada atributnya. Hal ini menunjukkan bahwa kedua pilihan tersebut cenderung menurunkan minat konsumen. Perusahaan disarankan tidak menempatkannya sebagai produk andalan, meskipun masih dapat dipertimbangkan untuk segmen tertentu yang menyukainya.

**4. Jangan mengandalkan harga murah sebagai satu-satunya strategi.**

Harga rendah hanya memiliki utilitas sebesar {koma(u_harga)} dan {sig_harga} pada taraf 5% (p = {koma(p_harga)}). Namun, tingkat kepentingan harga secara individual cukup besar ({koma(imp['price'], 1)}%), yang berarti setiap konsumen menanggapi harga secara berbeda. Dengan demikian, penetapan harga perlu diuji terlebih dahulu dan disesuaikan dengan kelompok konsumen yang dituju.

**5. Lakukan segmentasi pasar berdasarkan atribut yang paling diutamakan konsumen.**

Dari 100 responden, {sebaran_dominan}. Karena prioritas konsumen tidak sama, pesan pemasaran sebaiknya dibedakan. Sebagai contoh, konsumen yang mengutamakan varietas dapat ditawari keunggulan jenis tehnya, sedangkan konsumen yang peka terhadap harga dapat ditawari paket yang lebih ekonomis.
""")

st.subheader("Kesimpulan")
kalimat_harga = (f"Pada atribut harga, pengaruh setiap level relatif lemah dan {sig_harga} pada taraf 5%, sehingga harga murah belum tentu membuat suatu produk lebih dipilih."
                 if p_harga >= 0.05 else
                 f"Pada atribut harga, level harga rendah berpengaruh signifikan pada taraf 5%, sehingga harga tetap perlu dipertimbangkan sebagai pembeda produk.")
disukai = ", ".join([lab("variety", terbaik["variety"]), lab("kind", terbaik["kind"]), lab("aroma", terbaik["aroma"]), lab("price", ideal["price"])])
kurang = ", ".join([lab("variety", terburuk["variety"]), lab("kind", terburuk["kind"]), lab("aroma", terburuk["aroma"])])
kombinasi_ideal = f"{lab('variety', ideal['variety'])} {lab('kind', ideal['kind'])} {lab('aroma', ideal['aroma'])} dengan {lab('price', ideal['price'])}"
st.write(f"""Analisis conjoint terhadap 1.300 penilaian dari 100 responden menunjukkan bahwa preferensi terhadap teh dipengaruhi oleh varietas, bentuk, harga, dan aroma. Berdasarkan rata-rata tingkat kepentingan individual, {urut_imp[0].split(' (')[0]} merupakan atribut yang paling berpengaruh ({urut_imp[0].split(' (')[1][:-1]}), diikuti {urut_imp[1]}, {urut_imp[2]}, dan {urut_imp[3]}. Hasil ini menunjukkan bahwa {ATR[imp.index[0]].lower()} menjadi pertimbangan utama ketika konsumen menilai suatu produk.

Dilihat dari utilitas setiap level, konsumen secara umum lebih menyukai {disukai}. Sebaliknya, {kurang} cenderung kurang diminati. {kalimat_harga}

Kombinasi yang diperkirakan paling disukai adalah {kombinasi_ideal}, dengan prediksi rating {koma(skor, 2)} dari skala 10. Namun, kombinasi tersebut tidak termasuk dalam profil yang dinilai responden, sehingga masih perlu diuji secara langsung.

Hasil penelitian ini perlu ditafsirkan secara hati-hati. Nilai R-squared model agregat hanya {koma(model.rsquared)}, yang menunjukkan bahwa model gabungan baru menjelaskan sebagian kecil keragaman penilaian. Selain itu, selera antarresponden cukup beragam dan data yang digunakan belum tentu mewakili pasar tertentu. Oleh karena itu, perusahaan disarankan melakukan uji pasar dan segmentasi konsumen sebelum menetapkan strategi produk.""")
