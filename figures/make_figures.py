"""Makale şekilleri (Fig. 1–5), İngilizce etiketli.

Kullanım:  python make_figures.py --genislik 17     (tam sayfa, 17 cm; varsayılan)
           python make_figures.py --genislik 11.5   (dar sütun, 11,5 cm)
Gerekli paketler: numpy, pandas, scipy, matplotlib

Girdiler:
  SONUC_KLASORU (depodaki sonuclar/ klasörü):
    yeni_degisken_kat_sonuclari.csv - özellik kümelerinin kat bazında BA sonuçları (notebook 13. bölüm)
    ayni_grid_kat_sonuclari.csv     - aynı grid / aynı saat tasarımı, kat bazında BA (notebook 14. bölüm)
    ayni_grid_30gun_sonuclari.csv   - aynı grid 2–30 gün tasarımı, kat bazında BA (notebook 14. bölüm)
  VERI_KLASORU (depoda yok, kaynaklardan indirilir):
    fire_archive_SV-C2_827502.csv - FIRMS VIIRS S-NPP arşivi
    TUR_ADM1.geojson              - geoBoundaries il sınırları

Çıktılar CIKTI_KLASORU'ne (sekiller_<genislik>cm/) SVG (vektör), PDF ve 600 dpi PNG olarak yazılır.
17   : 17 cm genişlik (A4, 2 cm kenar), şekil içi yazılar en az 9 pt.
11.5 : en fazla 11,5 cm genişlik, şekil içi yazılar 7 pt.
Renkler gri tonlamada da ayırt edilsin diye işaret biçimleri ve tarama ile desteklenir.
"""
import os, json, argparse
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Polygon, Rectangle
from matplotlib.lines import Line2D
from matplotlib.colors import LogNorm, LinearSegmentedColormap
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("--genislik", choices=["17", "11.5"], default="17")
GENISLIK = ap.parse_args().genislik
TAM = GENISLIK == "17"

VERI_KLASORU = "."
SONUC_KLASORU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sonuclar")
CIKTI_KLASORU = f"sekiller_{GENISLIK}cm"
os.makedirs(CIKTI_KLASORU, exist_ok=True)

CM = 1 / 2.54
if TAM:
    W, FS, HK, F2W = 17.0 * CM, 9, 1.0, 8.4      # genişlik, en küçük yazı (pt), yükseklik çarpanı, Şekil 2 genişliği (cm)
else:
    W, FS, HK, F2W = 11.5 * CM, 7, 0.74, 6.8
BLUE, ORANGE, GREY = "#1f63b5", "#e0601f", "#888888"
mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": FS, "axes.titlesize": FS + 1, "axes.labelsize": FS + 1,
    "xtick.labelsize": FS, "ytick.labelsize": FS, "legend.fontsize": FS,
    "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "svg.fonttype": "none", "pdf.fonttype": 42, "savefig.dpi": 600,
})


def kaydet(fig, ad):
    for uz in ("svg", "pdf", "png"):
        fig.savefig(os.path.join(CIKTI_KLASORU, f"{ad}.{uz}"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def ci(x):
    x = np.asarray(x, float); m = x.mean()
    if len(x) < 2 or x.std() == 0:
        return m, m, m
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, m - h, m + h


def sans(ax):
    ax.axhline(0.5, ls=(0, (4, 3)), lw=0.8, color=GREY, zorder=0)


def izgara(ax):
    ax.yaxis.grid(True, lw=0.4, color="#e3e3e3"); ax.set_axisbelow(True)


OLCEK = ["Grid", "0,5° blok", "1,0° blok"]
OLCEK_EN = ["Grid cells", "0.5° blocks", "1° blocks"]

# ================= Fig. 1: çalışma alanı =================
g = json.load(open(os.path.join(VERI_KLASORU, "TUR_ADM1.geojson"), encoding="utf-8"))
d = pd.read_csv(os.path.join(VERI_KLASORU, "fire_archive_SV-C2_827502.csv"))


def poligonlar(f):
    gm = f["geometry"]
    cs = gm["coordinates"] if gm["type"] == "MultiPolygon" else [gm["coordinates"]]
    return [np.array(p[0]) for p in cs]


KARA, DENIZ, SINIR = "#e9e8e3", "#f4f7fa", "#9a9a94"
fig = plt.figure(figsize=(W * (0.97 if TAM else 0.88), 9.6 * CM * HK))
axa = fig.add_axes([0.06, 0.30, 0.93, 0.68])
axb = fig.add_axes([0.06, 0.02, 0.26, 0.22])
cax = fig.add_axes([0.38, 0.17, 0.22, 0.035])

v = d[d.type == 0].copy(); s = d[d.type == 2].copy()
for t in (v, s):
    t["gx"] = np.round(t.longitude / 0.1) * 0.1; t["gy"] = np.round(t.latitude / 0.1) * 0.1
cv = v.groupby(["gx", "gy"]).size(); cs = s.groupby(["gx", "gy"]).size()
xe = np.round(np.arange(26.95, 32.86, 0.1), 2); ye = np.round(np.arange(35.95, 37.86, 0.1), 2)
Z = np.full((len(ye) - 1, len(xe) - 1), np.nan)
for (x, y), n in cv.items():
    i = int(round((y - 36.0) / 0.1)); j = int(round((x - 27.0) / 0.1))
    if 0 <= i < Z.shape[0] and 0 <= j < Z.shape[1]:
        Z[i, j] = n
cmap = LinearSegmentedColormap.from_list("o", ["#fde4d2", "#f6a26f", "#e0561f", "#9c2f08", "#4d1603"])

axa.set_facecolor(DENIZ)
for f in g["features"]:
    for p in poligonlar(f):
        axa.add_patch(Polygon(p, closed=True, fc=KARA, ec="none", zorder=1))
pm = axa.pcolormesh(xe, ye, np.ma.masked_invalid(Z), cmap=cmap, norm=LogNorm(1, np.nanmax(Z)), zorder=2, lw=0)
for f in g["features"]:
    ana = f["properties"]["shapeName"] in ("Antalya", "Muğla")
    for p in poligonlar(f):
        axa.add_patch(Polygon(p, closed=True, fc="none", ec="#111111" if ana else SINIR,
                              lw=1.2 if ana else 0.4, zorder=4 if ana else 3))
for (x, y), n in cs.items():
    if n >= 50:
        axa.add_patch(Rectangle((x - 0.05, y - 0.05), 0.1, 0.1, fc="none", ec="#1d4ed8", lw=1.4, zorder=5))
hal = [pe.withStroke(linewidth=2.5, foreground="white")]
axa.text(30.15, 36.42, "ANTALYA", fontsize=FS + 1, fontweight="bold", ha="center", zorder=7, path_effects=hal)
axa.text(28.55, 36.42, "MUĞLA", fontsize=FS + 1, fontweight="bold", ha="center", zorder=7, path_effects=hal)
axa.set_xlim(27.0, 32.8); axa.set_ylim(36.0, 37.8); axa.set_aspect(1 / np.cos(np.radians(37)))
axa.set_xticks(range(27, 33)); axa.set_xticklabels([f"{x}°E" for x in range(27, 33)])
axa.set_yticks([36, 36.5, 37, 37.5]); axa.set_yticklabels(["36.0°N", "36.5°N", "37.0°N", "37.5°N"])
axa.spines[["top", "right"]].set_visible(True)
axa.text(-0.055, 1.0, "(a)", transform=axa.transAxes, fontsize=FS + 1, fontweight="bold", va="top")

axb.set_facecolor(DENIZ)
for f in g["features"]:
    for p in poligonlar(f):
        axb.add_patch(Polygon(p, closed=True, fc=KARA, ec=SINIR, lw=0.3))
axb.add_patch(Rectangle((27.0, 36.0), 5.8, 1.8, fc="none", ec="#d62828", lw=1.4, zorder=5))
axb.set_xlim(25.6, 45); axb.set_ylim(35.7, 42.3); axb.set_aspect(1 / np.cos(np.radians(39)))
axb.set_xticks([]); axb.set_yticks([]); axb.spines[["top", "right"]].set_visible(True)
axb.text(-0.17, 1.0, "(b)", transform=axb.transAxes, fontsize=FS + 1, fontweight="bold", va="top")

cb = fig.colorbar(pm, cax=cax, orientation="horizontal")
cb.set_ticks([1, 10, 100]); cb.set_ticklabels(["1", "10", "100"]); cb.ax.tick_params(labelsize=FS)
cb.ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
cb.set_label("Vegetation-fire detections\nper 0.1° cell" if TAM else "Vegetation-fire\ndetections per cell", fontsize=FS)
h = [Line2D([], [], color="#111111", lw=1.2),
     Rectangle((0, 0), 1, 1, fc="none", ec="#1d4ed8", lw=1.4),
     Rectangle((0, 0), 1, 1, fc="none", ec="#d62828", lw=1.4)]
fig.legend(h, ["Antalya and Muğla", "≥50 static-source detections", "Study area in (b)"],
           loc="center left", bbox_to_anchor=(0.63, 0.13), fontsize=FS, handlelength=1.6)
kaydet(fig, "Figure_1")
plt.close("all")

# ================= Fig. 2: gruplama ölçeği (A kümesi) =================
kat = pd.read_csv(os.path.join(SONUC_KLASORU, "yeni_degisken_kat_sonuclari.csv"))
fig, ax = plt.subplots(figsize=(F2W * CM, 6.6 * CM * HK))
for veri, lab, col, mk, mfc, ls, dx in [
        ("Bitki örtüsü", "Vegetation fires", BLUE, "o", BLUE, "-", -0.06),
        ("Tüm veri", "All detections", ORANGE, "s", "white", "--", 0.06)]:
    r = [ci(kat[(kat.Veri == veri) & (kat.Doğrulama == o) & kat.Küme.str.startswith("A ")].BA) for o in OLCEK]
    x = np.arange(3) + dx; m = [a[0] for a in r]
    ax.plot(x, m, color=col, lw=1.1, ls=ls, zorder=2)
    ax.errorbar(x, m, yerr=[[a[0] - a[1] for a in r], [a[2] - a[0] for a in r]], fmt=mk, ms=6 * HK ** 0.5, color=col,
                mfc=mfc, mec=col, mew=1.2, elinewidth=1.1, capsize=0, label=lab, zorder=3)
sans(ax); izgara(ax)
ax.set_xticks(range(3)); ax.set_xticklabels(OLCEK_EN); ax.set_xlim(-0.4, 2.4)
ax.set_ylim(0.40, 0.80); ax.set_ylabel("Balanced Accuracy")
ax.text(-0.35, 0.505, "chance", fontsize=FS, color=GREY, va="bottom")
ax.legend(loc="upper right", handletextpad=0.4)
kaydet(fig, "Figure_2")

# ================= Fig. 3: özellik kümeleri =================
kumeler = [("A ", "A: weather + coordinates + month", "o", "white"),
           ("B ", "B: A + landscape", "o", None),
           ("C ", "C: weather + month", "^", "white"),
           ("D ", "D: C + landscape", "^", None),
           ("E ", "E: landscape + month", "D", None)]
renk = {"A ": BLUE, "B ": BLUE, "C ": ORANGE, "D ": ORANGE, "E ": "#2e8b57"}
fig, ax = plt.subplots(figsize=(W, 7.6 * CM * HK)); off = np.linspace(-0.28, 0.28, 5)
for (k, lab, mk, mfc), dx in zip(kumeler, off):
    r = [ci(kat[(kat.Veri == "Bitki örtüsü") & (kat.Doğrulama == o) & kat.Küme.str.startswith(k)].BA) for o in OLCEK]
    x = np.arange(3) + dx; m = [a[0] for a in r]; c = renk[k]
    ax.errorbar(x, m, yerr=[[a[0] - a[1] for a in r], [a[2] - a[0] for a in r]], fmt=mk, ms=6.5, color=c,
                mfc=mfc or c, mec=c, mew=1.2, elinewidth=1.1, capsize=0, label=lab, zorder=3)
sans(ax); izgara(ax)
ax.set_xticks(range(3)); ax.set_xticklabels(OLCEK_EN); ax.set_xlim(-0.5, 2.5)
ax.set_ylim(0.40, 0.82); ax.set_ylabel("Balanced Accuracy")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3 if TAM else 2, columnspacing=1.4, handletextpad=0.3)
kaydet(fig, "Figure_3")

# ================= Fig. 4: grup bazında permütasyon önemi =================
# Değerler notebook 15d çıktısından (makale Tablo 7): 5 kat × 5 tekrar ortalaması, BA düşüşü
onem = {  # grup: (D grid, D 1°, B grid, B 1°)
    "Land cover": (0.103, 0.099, 0.091, 0.085), "Topography": (0.105, 0.093, 0.092, 0.079),
    "Human influence": (0.028, 0.025, 0.023, 0.022), "Weather": (0.015, 0.005, 0.015, 0.002),
    "Month": (0.006, -0.001, 0.006, -0.003), "NDVI": (0.003, 0.001, 0.003, 0.003),
    "Coordinates": (None, None, 0.004, -0.006)}
gruplar = list(onem)[::-1]
fig, axs = plt.subplots(1, 2, figsize=(W, 7.4 * CM * HK), sharey=True)
for ax, (baslik, i0) in zip(axs, [("(a) Set D (no coordinates)", 0), ("(b) Set B (with coordinates)", 2)]):
    y = np.arange(len(gruplar))
    for k, (lab, fc, ec, hatch, dy) in enumerate([("Grid cells", "#bcd4f2", "#4a78b5", "////", 0.18),
                                                  ("1° blocks", BLUE, BLUE, None, -0.18)]):
        for yi, gr in zip(y, gruplar):
            val = onem[gr][i0 + k]
            if val is None:
                continue
            ax.barh(yi + dy, val, height=0.34, color=fc, edgecolor=ec, hatch=hatch, lw=0.6,
                    label=lab if gr == gruplar[-1] else None, zorder=3)
    for yi, gr in zip(y, gruplar):
        if onem[gr][i0] is None:
            ax.text(0.003, yi, "not in model", va="center", fontsize=FS, color=GREY)
    ax.axvline(0, color="#444444", lw=0.7, zorder=4)
    ax.xaxis.grid(True, lw=0.4, color="#e3e3e3"); ax.set_axisbelow(True)
    ax.set_yticks(y); ax.set_yticklabels(gruplar); ax.set_xlim(-0.012, 0.115)
    ax.set_title(baslik, loc="left"); ax.set_xlabel("Drop in BA when shuffled")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
hh, ll = axs[0].get_legend_handles_labels(); axs[1].legend(hh, ll, loc="lower right")
fig.tight_layout(w_pad=1.5)
kaydet(fig, "Figure_4")

# ================= Fig. 5: negatif örnekleme tasarımları =================
zk = pd.read_csv(os.path.join(SONUC_KLASORU, "ayni_grid_kat_sonuclari.csv"))
s30 = pd.read_csv(os.path.join(SONUC_KLASORU, "ayni_grid_30gun_sonuclari.csv"))
tasarim = [("sh", "Same\nhour"), ("sc", "Same\ncell\n≥2 d"), ("s30", "Same\ncell\n2–30 d")]


def alt(t_, o, k):
    if t_ == "sh":
        t = zk[zk.Veri == "Bitki örtüsü | aynı saat"]
    elif t_ == "sc":
        t = zk[zk.Veri == "Bitki örtüsü | aynı grid"]
    else:
        t = s30[s30.Veri == "Aynı grid ±30 gün"]
    return t[(t.Doğrulama == o) & (t.Küme == k)].BA


seriler = [("Hava + ay + NDVI", "Weather + month + NDVI", BLUE, "o", BLUE, -0.11),
           ("Yalnızca statik (kontrol)", "Static only (control)", ORANGE, "s", "white", 0.11)]
fig, axs = plt.subplots(1, 3, figsize=(W, 7.4 * CM * HK), sharey=True)
for ax, o, ol, harf in zip(axs, OLCEK, OLCEK_EN, "abc"):
    for k, lab, col, mk, mfc, dx in seriler:
        xs, ms, lo, hi = [], [], [], []
        for i, (t_, _) in enumerate(tasarim):
            t = alt(t_, o, k)
            if len(t) == 0:
                continue
            m, l, h_ = ci(t)
            xs.append(i + dx); ms.append(m); lo.append(m - l); hi.append(h_ - m)
        ax.errorbar(xs, ms, yerr=[lo, hi], fmt=mk, ms=6, color=col, mfc=mfc, mec=col, mew=1.2,
                    elinewidth=1.1, capsize=0, label=lab, zorder=3)
    sans(ax); izgara(ax)
    ax.set_xticks(range(3)); ax.set_xticklabels([t[1] for t in tasarim]); ax.set_xlim(-0.5, 2.5)
    ax.set_title(f"({harf}) {ol}", loc="left")
axs[0].set_ylabel("Balanced Accuracy"); axs[0].set_ylim(0.40, 0.72)
hh, ll = axs[0].get_legend_handles_labels()
fig.legend(hh, ll, loc="upper center", ncol=2, bbox_to_anchor=(0.53, 1.06 if TAM else 1.09))
fig.tight_layout(w_pad=1.0)
kaydet(fig, "Figure_5")
print("Şekil 1–5 yazıldı:", CIKTI_KLASORU)
