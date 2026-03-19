"""
visualize.py
============
Gera dois gráficos profissionais e os salva como PNG.
  1. Treemap  — cards proporcionais por receita de segmento
  2. Scatter  — Frequência × Valor com anotações por cluster
"""

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker


# ── Paleta por segmento ──────────────────────────────────────
PALETTE = {
    "VIP":        "#0D1B2A",
    "Fiel":       "#1B4332",
    "Promissor":  "#1565C0",
    "Em Risco":   "#B71C1C",
    "Hibernando": "#546E7A",
}

TAGS = {
    "Em Risco":  "⚠ Prioridade de retenção",
    "Promissor": "↑ Potencial de upgrade",
}

BG = "#F5F5F0"


# ─────────────────────────────────────────────────────────────
#  1. TREEMAP — cards proporcionais
# ─────────────────────────────────────────────────────────────
def plot_treemap(rfm: pd.DataFrame, save_path: str = "rfm_treemap.png"):

    seg = (
        rfm.groupby("Segmento")
        .agg(Clientes=("id_cliente", "count"), Receita=("Valor", "sum"))
        .reset_index()
        .sort_values("Receita", ascending=False)
    )
    total = seg["Receita"].sum()
    seg["Pct"] = seg["Receita"] / total * 100
    sd = {r["Segmento"]: r for _, r in seg.iterrows()}

    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    fig.patch.set_facecolor(BG)

    # Título
    fig.text(0.5, 0.97,
             "Segmentação RFM — Distribuição de Receita por Segmento",
             ha="center", va="top", fontsize=17, fontweight="bold", color="#1A1A1A")
    fig.text(0.5, 0.92,
             "Área proporcional à receita gerada · tamanho reflete importância financeira de cada grupo",
             ha="center", va="top", fontsize=10, color="#777777")

    # ── Bloco VIP (esquerda, grande) ──────────────────────────
    ax_vip = fig.add_axes([0.02, 0.05, 0.50, 0.82])
    ax_vip.set_facecolor(PALETTE["VIP"])
    ax_vip.set_xticks([])
    ax_vip.set_yticks([])
    for s in ax_vip.spines.values():
        s.set_visible(False)

    vip = sd.get("VIP")
    if vip is not None:
        ax_vip.text(0.5, 0.72, "★",
                    ha="center", va="center", fontsize=46, color="white",
                    alpha=0.5, transform=ax_vip.transAxes)
        ax_vip.text(0.5, 0.60, "VIP",
                    ha="center", va="center", fontsize=34, fontweight="bold",
                    color="white", transform=ax_vip.transAxes)
        ax_vip.text(0.5, 0.48, f"R$ {vip['Receita']:,.0f}",
                    ha="center", va="center", fontsize=24, fontweight="bold",
                    color="white", transform=ax_vip.transAxes)
        ax_vip.text(0.5, 0.38, f"{int(vip['Clientes'])} clientes",
                    ha="center", va="center", fontsize=14, color="#BBBBBB",
                    transform=ax_vip.transAxes)
        ax_vip.text(0.5, 0.29, f"{vip['Pct']:.1f}% da receita total",
                    ha="center", va="center", fontsize=12, color="#999999",
                    transform=ax_vip.transAxes)
        # Barra de progresso
        ax_vip.add_patch(plt.Rectangle(
            (0.10, 0.17), 0.80, 0.045,
            color="white", alpha=0.18, transform=ax_vip.transAxes, clip_on=False))
        ax_vip.add_patch(plt.Rectangle(
            (0.10, 0.17), 0.80 * vip["Pct"] / 100, 0.045,
            color="white", alpha=0.60, transform=ax_vip.transAxes, clip_on=False))

    # ── Blocos menores (direita, 2×2) ─────────────────────────
    positions = {
        "Fiel":       [0.545, 0.44, 0.215, 0.43],
        "Em Risco":   [0.775, 0.44, 0.215, 0.43],
        "Promissor":  [0.545, 0.05, 0.215, 0.37],
        "Hibernando": [0.775, 0.05, 0.215, 0.37],
    }

    for nome, pos in positions.items():
        s = sd.get(nome)
        if s is None:
            continue
        ax = fig.add_axes(pos)
        ax.set_facecolor(PALETTE[nome])
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

        ax.text(0.5, 0.78, nome,
                ha="center", va="center", fontsize=15, fontweight="bold",
                color="white", transform=ax.transAxes)
        ax.text(0.5, 0.60, f"R$ {s['Receita']:,.0f}",
                ha="center", va="center", fontsize=14, fontweight="bold",
                color="white", transform=ax.transAxes)
        ax.text(0.5, 0.44,
                f"{int(s['Clientes'])} clientes · {s['Pct']:.1f}%",
                ha="center", va="center", fontsize=11, color="#CCCCCC",
                transform=ax.transAxes)

        tag = TAGS.get(nome, "")
        if tag:
            ax.text(0.5, 0.22, tag,
                    ha="center", va="center", fontsize=9, color="white",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                              alpha=0.15, edgecolor="none"),
                    transform=ax.transAxes)

    plt.savefig(save_path, dpi=180, bbox_inches="tight", facecolor=BG)
    plt.show()
    print(f"✅ Treemap salvo: {save_path}")


# ─────────────────────────────────────────────────────────────
#  2. SCATTER / BUBBLE
# ─────────────────────────────────────────────────────────────
def plot_scatter(rfm: pd.DataFrame, save_path: str = "rfm_scatter.png"):

    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor("#FFFFFF")

    rfm = rfm.copy()
    max_rec = rfm["Recencia"].max()
    rfm["bubble"] = ((max_rec - rfm["Recencia"]) / max_rec * 600) + 60

    # ── Pontos por segmento ──────────────────────────────────
    for seg, grp in rfm.groupby("Segmento"):
        ax.scatter(
            grp["Frequencia"],
            grp["Valor"],
            s=grp["bubble"],
            c=PALETTE[seg],
            label=seg,
            alpha=0.82,
            edgecolors="white",
            linewidths=0.8,
            zorder=3,
        )

    # ── Anotações de cluster (sem poluir com IDs individuais) ─
    cluster_labels = {
        "VIP":        "VIPs\nalto valor, recentes",
        "Fiel":       "Fiéis\nfrequentes, valor médio",
        "Em Risco":   "Em Risco\nsumiram após boas compras",
        "Promissor":  "Promissores\nrecentes, poucas compras",
        "Hibernando": "Hibernando\ninativos há meses",
    }

    for seg, label in cluster_labels.items():
        grp = rfm[rfm["Segmento"] == seg]
        if grp.empty:
            continue
        mx = grp["Frequencia"].median()
        my = grp["Valor"].median()
        ax.annotate(
            label,
            xy=(mx, my),
            fontsize=8.5,
            color=PALETTE[seg],
            fontweight="bold",
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.4",
                facecolor="white",
                edgecolor=PALETTE[seg],
                alpha=0.88,
                linewidth=0.9,
            ),
            zorder=5,
        )

    # ── Título e subtítulo ───────────────────────────────────
    ax.set_title(
        "Análise RFM — Frequência × Valor por Segmento de Cliente",
        fontsize=15, fontweight="bold", color="#1A1A1A", pad=16,
    )
    ax.text(0.5, 1.012,
            "Tamanho do ponto = recência  (maior = compra mais recente)",
            ha="center", transform=ax.transAxes,
            fontsize=10, color="#888888")

    # ── Eixos ────────────────────────────────────────────────
    ax.set_xlabel("Frequência de Compras", fontsize=12, color="#444444", labelpad=10)
    ax.set_ylabel("Valor Total Gasto (R$)",  fontsize=12, color="#444444", labelpad=10)

    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"R$ {x:,.0f}")
    )

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#DDDDDD")

    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#BBBBBB", zorder=0)
    ax.grid(axis="x", linestyle="--", alpha=0.20, color="#BBBBBB", zorder=0)

    # ── Legenda customizada ──────────────────────────────────
    handles = [
        mpatches.Patch(facecolor=PALETTE[s], label=s,
                       edgecolor="white", linewidth=0.5)
        for s in PALETTE
    ]
    ax.legend(
        handles=handles,
        title="Segmento",
        title_fontsize=10,
        fontsize=10,
        frameon=True,
        framealpha=0.92,
        edgecolor="#DDDDDD",
        loc="upper left",
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=180, bbox_inches="tight", facecolor=BG)
    plt.show()
    print(f"✅ Scatter salvo: {save_path}")
