# Jalankan: streamlit run app.py
import io
import json
import re
import textwrap
import urllib.request
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analisis Santunan Jawa Timur 2025",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Tampilan ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
:root { --ink:#23304e; --muted:#60708a; }
 .stApp {
    background: radial-gradient(ellipse at 5% 8%, #e9dcff 0%, transparent 44%),
                radial-gradient(ellipse at 94% 14%, #d9f5ef 0%, transparent 42%),
                linear-gradient(145deg,#f0e7ff 0%,#e8f3fc 48%,#ffe7ed 100%);
    color:#23304e;
}
[data-testid="stHeader"] { background:rgba(238,227,255,.88); }
[data-testid="stMainBlockContainer"], .block-container { max-width:1700px; padding-top:2rem; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:linear-gradient(160deg,#e5d8ff 0%,#dff5ed 67%,#f7e4f1 100%); border-right:1px solid #d4c7ed; }
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label { color:#30365d; }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p { color:#52617b; }
.hero { border-radius:23px; background:linear-gradient(115deg,#d7c6fc 0%,#cbe7ff 52%,#d8f5e9 100%); color:#302752;
        padding:29px 32px; margin-bottom:22px; box-shadow:0 12px 28px #48378d26; }
.hero .eyebrow { font-size:12px; letter-spacing:.14em; text-transform:uppercase; font-weight:650; color:#594387; margin-bottom:8px; }
.hero h1 { font-size:clamp(25px,3vw,41px); line-height:1.15; color:#302752; margin:0 0 9px; padding:0; letter-spacing:-.035em; }
.hero p,[data-testid="stMain"] [data-testid="stMarkdownContainer"] .hero p { font-size:15px; color:#50466f; margin:0; }
.kpi { background:linear-gradient(140deg,var(--tint),#fff 90%); border:1px solid #dce2f3; border-radius:18px;
       padding:17px 18px 15px; min-height:127px; border-top:4px solid var(--accent); box-shadow:0 5px 16px #38456f0d;
       transition:transform .18s,box-shadow .18s; }
.kpi:hover { transform:translateY(-4px); box-shadow:0 10px 24px #38456f25; }
.kpi .klabel { color:#52617b; font-size:13px; font-weight:650; }
.kpi .kvalue { color:var(--accent); font-size:clamp(27px,3vw,36px); font-weight:750; line-height:1.25; letter-spacing:-.04em; margin:5px 0; }
.kpi .kdetail { font-size:12px; color:#60708a; }
[data-testid="stVerticalBlockBorderWrapper"] > div { background:white; border-radius:16px; }
[data-testid="stVerticalBlockBorderWrapper"] { box-shadow:0 4px 16px #4a48700b; border-radius:16px; }
/* Menu utama: target role ARIA dan BaseWeb agar kompatibel lintas versi Streamlit. */
:is(.stTabs, [data-testid="stTabs"]) :is([role="tablist"], [data-baseweb="tab-list"]) {
    gap:9px !important;
    background:#f6f0ff !important;
    padding:10px !important;
    border-radius:16px !important;
    border:1px solid #ded0f4 !important;
    box-shadow:0 4px 15px #7e66aa18 !important;
}
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"]) {
    font-size:17px !important;
    font-weight:700 !important;
    line-height:1.4 !important;
    color:#544b72 !important;
    padding:12px 18px !important;
    min-height:50px !important;
    border:1px solid transparent !important;
    border-radius:11px !important;
    background:transparent !important;
    transition:background .18s ease, box-shadow .18s ease, color .18s ease;
}
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"]) * {
    font-size:17px !important;
    font-weight:700 !important;
    color:inherit !important;
    line-height:1.4 !important;
}
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"]):hover {
    background:#e9ddff !important;
    color:#513489 !important;
}
/* Tab aktif: teks ekstra tebal, warna kontras, dan latar pastel yang jelas. */
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"])[aria-selected="true"] {
    background:linear-gradient(120deg,#d4bdfd,#e9dfff) !important;
    color:#39206d !important;
    font-size:18px !important;
    font-weight:900 !important;
    border:1px solid #9b77df !important;
    box-shadow:0 4px 10px #7650bc35, inset 0 -3px 0 #8052cc !important;
}
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"])[aria-selected="true"] * {
    color:#39206d !important;
    font-size:18px !important;
    font-weight:900 !important;
}
:is(.stTabs, [data-testid="stTabs"]) :is([role="tab"], [data-baseweb="tab"]):focus-visible {
    outline:2px solid #7951c5 !important;
    outline-offset:2px !important;
}
:is(.stTabs, [data-testid="stTabs"]) [data-baseweb="tab-highlight"] {
    background:#8052cc !important;
    height:3px !important;
    border-radius:3px !important;
}
.periode-aktif { padding:11px 15px; border:1px solid #d5c7ef; border-radius:12px;
    background:linear-gradient(110deg,#f2eaff,#e4f6f1);
    color:#3c365d; font-size:14px; font-weight:600; margin:12px 0 6px; }
h2,h3 { letter-spacing:-.025em; }
[data-testid="stMarkdownContainer"] h3 { color:#373065; font-size:20px; }
</style>
""", unsafe_allow_html=True)

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_LENGKAP = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
HARI = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
WARNA = {"LL": "#0e9d9a", "MD": "#e35b75", "LAINNYA": "#8b72d8"}
PALET = ["#7254d9", "#22b8ae", "#f39358", "#e7689a", "#4e9ce3", "#d6b247", "#788bd8"]
PALET_SIFAT = ["#7455d8","#f5a05d","#42b6b2","#e974a0"]
PALET_33 = ["#246a9b","#59b5d5","#f3b050","#7c6cdd","#de729b"]
PALET_34 = ["#14a89b","#f48f62","#a070db"]
STATUS = ["1 - TERJAMIN", "2 - TIDAK TERJAMIN"]
WARNA_STATUS = ["#149c88", "#e25a7b"]
KATEGORI = ["LL", "MD", "LAINNYA"]
GEO_URL = "https://raw.githubusercontent.com/eppofahmi/geojson-indonesia/master/kota/all_kabkota_ind.geojson"

# ─── Pengolahan data (mempertahankan definisi pada kode asal) ─────────────────
KOTA_ADA = ["KEDIRI","BLITAR","MALANG","PROBOLINGGO","PASURUAN","MOJOKERTO","MADIUN","SURABAYA","BATU"]
KAB_ADA = ["PACITAN","PONOROGO","TRENGGALEK","TULUNGAGUNG","BLITAR","KEDIRI","MALANG","LUMAJANG","JEMBER",
           "BANYUWANGI","BONDOWOSO","SITUBONDO","PROBOLINGGO","PASURUAN","SIDOARJO","MOJOKERTO","JOMBANG",
           "NGANJUK","MADIUN","MAGETAN","NGAWI","BOJONEGORO","TUBAN","LAMONGAN","GRESIK","BANGKALAN",
           "SAMPANG","PAMEKASAN","SUMENEP"]
NAMA = "|".join(sorted(set(KOTA_ADA + KAB_ADA), key=len, reverse=True))

def wilayah(nama, awalan):
    if nama in ("SURABAYA", "BATU"):
        return "KOTA " + nama
    return ("KOTA " if awalan == "KOTA" and nama in KOTA_ADA else "KAB ") + nama

def ambil_kabupaten(alamat):
    a = str(alamat).upper()
    m = re.findall(rf"\b(KABUPATEN|KAB|KOTA)\b[\s.]*({NAMA})\b", a)
    if m:
        return wilayah(m[-1][1], m[-1][0])
    if re.search(r"\b(KABUPATEN|KAB\.)\s*[A-Z]{3,}", a):
        return "LUAR JATIM"
    m = re.findall(rf"\b({NAMA})\b", a[-30:])
    return wilayah(m[-1], "") if m else "TIDAK DIKETAHUI"

def kab_polres(s):
    s = str(s).upper()
    if not re.match(r"05\d", s) or "POLRES" not in s:
        return None
    n = s.split(" - ", 1)[-1].replace("POLRES ", "").strip()
    if n in ("KOTA BESAR SURABAYA", "PELABUHAN TANJUNG PERAK"):
        return "KOTA SURABAYA"
    if n == "BATU":
        return "KOTA BATU"
    if n.endswith(" KOTA"):
        hasil = "KOTA " + n[:-5]
    elif n.startswith("KOTA "):
        hasil = n
    else:
        hasil = "KAB " + n
    return hasil

def kab_rs(s):
    s = str(s).upper()
    if re.search(r"PUSKESMAS DI|KLINIK|DR PRAKTEK", s):
        return None
    for kunci, hasil in {"DARMAYU MADIUN":"KOTA MADIUN", "RSUD MANTINGAN":"KAB NGAWI",
                        "HERMINA KOTA MADIUN":"KOTA MADIUN"}.items():
        if kunci in s:
            return hasil
    m = re.findall(r"(KABUPATEN|KAB\.?|KOTA)\s+([A-Z]+)\s*$", s)
    if not m:
        return None
    awalan, nama = m[-1]
    ada = KOTA_ADA if awalan == "KOTA" else KAB_ADA
    return ("KOTA " if awalan == "KOTA" else "KAB ") + nama if nama in ada else None

def tanggal(s, format_utama):
    hasil = pd.to_datetime(s, format=format_utama, errors="coerce")
    belum = hasil.isna() & s.ne("")
    # Excel kadang menyimpan tanggal sebagai datetime, bukan teks dd/mm/yyyy.
    for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"]:
        if belum.any():
            hasil.loc[belum] = pd.to_datetime(s.loc[belum], format=fmt, errors="coerce")
            belum = hasil.isna() & s.ne("")
    return hasil

@st.cache_data(show_spinner="Membaca dan membersihkan data...")
def olah(isi, ekstensi):
    engine = "openpyxl" if ekstensi.lower().endswith(".xlsx") else "xlrd"
    raw = pd.read_excel(io.BytesIO(isi), engine=engine, dtype=str).fillna("")
    raw.columns = raw.columns.astype(str).str.strip().str.upper()
    wajib = ["ID_KORBAN_KECELAKAAN", "TGL_KEJADIAN", "TGL_PENGAJUAN", "CIDERA",
             "ALAMAT_KRB", "INSTANSI", "RUMAH_SAKIT_RAWAT", "SIFAT_LAKA", "JAMINAN"]
    hilang = [k for k in wajib if k not in raw]
    if hilang:
        raise ValueError("Kolom Excel yang belum tersedia: " + ", ".join(hilang))
    for k in raw:
        raw[k] = raw[k].astype(str).str.strip()
    kolom_status_hilang = [c for c in ["KESIMPULAN"] if c not in raw]
    for c in ["KESIMPULAN"]:
        if c not in raw:
            raw[c] = ""
    # ID kosong tidak dapat dideduplikasi dengan andal; dikeluarkan dari perhitungan korban unik.
    kode, _ = pd.factorize(raw["ID_KORBAN_KECELAKAAN"].replace("", pd.NA))
    raw["NO_KORBAN"] = pd.Series(kode + 1, index=raw.index).replace(0, pd.NA).astype("Int64")
    for k in ["TGL_PENGAJUAN", "TGL_PENYELESAIAN", "TGL_KEJADIAN", "TGL_MD"]:
        if k in raw:
            raw[k] = tanggal(raw[k], "%d/%m/%Y" if k == "TGL_MD" else "%d/%m/%Y %H:%M")
    kode_cidera = raw["CIDERA"].str.split(" - ").str[0].str.strip()
    raw["KATEGORI"] = kode_cidera.map({"01":"MD", "02":"LL"}).fillna("LAINNYA")
    raw["KAB_KORBAN"] = raw["ALAMAT_KRB"].map(ambil_kabupaten)
    raw["KAB_KEJADIAN"] = raw["INSTANSI"].map(kab_polres)
    # Nama fasilitas dan kode loket diperlukan oleh visualisasi tambahan.
    raw["RUMAH_SAKIT_RAWAT"] = raw["RUMAH_SAKIT_RAWAT"].str.upper().str.replace(r"\s+", " ", regex=True)
    raw["RUMAH_SAKIT_RAWAT"] = raw["RUMAH_SAKIT_RAWAT"].replace(
        ["","-","0","NAN","TIDAK ADA","TIDAK DIKETAHUI"], pd.NA)
    if "DIAJUKAN_DI" not in raw:
        raw["DIAJUKAN_DI"] = ""
    raw["DIAJUKAN_DI"] = raw["DIAJUKAN_DI"].replace(["","-","NAN"],pd.NA)
    hasil_rs = raw["RUMAH_SAKIT_RAWAT"].map(kab_rs)
    if "KAB_RS" in raw:
        tersedia = raw["KAB_RS"].replace("",pd.NA).map(
            lambda x: normal_peta(x) if pd.notna(x) else None)
        hasil_rs = tersedia.combine_first(hasil_rs)
    raw["KAB_RS"] = hasil_rs
    # Koordinat hanya diambil dari kolom rumah sakit yang eksplisit.
    for tujuan, kandidat in [("LAT_RS",["LAT_RS","LATITUDE_RS","LAT_RUMAH_SAKIT"]),
                              ("LON_RS",["LON_RS","LONGITUDE_RS","LONG_RUMAH_SAKIT"])]:
        sumber = next((x for x in kandidat if x in raw),None)
        raw[tujuan] = pd.to_numeric(raw[sumber].str.replace(",",".",regex=False),errors="coerce") if sumber else np.nan
    # Allowlist: menyimpan hanya variabel yang memang diperlukan; data pribadi tidak ditampilkan.
    simpan = ["NO_KORBAN", "KATEGORI", "TGL_PENGAJUAN", "TGL_KEJADIAN", "KAB_KORBAN",
              "KAB_KEJADIAN", "KAB_RS", "INSTANSI", "SIFAT_LAKA", "JAMINAN",
              "RUMAH_SAKIT_RAWAT", "DIAJUKAN_DI", "LAT_RS", "LON_RS", "KESIMPULAN"]
    df = raw[simpan].copy()
    urut = df.dropna(subset=["NO_KORBAN"]).sort_values("TGL_PENGAJUAN")
    korban = urut.groupby("NO_KORBAN").first()
    korban["KATEGORI"] = urut.groupby("NO_KORBAN")["KATEGORI"].agg(
        lambda s: "MD" if "MD" in set(s) else ("LL" if "LL" in set(s) else "LAINNYA"))
    k25 = korban[korban["TGL_KEJADIAN"].dt.year.eq(2025)].copy()
    audit = {"id_kosong": int(df["NO_KORBAN"].isna().sum()),
             "tgl_tidak_valid": int(df["TGL_KEJADIAN"].isna().sum()), "kolom_status_hilang": kolom_status_hilang}
    return df, k25, audit

def normal_peta(nama):
    nama = str(nama).upper().strip()
    nama = re.sub(r"^KABUPATEN\s+|^KAB\.?\s+", "KAB ", nama)
    if nama.startswith(("KAB ", "KOTA ")):
        return nama
    return wilayah(nama, "")

@st.cache_data(show_spinner="Memuat batas administrasi Jawa Timur...")
def muat_peta(isi=None):
    if isi is not None:
        geo = json.loads(isi.decode("utf-8-sig"))
    elif Path("jatim.geojson").exists():
        geo = json.loads(Path("jatim.geojson").read_text(encoding="utf-8-sig"))
    else:
        with urllib.request.urlopen(GEO_URL, timeout=20) as f:
            geo = json.load(f)
    hasil = []
    valid = set(["KAB " + n for n in KAB_ADA] + ["KOTA " + n for n in KOTA_ADA])
    for fitur in geo["features"]:
        p, g = fitur.get("properties", {}), fitur.get("geometry", {})
        if p.get("province_id") is not None and str(p["province_id"]) != "35":
            continue
        nama = normal_peta(p.get("name", ""))
        if nama not in valid or not g or g.get("type") not in ("Polygon","MultiPolygon"):
            continue
        hasil.append({"type":"Feature", "geometry":g, "properties":{"wilayah":nama}})
    if not hasil:
        raise ValueError("Tidak ditemukan batas kabupaten/kota Jawa Timur. Gunakan GeoJSON dengan properti name.")
    return hasil

# ─── Demo sintetis (bukan data asli) ────────────────────────────────────────
def data_demo():
    rng = np.random.default_rng(2025)
    n = 2400
    wilayah_demo = ["KOTA SURABAYA","KAB SIDOARJO","KAB GRESIK","KAB MALANG","KAB JEMBER",
                    "KAB LAMONGAN","KAB MOJOKERTO","KAB KEDIRI","KAB BANYUWANGI","KAB TUBAN",
                    "KOTA MALANG","KAB BANGKALAN","KAB LUMAJANG","KAB NGAWI"]
    bobot = np.arange(len(wilayah_demo), 0, -1)**1.1
    tanggal_demo = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 273*24, n), unit="h")
    k = pd.DataFrame({"NO_KORBAN":np.arange(1,n+1), "TGL_KEJADIAN":tanggal_demo,
                      "KATEGORI":rng.choice(KATEGORI, n, p=[.82,.16,.02]),
                      "KAB_KEJADIAN":rng.choice(wilayah_demo, n, p=bobot/bobot.sum())})
    k["KAB_KORBAN"] = rng.choice(wilayah_demo,n,p=bobot/bobot.sum())
    k["KAB_RS"] = rng.choice(wilayah_demo,n,p=bobot/bobot.sum())
    # Nama ini sengaja fiktif; demo tidak menyatakan lokasi/jumlah RS nyata.
    k["RUMAH_SAKIT_RAWAT"] = k["KAB_RS"].map(lambda x:"RS DEMO "+x)
    k["LAT_RS"] = np.nan
    k["LON_RS"] = np.nan
    kelompok = {w:f"DEMO {i//2+1:02d}" for i,w in enumerate(wilayah_demo)}
    k["DIAJUKAN_DI"] = k["KAB_KEJADIAN"].map(kelompok)
    acak = rng.random(n)<.25
    k.loc[acak,"DIAJUKAN_DI"] = rng.choice(sorted(set(kelompok.values())),size=int(acak.sum()))
    k["INSTANSI"] = "POLRES " + k["KAB_KEJADIAN"].str.replace("KAB ", "", regex=False)
    k["SIFAT_LAKA"] = rng.choice(["Kecelakaan ganda","Kecelakaan tunggal"],n,p=[.75,.25])
    k["KESIMPULAN"] = rng.choice(STATUS,n,p=[.84,.16])
    k["JAMINAN"] = rng.choice(["111","112","121","131","141","211","212","213"],n,
                              p=[.08,.13,.02,.02,.01,.70,.02,.02])
    df = pd.concat([k, k.sample(220,random_state=5)],ignore_index=True)
    return df, k.set_index("NO_KORBAN"), {"id_kosong":0,"tgl_tidak_valid":0}

# ─── Grafik Altair: tooltip, hover, dan fokus ────────────────────────────────
def ribuan(n):
    return f"{int(n):,}".replace(",", ".")

def persentase(n, total):
    return f"{100*n/total:.1f}%".replace(".", ",") if total else "0,0%"

def hover(nama, fields):
    return alt.selection_point(name=nama, fields=fields, on="pointerover",
                               clear="pointerout", empty=True, toggle=False)

def style(chart):
    return (chart.configure_view(stroke=None)
            .configure(background="#ffffff", font="Arial")
            .configure_axis(labelColor="#53697d", titleColor="#53697d", labelFontSize=12,
                            titleFontSize=13, domain=False, tickColor="#dce5ee",
                            gridColor="#e9eff5", gridDash=[3,3])
            .configure_legend(labelColor="#53697d", titleColor="#53697d", labelFontSize=13,
                              titleFontSize=13, symbolSize=120))

def tampil(chart, key):
    st.altair_chart(style(chart), use_container_width=True, theme=None, key=key)

def warna_kategori(kategori=KATEGORI, legend=True):
    return alt.Color("Kategori:N", scale=alt.Scale(domain=kategori, range=[WARNA[x] for x in kategori]),
                     legend=alt.Legend(title=None, orient="top") if legend else None)

def tren_bulan(k, bulan_dipilih, kategori=KATEGORI):
    index = pd.MultiIndex.from_product([bulan_dipilih, kategori], names=["Nomor","Kategori"])
    d = (k.assign(Nomor=k["TGL_KEJADIAN"].dt.month)
         .groupby(["Nomor","KATEGORI"]).size().reindex(index,fill_value=0).rename("Jumlah").reset_index())
    d["Bulan"] = d["Nomor"].map(dict(enumerate(BULAN,1)))
    d["Angka"] = d["Jumlah"].map(ribuan)
    s = hover("fokus_tren", ["Kategori"])
    base = alt.Chart(d).encode(
        x=alt.X("Bulan:O", sort=[BULAN[b-1] for b in bulan_dipilih], title=None, axis=alt.Axis(labelAngle=0,grid=False)),
        y=alt.Y("Jumlah:Q", title="Korban", scale=alt.Scale(zero=True)),
        color=warna_kategori(kategori),
        opacity=alt.condition(s, alt.value(1), alt.value(.20)),
    )
    line = base.mark_line(strokeWidth=3)
    points = base.mark_circle(size=85, stroke="white",strokeWidth=1.5,cursor="pointer").encode(
        tooltip=[alt.Tooltip("Bulan:N", title="Bulan"), alt.Tooltip("Kategori:N"),
                 alt.Tooltip("Angka:N", title="Jumlah korban")]
    ).add_params(s)
    return (line + points).properties(height=295)

def tren_jam(k, kategori=KATEGORI):
    index = pd.MultiIndex.from_product([range(24), kategori],names=["Jam_ke","Kategori"])
    d = (k.assign(Jam_ke=k["TGL_KEJADIAN"].dt.hour)
         .groupby(["Jam_ke","KATEGORI"]).size().reindex(index,fill_value=0).rename("Jumlah").reset_index())
    d["Jam"] = d["Jam_ke"].map(lambda x:f"{int(x):02d}:00")
    d["Angka"] = d["Jumlah"].map(ribuan)
    d["Urutan"] = d["Kategori"].map(dict(zip(KATEGORI,range(3))))
    s = hover("fokus_jam", ["Jam","Kategori"])
    return (alt.Chart(d).mark_bar(cursor="pointer", size=13)
            .encode(x=alt.X("Jam:O", title="Jam kejadian", sort=d["Jam"].unique().tolist(),
                            axis=alt.Axis(labelAngle=-55,grid=False)),
                    y=alt.Y("Jumlah:Q",title="Korban",stack="zero"),
                    color=warna_kategori(kategori), order=alt.Order("Urutan:Q"),
                    opacity=alt.condition(s,alt.value(1),alt.value(.18)),
                    tooltip=[alt.Tooltip("Jam:N"),alt.Tooltip("Kategori:N"),alt.Tooltip("Angka:N",title="Jumlah korban")])
            .add_params(s).properties(height=280))

def tren_hari(k):
    jumlah = k["TGL_KEJADIAN"].dt.dayofweek.value_counts().reindex(range(7),fill_value=0)
    d = pd.DataFrame({"Hari":HARI,"Jumlah":jumlah.to_numpy()})
    d["Angka"] = d["Jumlah"].map(ribuan)
    d["Status"] = np.where(d["Jumlah"].eq(d["Jumlah"].max()),"Terbanyak","Hari lainnya")
    d["Persentase"] = d["Jumlah"].map(lambda x:persentase(x,d["Jumlah"].sum()))
    sel = hover("fokus_hari",["Hari"])
    base=alt.Chart(d).encode(x=alt.X("Hari:O",sort=HARI,title=None,axis=alt.Axis(labelAngle=0)),
                        y=alt.Y("Jumlah:Q",title="Korban",scale=alt.Scale(domain=[0,max(1,d["Jumlah"].max()*1.18)])),
                        opacity=alt.condition(sel,alt.value(1),alt.value(.20)))
    bars=base.mark_bar(cornerRadiusEnd=6,cursor="pointer").encode(
        color=alt.Color("Status:N",scale=alt.Scale(domain=["Terbanyak","Hari lainnya"],range=["#e35b75","#7254d9"]),
                        legend=alt.Legend(title=None,orient="top")),
        tooltip=[alt.Tooltip("Hari:N"),alt.Tooltip("Angka:N",title="Jumlah korban"),alt.Tooltip("Persentase:N")]
    ).add_params(sel)
    teks=base.mark_text(dy=-9,fontSize=12,fontWeight=600,color="#142740").encode(text="Angka:N")
    return (bars+teks).properties(height=280), d


def donut(series, nama_param, unit="Berkas", palet=PALET):
    d = series[series > 0].rename("Jumlah").rename_axis("Kategori").reset_index()
    if d.empty:
        return None
    d["Kategori"] = d["Kategori"].astype(str).replace("", "Tidak terisi")
    total = int(d["Jumlah"].sum())
    d["Persentase"] = d["Jumlah"].map(lambda n:persentase(n,total))
    d["Angka"] = d["Jumlah"].map(ribuan)
    d["Urutan"] = range(len(d))
    sel = hover(nama_param, ["Kategori"])
    domain = d["Kategori"].tolist()
    colors = [palet[i%len(palet)] for i in range(len(domain))]
    arc = alt.Chart(d).mark_arc(innerRadius=64,outerRadius=103,cornerRadius=5,stroke="white",strokeWidth=2,cursor="pointer").encode(
        theta=alt.Theta("Jumlah:Q",stack=True),
        color=alt.Color("Kategori:N",scale=alt.Scale(domain=domain,range=colors),
                        legend=alt.Legend(title=None,orient="bottom",columns=1,labelLimit=300)),
        order=alt.Order("Urutan:Q"),opacity=alt.condition(sel,alt.value(1),alt.value(.18)),
        tooltip=[alt.Tooltip("Kategori:N"),alt.Tooltip("Angka:N",title=unit),alt.Tooltip("Persentase:N")]
    ).add_params(sel)
    angka = alt.Chart(pd.DataFrame({"teks":[ribuan(total)]})).mark_text(fontSize=28,fontWeight=700,color="#373065",dy=-7).encode(text="teks:N")
    label = alt.Chart(pd.DataFrame({"teks":[unit.lower()]})).mark_text(fontSize=12,color="#66788b",dy=15).encode(text="teks:N")
    return (arc+angka+label).properties(height=235)

def kartu_donut(title, series, key, unit="Berkas", catatan="", palet=PALET):
    with st.container(border=True):
        st.markdown("### " + title)
        if catatan:
            st.caption(catatan)
        chart = donut(series,"fokus_"+key,unit,palet)
        if chart is None:
            st.info("Tidak ada data untuk kategori ini.")
        else:
            tampil(chart,key)
            with st.expander("Lihat angka"):
                d = series[series>0].rename("Jumlah").rename_axis("Kategori").reset_index()
                d["Persentase"]=d["Jumlah"].map(lambda n:persentase(n,series.sum()))
                st.dataframe(d,hide_index=True,use_container_width=True)

# ─── KESIMPULAN: status jaminan ─────────────────────────────────────────
def klasifikasi_status(series, sumber):
    teks = series.fillna("").astype(str).str.upper().str.strip().str.replace(r"\s+"," ",regex=True)
    # Mengambil kode yang berdiri sendiri (bukan angka pertama dari kode panjang).
    kode = teks.str.extract(r"^0*([0-9]+)(?=\s|[-–—.:]|$)",expand=False)
    if sumber == "KESIMPULAN":
        hasil = kode.map({"1":STATUS[0],"2":STATUS[1]})
        label = teks.map({"TERJAMIN":STATUS[0],"TIDAK TERJAMIN":STATUS[1]})
    else:
        raise ValueError("Sumber status tidak dikenal.")
    return hasil.combine_first(label)

def pie_status(series, key, sumber):
    status = klasifikasi_status(series,sumber)
    hitung = status.value_counts().reindex(STATUS,fill_value=0)
    d = hitung.rename("Jumlah").rename_axis("Status").reset_index()
    total = int(d["Jumlah"].sum())
    tidak_terklasifikasi = int(status.isna().sum())
    if not total:
        st.info("Tidak ada berkas yang dapat diklasifikasikan dari kolom ini.")
        st.caption(f"{ribuan(tidak_terklasifikasi)} berkas belum terklasifikasi.")
        return
    d["Angka"] = d["Jumlah"].map(ribuan)
    d["Persentase"] = d["Jumlah"].map(lambda n:persentase(n,total))
    d["Porsi"] = d["Jumlah"]/total
    d["Urutan"] = [0,1]
    d["Label"] = d["Persentase"].where(d["Porsi"]>=.05,"")
    st.markdown(f"**{ribuan(total)} berkas terklasifikasi**")
    sel = hover("fokus_"+key,["Status"])
    base = alt.Chart(d).encode(
        theta=alt.Theta("Jumlah:Q",stack=True),
        order=alt.Order("Urutan:Q"),
        color=alt.Color("Status:N",scale=alt.Scale(domain=STATUS,range=WARNA_STATUS),
                        legend=alt.Legend(title=None,orient="bottom",columns=2,labelLimit=200)),
        opacity=alt.condition(sel,alt.value(1),alt.value(.20)),
        tooltip=[alt.Tooltip("Status:N"),alt.Tooltip("Angka:N",title="Jumlah berkas"),alt.Tooltip("Persentase:N")])
    irisan=base.mark_arc(outerRadius=118,innerRadius=0,stroke="white",strokeWidth=2,cornerRadius=3,cursor="pointer").add_params(sel)
    label=base.mark_text(radius=75,fontSize=15,fontWeight=700,color="white").encode(
        color=alt.value("white"),text="Label:N")
    tampil((irisan+label).properties(height=265),key)
    st.caption("Persentase dihitung dari berkas terklasifikasi. "+f"{ribuan(tidak_terklasifikasi)} berkas kosong/kode lain dikecualikan.")
    with st.expander("Lihat angka"):
        st.dataframe(d[["Status","Jumlah","Persentase"]],hide_index=True,use_container_width=True)

def geometri_tampilan(fitur, fokus=True):
    """Fokus visual daratan utama dan Madura tanpa mengubah data agregat."""
    if not fokus:
        return fitur
    hasil=[]
    for f in fitur:
        g=f["geometry"]
        polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
        keep=[]
        for p in polys:
            if not p or not p[0]:
                continue
            xy=np.asarray(p[0],dtype=float)[:,:2]
            # Kotak fokus menyingkirkan pulau-pulau terluar agar daratan utama
            # tidak menjadi kecil. Pulau tetap dapat dilihat di mode keseluruhan.
            if xy[:,0].max()>=110.75 and xy[:,0].min()<=114.85 and xy[:,1].max()>=-8.95 and xy[:,1].min()<=-6.65:
                keep.append(p)
        if keep:
            hasil.append({**f,"geometry":{"type":"MultiPolygon","coordinates":keep}})
    return hasil or fitur

def batas_peta(fitur):
    batas=[]
    for f in fitur:
        g=f["geometry"]
        polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
        for p in polys:
            if p and p[0]:
                xy=np.asarray(p[0],dtype=float)[:,:2]
                batas.append((xy[:,0].min(),xy[:,1].min(),xy[:,0].max(),xy[:,1].max()))
    if not batas:
        return 110.8,-8.9,115.0,-6.7
    return min(x[0] for x in batas),min(x[1] for x in batas),max(x[2] for x in batas),max(x[3] for x in batas)

def nama_wilayah(nama):
    # Bedakan kabupaten dengan kota bernama sama, misalnya Kab. Kediri dan Kota Kediri.
    if nama.startswith("KOTA "):
        return "Kota "+nama[5:].title()
    if nama.startswith("KAB "):
        n=nama[4:]
        return ("Kab. " if n in KOTA_ADA else "")+n.title()
    return nama.title()

def posisi_label(records, fitur, tinggi, font=10, offset_awal=0):
    """Tata label pada kanvas referensi untuk mengurangi tumpang tindih.
    Koordinat panah menunjuk lokasi asal; penempatan teks boleh digeser.
    """
    if not records:
        return pd.DataFrame()
    x0,y0,x1,y1=batas_peta(fitur)
    # Perkiraan transformasi Mercator lokal dalam satuan piksel.
    skala=min(940/max(x1-x0,.01),max(250,tinggi-35)/max(y1-y0,.01))
    W=(x1-x0)*skala; H=(y1-y0)*skala
    occupied=[]; output=[]
    arah=[(0,0),(0,-1),(0,1),(-1,0),(1,0),(-1,-1),(1,-1),(-1,1),(1,1)]
    for r in records:
        xx=(float(r["AnchorLon"])-x0)*skala
        yy=(y1-float(r["AnchorLat"]))*skala
        lines=str(r["Label"]).splitlines()
        w=max(len(t) for t in lines)*font*.64+9
        h=len(lines)*(font+3)+4
        kandidat=[(0,0)] if not offset_awal else []
        for dist in range(max(10,offset_awal),125,10):
            kandidat.extend((a*dist,b*dist) for a,b in arah[1:])
        best=None
        for dx,dy in kandidat:
            cx,cy=xx+dx,yy+dy
            rect=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
            outside=max(0,-rect[0]-15)+max(0,-rect[1]-15)+max(0,rect[2]-W-15)+max(0,rect[3]-H-15)
            overlap=sum(max(0,min(rect[2],z[2])-max(rect[0],z[0]))*max(0,min(rect[3],z[3])-max(rect[1],z[1])) for z in occupied)
            score=overlap*6+outside*40+np.hypot(dx,dy)
            if best is None or score<best[0]:
                best=(score,dx,dy,rect)
            if overlap==0 and outside==0:
                break
        _,dx,dy,rect=best
        occupied.append(rect)
        output.append({**r,"LabelLon":float(r["AnchorLon"])+dx/skala,
                       "LabelLat":float(r["AnchorLat"])-dy/skala,
                       "Dipindah":bool(np.hypot(dx,dy)>12)})
    return pd.DataFrame(output)

def label_wilayah(features, fitur, tinggi, mode, nama_field, nilai_field=None):
    if mode=="Sembunyikan":
        return pd.DataFrame()
    peta={f["properties"]["wilayah"]:f for f in fitur}
    records=[]
    for f in features:
        nama=f[nama_field]
        if nama not in peta:
            continue
        lon,lat=koordinat_wilayah(peta[nama]["geometry"])
        teks=nama_wilayah(nama)
        if mode=="Nama + nilai" and nilai_field is not None:
            teks+="\n"+str(f.get(nilai_field,""))
        record={key:value for key,value in f.items() if key not in ("type","geometry","properties")}
        records.append({**record,"AnchorLon":lon,"AnchorLat":lat,"Label":teks})
    # Kabupaten lebih lebar: tempatkan dahulu, baru kota kecil dengan garis penunjuk bila perlu.
    records.sort(key=lambda r:(str(r[nama_field]).startswith("KOTA "),str(r[nama_field])))
    return posisi_label(records,fitur,tinggi,font=10)

def layer_label(labels, tooltip, fokus=None, label_sel=None, font=10):
    if labels.empty:
        return []
    geser=labels[labels["Dipindah"]]
    garis=alt.Chart(geser).mark_rule(color="#718497",strokeWidth=.75,opacity=.65).encode(
        longitude="AnchorLon:Q",latitude="AnchorLat:Q",longitude2="LabelLon:Q",latitude2="LabelLat:Q")
    labelbase=alt.Chart(labels).encode(longitude="LabelLon:Q",latitude="LabelLat:Q",text="Label:N",tooltip=tooltip)
    # Halo putih sebagai layer terpisah supaya stroke tidak menutupi isi huruf.
    halo=labelbase.mark_text(fontSize=font,fontWeight=600,align="center",baseline="middle",
        lineBreak="\n",lineHeight=font+2,fill="white",stroke="white",strokeWidth=2.6)
    teks=labelbase.mark_text(fontSize=font,fontWeight=600,align="center",baseline="middle",
        lineBreak="\n",lineHeight=font+2,color="#172e44",cursor="pointer")
    if fokus is not None:
        halo=halo.encode(opacity=alt.condition(fokus,alt.value(1),alt.value(.22)))
        teks=teks.encode(opacity=alt.condition(fokus,alt.value(1),alt.value(.22)))
    if label_sel is not None:
        teks=teks.add_params(label_sel)
    return ([garis] if not geser.empty else [])+[halo,teks]

def peta_choropleth(fitur, nilai, warna, judul, tinggi=650, mode_label="Nama saja", nama_param="peta"):
    total = int(nilai.sum())
    features = []
    for f in fitur:
        nama = f["properties"]["wilayah"]
        jumlah = int(nilai.get(nama,0))
        features.append({"type":"Feature","geometry":f["geometry"],
                         "properties":{"wilayah":nama},"wilayah":nama,
                         "jumlah":jumlah,"angka":ribuan(jumlah),"persentase":persentase(jumlah,total)})
    sel = hover("fokus_"+nama_param, ["wilayah"])
    labels=label_wilayah(features,fitur,tinggi,mode_label,"wilayah","angka")
    label_sel=hover("label_"+nama_param,["wilayah"]) if not labels.empty else None
    fokus=sel & label_sel if label_sel is not None else sel
    tooltip=[alt.Tooltip("wilayah:N",title="Kabupaten / kota"),
             alt.Tooltip("angka:N",title="Jumlah korban"),
             alt.Tooltip("persentase:N",title="Persentase dari korban terpetakan")]
    dasar=alt.Chart(alt.Data(values=features)).mark_geoshape(stroke="#8798ab",strokeWidth=.65,cursor="pointer").encode(
        color=alt.Color("jumlah:Q",title="Jumlah korban",scale=alt.Scale(domain=[0,max(1,max(x["jumlah"] for x in features))],
            range=warna),legend=alt.Legend(orient="bottom",gradientLength=230)),
        opacity=alt.condition(fokus,alt.value(1),alt.value(.20)),
        stroke=alt.condition(fokus,alt.value("#53697d"),alt.value("#c8d3de")),
        tooltip=tooltip).add_params(sel)
    lapis=[dasar]+layer_label(labels,tooltip,fokus,label_sel)
    return alt.layer(*lapis).project(type="mercator").properties(height=tinggi)

def ranking(nilai):
    d = nilai.sort_values(ascending=False).head(10).rename("Jumlah").rename_axis("Wilayah").reset_index()
    d["Angka"] = d["Jumlah"].map(ribuan)
    s = hover("fokus_ranking",["Wilayah"])
    return (alt.Chart(d).mark_bar(cornerRadiusEnd=4,cursor="pointer")
            .encode(y=alt.Y("Wilayah:N",sort="-x",title=None,axis=alt.Axis(labelLimit=180)),
                    x=alt.X("Jumlah:Q",title="Korban"),
                    color=alt.value("#168e94"),opacity=alt.condition(s,alt.value(1),alt.value(.2)),
                    tooltip=[alt.Tooltip("Wilayah:N"),alt.Tooltip("Angka:N",title="Jumlah korban")])
            .add_params(s).properties(height=330))

def koordinat_wilayah(geometry):
    """Titik perkiraan pusat poligon utama, bukan koordinat gedung RS."""
    polys=geometry["coordinates"] if geometry["type"]=="MultiPolygon" else [geometry["coordinates"]]
    def luas(r):
        xy=np.array(r,dtype=float)[:,:2]
        x,y=xy[:,0],xy[:,1]
        return abs(float(np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)))/2
    ring=max((p[0] for p in polys if p and p[0]),key=luas)
    xy=np.array(ring,dtype=float)[:,:2]
    return float((xy[:,0].min()+xy[:,0].max())/2),float((xy[:,1].min()+xy[:,1].max())/2)

def top_rs(k):
    d=k.dropna(subset=["RUMAH_SAKIT_RAWAT"]).copy()
    d=d[~d["RUMAH_SAKIT_RAWAT"].str.contains(r"PUSKESMAS|KLINIK|DR PRAKTEK",case=False,na=False)]
    if d.empty:
        return pd.DataFrame(columns=["Rumah sakit","Jumlah","Wilayah","LAT_RS","LON_RS"])
    rs=d.groupby("RUMAH_SAKIT_RAWAT").agg(
        Jumlah=("RUMAH_SAKIT_RAWAT","size"),
        Wilayah=("KAB_RS",lambda x: x.dropna().mode().iloc[0] if not x.dropna().empty else None),
        LAT_RS=("LAT_RS","median"),LON_RS=("LON_RS","median")
    ).sort_values("Jumlah",ascending=False).head(10).reset_index().rename(columns={"RUMAH_SAKIT_RAWAT":"Rumah sakit"})
    return rs

def grafik_rs(d):
    d=d.copy()
    d["Angka"]=d["Jumlah"].map(ribuan)
    sel=hover("fokus_rs_rank",["Rumah sakit"])
    return alt.Chart(d).mark_bar(cornerRadiusEnd=5,cursor="pointer").encode(
        x=alt.X("Jumlah:Q",title="Korban unik"),
        y=alt.Y("Rumah sakit:N",sort="-x",title=None,axis=alt.Axis(labelLimit=280)),
        color=alt.value("#d95765"),opacity=alt.condition(sel,alt.value(1),alt.value(.22)),
        tooltip=[alt.Tooltip("Rumah sakit:N"),alt.Tooltip("Angka:N",title="Korban ditangani"),
                 alt.Tooltip("Wilayah:N",title="Kabupaten / kota RS")]
    ).add_params(sel).properties(height=355)

def titik_rs(rs, fitur, tambahan=None):
    rs=rs.copy()
    if tambahan is not None:
        tambahan=tambahan.copy()
        tambahan.columns=tambahan.columns.astype(str).str.strip().str.lower()
        if not {"nama_rs","latitude","longitude"} <= set(tambahan):
            raise ValueError("CSV harus memiliki nama_rs, latitude, longitude.")
        tambahan["nama_rs"]=tambahan["nama_rs"].astype(str).str.upper().str.strip().str.replace(r"\s+"," ",regex=True)
        tambahan=tambahan.drop_duplicates("nama_rs").set_index("nama_rs")
        for kolom, sumber in [("LAT_RS","latitude"),("LON_RS","longitude")]:
            baru=pd.to_numeric(rs["Rumah sakit"].map(tambahan[sumber]),errors="coerce")
            rs[kolom]=baru.combine_first(rs[kolom])
    pusat={f["properties"]["wilayah"]:koordinat_wilayah(f["geometry"]) for f in fitur}
    rs["Longitude"]=pd.to_numeric(rs["LON_RS"],errors="coerce")
    rs["Latitude"]=pd.to_numeric(rs["LAT_RS"],errors="coerce")
    valid=rs["Longitude"].between(110,117)&rs["Latitude"].between(-10,-5)
    rs["Lokasi"]="Koordinat dari data pengguna"
    rs.loc[~valid,["Longitude","Latitude"]]=np.nan
    rs.loc[~valid,"Lokasi"]="Belum tersedia"
    for i in rs.index[~valid]:
        w=rs.loc[i,"Wilayah"]
        if w in pusat:
            lon,lat=pusat[w]
            rs.loc[i,["Longitude","Latitude","Lokasi"]]=[lon,lat,"Perkiraan pusat wilayah RS"]
    rs["Angka"]=rs["Jumlah"].map(ribuan)
    return rs

def peta_rs(fitur,rs,tinggi=650,mode_label="Nama saja"):
    # Warna kabupaten/kota menyatakan penjumlahan korban dari RS dalam Top 10
    # yang wilayahnya teridentifikasi (bukan seluruh korban di kabupaten/kota).
    nilai=rs.dropna(subset=["Wilayah"]).groupby("Wilayah")["Jumlah"].sum()
    features=[{"type":"Feature","geometry":f["geometry"],"properties":f["properties"],
               "Wilayah":f["properties"]["wilayah"],
               "Jumlah":int(nilai.get(f["properties"]["wilayah"],0)),
               "Angka":ribuan(nilai.get(f["properties"]["wilayah"],0))} for f in fitur]
    dasar=alt.Chart(alt.Data(values=features)).mark_geoshape(stroke="#bcc8d4",strokeWidth=.6).encode(
        color=alt.Color("Jumlah:Q",title="Korban Top 10 RS",scale=alt.Scale(range=["#fff6ec","#c44852"]),
                        legend=alt.Legend(orient="bottom")),
        tooltip=[alt.Tooltip("Wilayah:N"),alt.Tooltip("Angka:N",title="Korban Top 10 RS di wilayah")])
    pts=rs.dropna(subset=["Latitude","Longitude"]).copy()
    # RS di luar tampilan fokus (jika ada) tidak dipaksakan masuk ke peta daratan.
    x0,y0,x1,y1=batas_peta(fitur)
    pts=pts[pts["Longitude"].between(x0-.12,x1+.12)&pts["Latitude"].between(y0-.12,y1+.12)]
    if pts.empty:
        return dasar.project(type="mercator").properties(height=tinggi)
    sel=hover("fokus_rs_peta",["Rumah sakit"])
    tooltip=[alt.Tooltip("Rumah sakit:N"),alt.Tooltip("Angka:N",title="Jumlah korban"),
             alt.Tooltip("Wilayah:N"),alt.Tooltip("Lokasi:N",title="Status koordinat")]
    records=[]
    if mode_label!="Sembunyikan":
        for _,r in pts.iterrows():
            label="\n".join(textwrap.wrap(str(r["Rumah sakit"]),width=24,break_long_words=False))
            if mode_label=="Nama + nilai":
                label+="\n"+str(r["Angka"])+" korban"
            records.append({**r.to_dict(),"Label":label,"AnchorLon":r["Longitude"],"AnchorLat":r["Latitude"]})
    labels=posisi_label(records,fitur,tinggi,font=11,offset_awal=30)
    label_sel=hover("label_rs_peta",["Rumah sakit"]) if not labels.empty else None
    fokus=sel & label_sel if label_sel is not None else sel
    titik=alt.Chart(pts).mark_circle(stroke="white",strokeWidth=1.6,cursor="pointer").encode(
        longitude="Longitude:Q",latitude="Latitude:Q",
        size=alt.Size("Jumlah:Q",scale=alt.Scale(range=[80,620]),legend=None),
        color=alt.Color("Lokasi:N",scale=alt.Scale(domain=["Koordinat dari data pengguna","Perkiraan pusat wilayah RS"],
                     range=["#b52b45","#e09b3c"]),legend=alt.Legend(title="Jenis titik",orient="top",labelLimit=270)),
        opacity=alt.condition(fokus,alt.value(.94),alt.value(.20)),tooltip=tooltip
    ).add_params(sel)
    lapis=[dasar,titik]+layer_label(labels,tooltip,fokus,label_sel,font=11)
    return alt.layer(*lapis).resolve_scale(color="independent").project(type="mercator").properties(height=tinggi)

def dominan_loket(df):
    d=df.dropna(subset=["KAB_KEJADIAN","DIAJUKAN_DI"]).copy()
    d=d[d["DIAJUKAN_DI"].astype(str).str.strip().ne("")]
    if d.empty:
        return pd.DataFrame(columns=["Wilayah","Loket","Berkas dominan","Total wilayah","Persentase","Seri"])
    ct=pd.crosstab(d["KAB_KEJADIAN"],d["DIAJUKAN_DI"]).sort_index(axis=1)
    maxv=ct.max(axis=1)
    hasil=pd.DataFrame({"Wilayah":ct.index,"Loket":ct.idxmax(axis=1).values,
        "Berkas dominan":maxv.values,"Total wilayah":ct.sum(axis=1).values,
        "Seri":ct.eq(maxv,axis=0).sum(axis=1).values})
    hasil["Persentase"]=[persentase(a,b) for a,b in zip(hasil["Berkas dominan"],hasil["Total wilayah"])]
    return hasil

def peta_loket(fitur, dom, tinggi=650, mode_label="Nama saja"):
    pilihan=dom.set_index("Wilayah").to_dict(orient="index")
    features=[]
    for f in fitur:
        w=f["properties"]["wilayah"]
        d=pilihan.get(w,{})
        features.append({"type":"Feature","geometry":f["geometry"],"properties":f["properties"],
             "Wilayah":w,"Loket":str(d.get("Loket","Tidak ada data")),
             "Berkas dominan":ribuan(d.get("Berkas dominan",0)),"Total wilayah":ribuan(d.get("Total wilayah",0)),
             "Persentase":d.get("Persentase","—"),"Keterangan":"Seri" if d.get("Seri",0)>1 else ""})
    codes=sorted({x["Loket"] for x in features if x["Loket"]!="Tidak ada data"})
    pal=["#3279b3","#f3aa70","#249e66","#ea6c72","#8c83cb","#b87e66","#ed9bc1","#a5bf57",
         "#168a92","#d9b14b","#637dac","#a98cb7","#74b8b4","#e6c48f","#64748b","#d168a0",
         "#7469a8","#8c5c3c","#55bbdd","#bd5d61"]
    colors=[pal[i%len(pal)] for i in range(len(codes))]+["#edf1f5"]
    sel=hover("fokus_loket",["Loket"])
    labels=label_wilayah(features,fitur,tinggi,mode_label,"Wilayah","Loket")
    label_sel=hover("label_loket",["Loket"]) if not labels.empty else None
    fokus=sel & label_sel if label_sel is not None else sel
    tooltip=[alt.Tooltip("Wilayah:N"),alt.Tooltip("Loket:N",title="Loket dominan"),
             alt.Tooltip("Berkas dominan:N"),alt.Tooltip("Total wilayah:N"),
             alt.Tooltip("Persentase:N",title="Porsi loket dominan"),alt.Tooltip("Keterangan:N")]
    dasar=alt.Chart(alt.Data(values=features)).mark_geoshape(stroke="white",strokeWidth=.8,cursor="pointer").encode(
        color=alt.Color("Loket:N",scale=alt.Scale(domain=codes+["Tidak ada data"],range=colors),
                        legend=alt.Legend(title="Loket dominan",orient="bottom",columns=5,labelLimit=180)),
        opacity=alt.condition(fokus,alt.value(1),alt.value(.20)),tooltip=tooltip).add_params(sel)
    return alt.layer(dasar,*layer_label(labels,tooltip,fokus,label_sel)).project(type="mercator").properties(height=tinggi)


def kpi(col, label, jumlah, detail, accent):
    col.markdown(f"""
    <div class="kpi" style="--accent:{accent};--tint:{accent}18">
      <div class="klabel">{label}</div><div class="kvalue">{ribuan(jumlah)}</div>
      <div class="kdetail">{detail}</div>
    </div>""",unsafe_allow_html=True)

# ─── Dashboard ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="eyebrow">Jawa Timur &nbsp; / &nbsp; Tahun 2025</div>
    <h1>Analisis Santunan Kecelakaan</h1>
    <p>Tren korban, komposisi pengajuan, dan distribusi wilayah.</p>
</div>
""",unsafe_allow_html=True)

with st.sidebar:
    st.header("Data & filter")
    berkas = st.file_uploader("Unggah data Excel",type=["xls","xlsx"],help="Menggunakan struktur kolom dari kode awal.")
    demo = st.checkbox("Gunakan data demo", value=False, help="Data sintetis untuk mencoba tampilan. Bukan angka asli.")
    st.caption("Rahasia · hanya angka agregat ditampilkan.")

if berkas is None and not demo:
    with st.container(border=True):
        st.subheader("Mulai analisis")
        st.write("Unggah file Excel di panel kiri, atau aktifkan data demo untuk mencoba dashboard.")
        st.info("Arahkan kursor ke titik, batang, potongan donut, dan wilayah pada peta untuk melihat detail.")
    st.stop()

if berkas is not None:
    try:
        df,k25,audit=olah(berkas.getvalue(),berkas.name)
    except Exception as e:
        st.error(f"Gagal membaca data: {e}")
        st.stop()
else:
    df,k25,audit=data_demo()
    st.warning("Mode demo — seluruh angka pada dashboard ini adalah data sintetis, bukan data kecelakaan asli.")

if audit["id_kosong"] or audit["tgl_tidak_valid"]:
    st.warning(f"Catatan data: {ribuan(audit['id_kosong'])} berkas tanpa ID korban "
               f"dan {ribuan(audit['tgl_tidak_valid'])} berkas dengan tanggal kejadian kosong/tidak valid. "
               "Berkas tanpa ID tidak dihitung sebagai korban unik.")

if k25.empty:
    st.warning("Tidak ditemukan korban unik dengan tanggal kejadian tahun 2025.")

# Filter global: bulan didasarkan pada TGL_KEJADIAN, bukan tanggal pengajuan.
months = list(range(1,13))
df25 = df[df["TGL_KEJADIAN"].dt.year.eq(2025)].copy()
default = sorted(int(m) for m in df25["TGL_KEJADIAN"].dt.month.dropna().unique())
if not default:
    default = months
with st.sidebar:
    st.divider()
    st.subheader("Filter semua tab")
    periode = st.selectbox(
        "Bulan kejadian 2025",
        ["Semua bulan tersedia"] + BULAN_LENGKAP + ["Pilih beberapa bulan"],
        key="periode_global",
        help="Pilih satu bulan (misalnya Januari) untuk menampilkan seluruh dashboard khusus bulan tersebut."
    )
    if periode == "Pilih beberapa bulan":
        pilihan_bulan = st.multiselect(
            "Pilih bulan",
            months,
            default=default,
            format_func=lambda m:BULAN_LENGKAP[m-1],
            key="bulan_gabungan"
        )
    elif periode == "Semua bulan tersedia":
        pilihan_bulan = default
    else:
        pilihan_bulan = [BULAN_LENGKAP.index(periode)+1]
    pilihan_kat = st.multiselect("Kategori korban",KATEGORI,default=KATEGORI)
    st.caption("Bulan dan kategori berlaku untuk seluruh tab, kartu statistik, grafik, tabel, dan peta.")

# Unit korban: satu baris per korban, kategori akhir korban.
k = k25[k25["TGL_KEJADIAN"].dt.month.isin(pilihan_bulan) & k25["KATEGORI"].isin(pilihan_kat)].copy()
# Unit berkas: satu baris per berkas, kategori pada berkas; cakupan tanggal sama.
df_filter = df25[df25["TGL_KEJADIAN"].dt.month.isin(pilihan_bulan) & df25["KATEGORI"].isin(pilihan_kat)].copy()
teks_bulan = ", ".join(BULAN_LENGKAP[m-1] for m in sorted(pilihan_bulan)) or "Tidak ada bulan dipilih"
teks_kat = ", ".join(pilihan_kat) or "Tidak ada kategori dipilih"
md = int(k["KATEGORI"].eq("MD").sum())
ll = int(k["KATEGORI"].eq("LL").sum())
c1,c2,c3,c4 = st.columns(4)
kpi(c1,"Berkas",len(df_filter),"Kejadian 2025 · sesuai filter","#7654cf")
kpi(c2,"Korban unik",len(k),"Kejadian 2025 · sesuai filter","#139d8b")
kpi(c3,"Meninggal dunia",md,persentase(md,len(k))+" dari korban terfilter","#db5477")
kpi(c4,"Luka-luka",ll,persentase(ll,len(k))+" dari korban terfilter","#2979c7")
st.markdown(f'<div class="periode-aktif">Periode aktif: {teks_bulan} 2025 &nbsp; · &nbsp; Kategori: {teks_kat}</div>',unsafe_allow_html=True)
st.caption("Arahkan kursor ke visual untuk melihat angka. Filter bulan di panel kiri memperbarui semua tab. Berkas tanpa tanggal kejadian valid tidak masuk periode.")

tab1,tab2,tab3,tab4,tab5 = st.tabs(["Tren kejadian","Komposisi pengajuan","Peta wilayah","Rumah sakit","Wilayah loket"])

# Satu sumber GeoJSON dipakai oleh semua peta, bukan diunduh ulang per grafik.
with st.sidebar:
    st.divider()
    st.subheader("Tampilan peta")
    tinggi_peta=st.slider("Tinggi peta",450,900,650,step=50,format="%d px")
    mode_label=st.selectbox("Label peta",["Nama saja","Nama + nilai","Sembunyikan"],
                            help="Nama + nilai menambahkan jumlah korban atau kode loket pada label.")
    cakupan_peta=st.radio("Cakupan visual",["Daratan utama & Madura","Seluruh kepulauan"],
                         help="Cakupan ini hanya mengubah tampilan peta; angka agregat tidak berubah.")
    with st.expander("Sumber batas wilayah (opsional)"):
        st.caption("Default: GeoJSON Jawa Timur dari GitHub eppofahmi/geojson-indonesia. Jika gagal, unggah GeoJSON kompatibel atau simpan jatim.geojson di folder aplikasi.")
        batas = st.file_uploader("Unggah GeoJSON batas wilayah",type=["geojson","json"],key="geo")
try:
    fitur = muat_peta(batas.getvalue() if batas else None)
except Exception:
    fitur = []
fitur_tampil=geometri_tampilan(fitur,cakupan_peta=="Daratan utama & Madura") if fitur else []

with tab1:
    if k.empty:
        st.info("Tidak ada korban pada filter yang dipilih.")
    else:
        with st.container(border=True):
            st.markdown("### Korban menurut bulan")
            st.caption("Jumlah korban unik · berdasarkan tanggal kejadian. Bulan terbaru mungkin belum mencakup satu bulan penuh.")
            tampil(tren_bulan(k,sorted(pilihan_bulan),pilihan_kat), "grafik_bulan")
        with st.container(border=True):
            st.markdown("### Distribusi jam kejadian")
            st.caption("Gabungan kategori korban pada masing-masing jam.")
            tampil(tren_jam(k,pilihan_kat), "grafik_jam")
        with st.container(border=True):
            st.markdown("### Distribusi korban menurut hari")
            chart_hari, data_hari = tren_hari(k)
            tertinggi = data_hari["Jumlah"].max()
            nama_hari = ", ".join(data_hari.loc[data_hari["Jumlah"].eq(tertinggi),"Hari"])
            st.caption(f"Hari dengan total korban terbanyak: {nama_hari} — {ribuan(tertinggi)} korban. Warna merah menandai hari tertinggi.")
            tampil(chart_hari,"grafik_hari")
        st.caption("MD = meninggal dunia · LL = luka-luka")

with tab2:
    st.caption(f"Periode: {teks_bulan} 2025. Unit analisis: {ribuan(len(df_filter))} berkas terfilter, bukan korban unik.")
    if df_filter.empty:
        st.info("Tidak ada berkas pada bulan atau kategori yang dipilih.")
    else:
        if audit.get("kolom_status_hilang"):
            st.warning("Kolom belum tersedia: "+", ".join(audit["kolom_status_hilang"]))
        kiri,kanan=st.columns(2)
        with kiri:
            with st.container(border=True):
                st.markdown("### Kesimpulan")
                st.caption("Berdasarkan kolom KESIMPULAN: 1 = Terjamin, 2 = Tidak terjamin.")
                pie_status(df_filter["KESIMPULAN"],"pie_kesimpulan","KESIMPULAN")
        with kanan:
            kartu_donut("Sifat kecelakaan",df_filter["SIFAT_LAKA"].value_counts(),"sifat",
                        catatan="Unit analisis: berkas terfilter",palet=PALET_SIFAT)
        st.markdown("### Komposisi pengajuan")
        jenis = {"111":"KBU Bus","112":"KBU Non Bus","121":"Kereta Api","131":"Kapal Laut",
                 "141":"Pesawat Udara","211":"K.B. Sipil","212":"K.B. TNI/Polri","213":"K.R. Api"}
        jml=df_filter["JAMINAN"].str[:3].value_counts().reindex(list(jenis),fill_value=0)
        kiri,kanan=st.columns(2)
        for col,awalan,uu,key,palet in [(kiri,"1","UU 33/1964","garansi33",PALET_33),(kanan,"2","UU 34/1964","garansi34",PALET_34)]:
            with col:
                d=jml[jml.index.str.startswith(awalan)].rename(index=lambda x:f"{x} · {jenis[x]}")
                kartu_donut(f"Pengajuan {uu}",d,key,catatan="Berkas terfilter berdasarkan kode jaminan",palet=palet)
        tidak_dikenal=int((~df_filter["JAMINAN"].str[:3].isin(jenis)).sum())
        if tidak_dikenal:
            st.caption(f"{ribuan(tidak_dikenal)} berkas memiliki kode jaminan kosong atau di luar kategori di atas.")

with tab3:
    pilihan = st.selectbox("Tampilkan wilayah berdasarkan",["Semua korban","Meninggal dunia (MD)","Luka-luka (LL)","Per Polres"])
    data_map = k.copy()
    palet_map = ["#e9f7f5","#00898c"]
    if pilihan == "Meninggal dunia (MD)":
        data_map = data_map[data_map["KATEGORI"].eq("MD")]
        palet_map = ["#fff0ee","#c94155"]
    elif pilihan == "Luka-luka (LL)":
        data_map = data_map[data_map["KATEGORI"].eq("LL")]
        palet_map = ["#eaf5ff","#1479b8"]
    elif pilihan == "Per Polres":
        data_map=data_map[data_map["INSTANSI"].str.contains("POLRES",case=False,na=False)]
        palet_map=["#fff4df","#c47b29"]
    if data_map.empty:
        st.info("Tidak ada korban untuk pilihan peta ini.")
    else:
        if not fitur:
            st.warning("Batas wilayah tidak berhasil dimuat. Grafik peringkat wilayah masih tersedia. Coba unggah GeoJSON pada panel sumber batas wilayah.")
        nilai = data_map.groupby("KAB_KEJADIAN").size()
        if fitur:
            nama = {f["properties"]["wilayah"] for f in fitur}
            nilai_peta = nilai[nilai.index.isin(nama)]
            with st.container(border=True):
                st.markdown("### Distribusi kabupaten / kota")
                st.caption("Nama kabupaten/kota ditampilkan pada peta. Arahkan kursor untuk melihat jumlah dan persentase. Gunakan Tampilan peta di sidebar untuk mengubah ukuran dan label.")
                tampil(peta_choropleth(fitur_tampil,nilai_peta,palet_map,pilihan,tinggi_peta,mode_label,"kejadian"),"grafik_peta")
            with st.expander("Lihat 10 wilayah teratas"):
                if nilai_peta.empty:
                    st.info("Belum ada wilayah yang cocok.")
                else:
                    tampil(ranking(nilai_peta),"grafik_top")
            st.caption(f"Korban terpetakan: {ribuan(nilai_peta.sum())} dari {ribuan(len(data_map))} korban terpilih. "
                       "Wilayah tidak dikenali atau tidak cocok dengan GeoJSON tidak masuk pewarnaan.")
        elif not nilai.empty:
            with st.container(border=True):
                st.markdown("### 10 wilayah teratas")
                tampil(ranking(nilai),"grafik_top_fallback")
        if pilihan == "Per Polres":
            st.markdown("### Rincian per Polres")
            tabel = data_map["INSTANSI"].value_counts().rename_axis("Polres").reset_index(name="Jumlah korban")
            st.dataframe(tabel,hide_index=True,use_container_width=True)

    # Peta domisili korban berbeda dari lokasi kejadian.
    with st.container(border=True):
        st.markdown("### Peta kabupaten/kota alamat korban")
        st.caption("Domisili berdasarkan ALAMAT_KRB; korban unik 2025 yang sesuai filter, bukan lokasi kejadian kecelakaan.")
        domisili = k.groupby("KAB_KORBAN").size()
        if k.empty:
            st.info("Tidak ada korban sesuai filter.")
        elif fitur:
            nama = {f["properties"]["wilayah"] for f in fitur}
            nilai_dom = domisili[domisili.index.isin(nama)]
            tampil(peta_choropleth(fitur_tampil,nilai_dom,["#eaf6ed","#157a42"],"Domisili",tinggi_peta,mode_label,"domisili"),"peta_domisili")
            with st.expander("Lihat 10 domisili teratas"):
                if not nilai_dom.empty:
                    tampil(ranking(nilai_dom),"ranking_domisili")
                else:
                    st.info("Belum ada domisili yang cocok dengan GeoJSON.")
            st.caption(f"Domisili terpetakan: {ribuan(nilai_dom.sum())} dari {ribuan(len(k))} korban terfilter.")
        else:
            st.warning("GeoJSON belum tersedia. Unggah batas wilayah lewat sidebar.")
        with st.expander("Lihat tabel seluruh domisili"):
            st.dataframe(domisili.sort_values(ascending=False).rename("Jumlah korban").rename_axis("Domisili").reset_index(),hide_index=True)

with tab4:
    st.markdown("### Top 10 rumah sakit berdasarkan jumlah korban")
    st.caption("Satu korban unik dihitung pada rumah sakit pertama yang tercatat dalam data korban 2025 terfilter, sesuai pengelompokan korban pada aplikasi.")
    rs=top_rs(k)
    if rs.empty:
        st.info("Belum ada nama rumah sakit untuk korban yang dipilih.")
    else:
        with st.expander("Koordinat rumah sakit (opsional)"):
            st.caption("Untuk titik gedung yang akurat, gunakan kolom LAT_RS dan LON_RS pada Excel atau unggah CSV dengan kolom nama_rs, latitude, longitude. nama_rs harus sama dengan nama pada tabel.")
            koordinat=st.file_uploader("Unggah CSV koordinat rumah sakit",type=["csv"],key="koordinat_rs")
            tambahan=None
            if koordinat:
                try:
                    tambahan=pd.read_csv(koordinat,dtype=str)
                    rs_geo=titik_rs(rs,fitur,tambahan)
                except Exception as e:
                    st.warning(f"CSV belum dapat digunakan: {e}")
                    tambahan=None
        rs_geo=titik_rs(rs,fitur,tambahan)
        with st.container(border=True):
            if fitur:
                tampil(peta_rs(fitur_tampil,rs_geo,tinggi_peta,mode_label),"peta_rs")
                st.caption("Warna wilayah adalah jumlah korban dari RS Top 10 yang wilayahnya teridentifikasi. Titik oranye adalah perkiraan pusat wilayah, bukan lokasi fisik rumah sakit.")
                if cakupan_peta=="Daratan utama & Madura":
                    st.caption("Pilih Seluruh kepulauan di sidebar untuk menampilkan titik di luar area fokus.")
            else:
                st.warning("GeoJSON belum tersedia. Unggah melalui sidebar untuk melihat peta.")
        with st.expander("Lihat peringkat Top 10 rumah sakit",expanded=True):
            tampil(grafik_rs(rs),"ranking_rs")
        jumlah_titik=int(rs_geo["Latitude"].notna().sum())
        st.caption(f"{jumlah_titik} dari {len(rs)} rumah sakit memiliki titik peta; sisanya tetap ditampilkan dalam peringkat.")
        st.dataframe(rs_geo[["Rumah sakit","Jumlah","Wilayah","Lokasi"]].rename(columns={"Jumlah":"Jumlah korban","Lokasi":"Status koordinat"}),hide_index=True)

with tab5:
    st.markdown("### Wilayah dominan tiap loket")
    st.caption(f"Periode: {teks_bulan} 2025. Warna menunjukkan loket dengan berkas terfilter terbanyak di tiap wilayah, bukan lokasi fisik loket.")
    dom=dominan_loket(df_filter)
    if dom.empty:
        st.info("Tidak ada pasangan wilayah dan kode loket pada filter ini. Pastikan kolom DIAJUKAN_DI dan INSTANSI valid.")
    else:
        if fitur:
            with st.container(border=True):
                tampil(peta_loket(fitur_tampil,dom,tinggi_peta,mode_label),"peta_loket")
            wilayah_geo={f["properties"]["wilayah"] for f in fitur}
            st.caption(f"Wilayah dengan loket dominan terpetakan: {sum(dom['Wilayah'].isin(wilayah_geo))} dari {len(dom)}.")
        else:
            st.warning("GeoJSON belum tersedia. Tabel loket tetap dapat dilihat.")
        if (dom["Seri"]>1).any():
            st.caption("Jika dua atau lebih loket memiliki jumlah tertinggi yang sama, warna memilih kode pertama berdasarkan urutan alfanumerik; jumlah loket seri ditampilkan di tabel.")
        st.dataframe(dom.sort_values("Berkas dominan",ascending=False),hide_index=True)
        with st.expander("Jumlah berkas terfilter menurut loket"):
            total_loket=df_filter["DIAJUKAN_DI"].dropna()
            total_loket=total_loket[total_loket.astype(str).str.strip().ne("")]
            st.dataframe(total_loket.value_counts().rename("Jumlah berkas").rename_axis("Loket").reset_index(),hide_index=True)

st.caption("Dashboard agregat · tidak menampilkan identitas korban atau pemohon.")
