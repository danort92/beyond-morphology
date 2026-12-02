"""Vector figures 2, 4, 5 for the TechRxiv preprint (IEEE two-column, full width 7.16 in).

Usage (from the repository root):
    python preprint/make_figures.py path/to/tree_metadata_dev.csv data/dataset_geographic_metadata.csv . preprint/figures

Fig. 2  geo-complete subset: trees per species and species x country (data only).
Fig. 4  height by species and forest type; histogram-intersection overlap (40 bins, joint range)
        for the 128 geographically inseparable pairs (same function as notebook 00).
Fig. 5  row-normalised confusion matrices, seed 42, from results/03b_subset_weighted and results/04_regional.
"""
import sys, itertools
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

META, LEGEND, REPO, OUT = sys.argv[1:5]

plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 7.5, "axes.titlesize": 8,
    "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
})
INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"
FT_COL = {"boreal": "#3a8cc4", "temperate": "#0f6b3f", "Mediterranean": "#ec7038"}
FT_ORDER = ["boreal", "temperate", "Mediterranean"]
W = 7.16

meta = pd.read_csv(META)
leg = pd.read_csv(LEGEND)
sub = meta.merge(leg, on="dataset", how="left").dropna(subset=["Country", "Forest type"]).copy()
assert len(sub) == 11622 and sub.species.nunique() == 27
nice = lambda s: s.replace("_", " ")
abbr = lambda s: s.split("_")[0][0] + ". " + s.split("_")[1]

# --- Fig. 2: trees per species | species x country bubble -------------------
counts = sub.species.value_counts()
order = list(counts.index)                       # descending
rows = sub.assign(Country=sub.Country.str.split(" and ")).explode("Country")
cols = []
for ft in FT_ORDER:
    for c in sorted(rows.loc[rows["Forest type"] == ft, "Country"].unique()):
        cols.append((ft, c))
share = rows.groupby(["species", "Forest type", "Country"]).size()
share = share / rows.groupby("species").size()

fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(W, 4.6),
                             gridspec_kw={"width_ratios": [1, 1.85, 0.62], "wspace": 0.04})
a2.sharey(a1); a3.axis("off")
y = np.arange(len(order))
a1.barh(y, counts[order].values, height=0.68, color="#4a6572")
for yi, v in zip(y, counts[order].values):
    a1.text(v + 40, yi, f"{v:,}", va="center", ha="left", fontsize=6.3, color=MUTED)
a1.set_xlim(0, 3700); a1.set_xticks([0, 1000, 2000, 3000])
a1.set_xlabel("Trees per species")
a1.set_yticks(y); a1.set_yticklabels([nice(s) for s in order], fontstyle="italic")
a1.invert_yaxis(); a1.tick_params(axis="y", length=0)
a1.set_title("a", loc="left", fontweight="bold")

for xi, (ft, c) in enumerate(cols):
    for yi, s in enumerate(order):
        v = share.get((s, ft, c), 0)
        if v > 0:
            a2.scatter(xi, yi, s=4 + 110 * v, color=FT_COL[ft], edgecolor="white", linewidth=0.4, zorder=3)
a2.set_xticks(range(len(cols)))
a2.set_xticklabels([c if c != "Czech Republic" else "Czechia" for _, c in cols], rotation=60, ha="right")
bounds = np.cumsum([sum(1 for f, _ in cols if f == ft) for ft in FT_ORDER])[:-1] - 0.5
for b in bounds:
    a2.axvline(b, color="#bdbdbd", lw=0.6)
for yi in y:
    a2.axhline(yi, color=GRID, lw=0.4, zorder=0)
a2.set_xlim(-0.6, len(cols) - 0.4)
a2.tick_params(axis="y", length=0); a2.spines["left"].set_visible(False)
a2.set_title("b", loc="left", fontweight="bold")
h_ft = [Line2D([], [], marker="o", ls="", color=FT_COL[f], markersize=5, label=f) for f in FT_ORDER]
h_sz = [Line2D([], [], marker="o", ls="", color="#9e9e9e", markeredgecolor="white",
               markersize=np.sqrt(4 + 110 * p), label=f"{int(p*100)}%") for p in (0.1, 0.5, 1.0)]
l1 = a3.legend(handles=h_ft, title="Forest type", loc="upper left", bbox_to_anchor=(0.0, 1.0),
               frameon=False, title_fontsize=7, handletextpad=0.3, alignment="left")
a3.add_artist(l1)
a3.legend(handles=h_sz, title="Share of\nspecies' trees", loc="upper left", bbox_to_anchor=(0.0, 0.66),
          frameon=False, title_fontsize=7, labelspacing=1.1, handletextpad=0.6, alignment="left")
plt.setp(a2.get_yticklabels(), visible=False)
fig.savefig(f"{OUT}/Fig2_subset_species_country.pdf", bbox_inches="tight")
plt.close(fig)

# --- Fig. 4: height by species & forest type | overlap on inseparable pairs ---
sp = sorted(sub.species.unique())
F = {s: set(sub[sub.species == s]["Forest type"]) for s in sp}
C = {s: set(rows[rows.species == s]["Country"]) for s in sp}   # expanded, as in the separability analysis
pairs = [(a, b) for a, b in itertools.combinations(sp, 2) if F[a] & F[b] and C[a] & C[b]]
assert len(pairs) == 128, len(pairs)
H = {s: sub.loc[sub.species == s, "tree_H"].values for s in sp}
def overlap(a, b, bins=40):          # identical to notebooks/00_dataset_analysis height_overlap
    lo, hi = min(a.min(), b.min()), max(a.max(), b.max())
    e = np.linspace(lo, hi, bins + 1)
    pa, _ = np.histogram(a, bins=e, density=True); pb, _ = np.histogram(b, bins=e, density=True)
    return float(np.minimum(pa, pb) @ np.diff(e))
ov = np.array([overlap(H[a], H[b]) for a, b in pairs])
med = float(np.median(ov))

grp = (sub.groupby(["species", "Forest type"]).tree_H.agg(["median", "size"]).reset_index())
sp_order = sub.groupby("species").tree_H.median().sort_values(ascending=False).index
boxes, labels, colors, ypos, ital, yy = [], [], [], [], [], 0.0
for s in sp_order:
    g = grp[grp.species == s].copy()
    g["k"] = g["Forest type"].map(FT_ORDER.index); g = g.sort_values("k")
    multi = len(g) > 1
    for i, (_, r) in enumerate(g.iterrows()):
        d = sub[(sub.species == s) & (sub["Forest type"] == r["Forest type"])].tree_H.values
        boxes.append(d); colors.append(FT_COL[r["Forest type"]]); ypos.append(yy); ital.append(i == 0)
        if not multi:
            labels.append(f"{nice(s)} ({len(d)})")
        else:
            labels.append(f"{nice(s)} – {r['Forest type']} ({len(d)})" if i == 0 else f"{r['Forest type']} ({len(d)})")
        yy += 0.78 if (multi and i < len(g) - 1) else 1.0

fig, (b1, b2) = plt.subplots(1, 2, figsize=(W, 5.0), gridspec_kw={"width_ratios": [1.45, 1], "wspace": 0.55})
bp = b1.boxplot(boxes, positions=ypos, orientation="horizontal", widths=0.55, patch_artist=True, showfliers=False,
                medianprops=dict(color="white", lw=1.0), whiskerprops=dict(color="#8a8a8a", lw=0.6),
                capprops=dict(color="#8a8a8a", lw=0.6), boxprops=dict(lw=0))
for p, c in zip(bp["boxes"], colors):
    p.set_facecolor(c)
b1.set_yticks(ypos); b1.set_yticklabels(labels, fontsize=6.2)
for t, it in zip(b1.get_yticklabels(), ital):
    t.set_fontstyle("italic" if it else "normal")
b1.invert_yaxis(); b1.tick_params(axis="y", length=0)
b1.set_xlabel("Tree height (m)"); b1.set_xlim(0, 52)
b1.xaxis.grid(True, color=GRID, lw=0.5); b1.set_axisbelow(True)
b1.legend(handles=[Patch(color=FT_COL[f], label=f) for f in FT_ORDER], loc="lower right",
          frameon=False, handlelength=1.0, title="Forest type", title_fontsize=7)
b1.set_title("a", loc="left", fontweight="bold")

b2.hist(ov, bins=np.linspace(0, 1, 21), color="#4a6572", edgecolor="white", linewidth=0.6)
b2.axvline(med, color=INK, ls="--", lw=0.8)
b2.text(med + 0.02, b2.get_ylim()[1] * 0.97, f"median = {med:.2f}", va="top", fontsize=7)
b2.set_xlim(0, 1); b2.set_xlabel("Overlap of the two species' height distributions\n(0 = disjoint, 1 = identical)")
b2.set_ylabel("Geographically inseparable pairs")
b2.yaxis.grid(True, color=GRID, lw=0.5); b2.set_axisbelow(True)
b2.set_title("b", loc="left", fontweight="bold")
pos = b2.get_position(); b2.set_position([pos.x0, pos.y0 + pos.height * 0.25, pos.width, pos.height * 0.5])
fig.savefig(f"{OUT}/Fig4_height_species_overlap.pdf", bbox_inches="tight")
plt.close(fig)

# --- Fig. 5: confusion matrices, baseline vs regional (seed 42) ---------------
def load_cm(path):
    cm = pd.read_csv(path, index_col=0); return cm.loc[cm.columns.tolist() if False else cm.index, cm.index]
cm_b = pd.read_csv(f"{REPO}/results/03b_subset_weighted/seed42/confusion_matrix_pct.csv", index_col=0)
cm_r = pd.read_csv(f"{REPO}/results/04_regional/seed42/confusion_matrix_pct.csv", index_col=0)
order5 = list(cm_b.index)
assert list(cm_b.columns) == order5 and list(cm_r.index) == order5 and list(cm_r.columns) == order5
conifer_genera = {"Pinus", "Picea", "Pseudotsuga", "Abies", "Larix"}
n_con = sum(s.split("_")[0] in conifer_genera for s in order5)
cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#d7d3ea", "#8f86c3", "#4b3d91", "#26194f"])

fig, axes = plt.subplots(1, 2, figsize=(W, 4.05), gridspec_kw={"wspace": 0.05})
n = len(order5)
for k, (ax, cm, title) in enumerate(zip(axes, [cm_b, cm_r], ["a  Class-weighted baseline", "b  + forest type and country"])):
    M = cm.values
    im = ax.imshow(M, cmap=cmap, vmin=0, vmax=100, interpolation="nearest")
    for i in range(n):
        for j in range(n):
            v = M[i, j]
            if v >= 10:
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=5.0,
                        color="white" if v >= 55 else INK)
    for b in (n_con - 0.5,):
        ax.axhline(b, color=INK, lw=0.6); ax.axvline(b, color=INK, lw=0.6)
    ax.set_xticks(range(n)); ax.set_xticklabels([abbr(s) for s in order5], rotation=90, fontsize=5.6, fontstyle="italic")
    ax.set_yticks(range(n))
    if k == 0:
        ax.set_yticklabels([abbr(s) for s in order5], fontsize=5.6, fontstyle="italic"); ax.set_ylabel("True species")
    else:
        ax.set_yticklabels([])
    ax.set_xlabel("Predicted species")
    ax.tick_params(length=0)
    for sp_ in ax.spines.values():
        sp_.set_visible(True); sp_.set_linewidth(0.5); sp_.set_color("#9e9e9e")
    ax.set_title(title, loc="left", fontsize=7.5, fontweight="bold", pad=11)
    ax.text(n_con / 2 - 0.5, -0.8, "Conifers", ha="center", va="bottom", fontsize=6, color=MUTED)
    ax.text(n_con + (n - n_con) / 2 - 0.5, -0.8, "Broadleaves", ha="center", va="bottom", fontsize=6, color=MUTED)
cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.015)
cb.set_label("Share of true-species trees (%)", fontsize=6.5); cb.ax.tick_params(labelsize=6, length=2)
cb.outline.set_linewidth(0.4)
fig.savefig(f"{OUT}/Fig5_confusion_baseline_regional.pdf", bbox_inches="tight")
plt.close(fig)

print("overlap: median %.3f  <0.3 %.0f%%  <0.6 %.0f%%  pairs %d" % (med, 100*(ov<0.3).mean(), 100*(ov<0.6).mean(), len(pairs)))
print("conifers", n_con, "species", n)
