"""
generate_presentation.py
Gera presentation.pdf com 13 slides usando matplotlib + PdfPages.
"""

from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE       = Path(__file__).resolve().parent.parent
OUT_PDF    = BASE / "presentation.pdf"

FIG_DT     = BASE / "images_desktop"
FIG_NB     = BASE / "images_notebook"
FIG_CMP    = BASE / "images_comparison"
FIG_VLN    = BASE / "figures"

RESULTS_DT = BASE / "results" / "results_with_metrics.csv"
RESULTS_NB = BASE / "results" / "results_notebook_with_metrics.csv"

# ── Paleta ────────────────────────────────────────────────────────────────────
UFC_BLUE  = "#003C78"
UFC_LIGHT = "#4A90D9"
WHITE     = "#FFFFFF"
GRAY_BG   = "#F4F6F8"
GRAY_TEXT = "#444444"
ORANGE    = "#E07B00"
GREEN     = "#2E7D32"
RED       = "#C62828"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": GRAY_TEXT,
    "axes.edgecolor": "#CCCCCC",
})

SLIDE_W, SLIDE_H = 16, 9

# ── Helpers ───────────────────────────────────────────────────────────────────

def new_slide(title=None, bg=WHITE):
    fig = plt.figure(figsize=(SLIDE_W, SLIDE_H), facecolor=bg)
    fig.patch.set_facecolor(bg)
    if title:
        _add_header(fig, title)
    return fig


def _add_header(fig, title):
    ax = fig.add_axes([0, 0.88, 1, 0.12])
    ax.set_facecolor(UFC_BLUE)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.04, 0.45, title, color=WHITE,
            fontsize=16, fontweight="bold", va="center")
    ax.text(0.97, 0.45, "UFC — 2026", color=WHITE,
            fontsize=9, va="center", ha="right", alpha=0.7)


def add_footer(fig, text="Daniel Sullivan — UFC 2026"):
    ax = fig.add_axes([0, 0, 1, 0.045])
    ax.set_facecolor(UFC_BLUE)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.5, 0.5, text, color=WHITE, fontsize=8,
            ha="center", va="center", alpha=0.8)


def embed_pdf_as_img(fig, pdf_path, rect):
    try:
        import fitz
        doc = fitz.open(str(pdf_path))
        page = doc[0]
        mat = fitz.Matrix(2.5, 2.5)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
        ax = fig.add_axes(rect)
        ax.imshow(img)
        ax.axis("off")
        doc.close()
        return True
    except Exception as e:
        print(f"  [warn] embed_pdf_as_img falhou para {pdf_path}: {e}")
        return False


def bullet_ax(fig, rect, items, fontsize=11.5, spacing=0.13, top=0.88, lh=0.04):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    y = top
    for item in items:
        if item.startswith("##"):
            ax.text(0.0, y, item[2:], color=UFC_BLUE,
                    fontsize=fontsize + 1, fontweight="bold", va="top")
            y -= spacing * 0.8
        elif item.startswith("#"):
            ax.text(0.02, y, item[1:], color=UFC_BLUE,
                    fontsize=fontsize, fontweight="bold", va="top")
            y -= spacing * 0.75
        else:
            wrapped = textwrap.wrap(item.lstrip("- "), width=55)
            for i, w in enumerate(wrapped):
                prefix = "▸  " if i == 0 else "    "
                ax.text(0.04, y, prefix + w, color=GRAY_TEXT,
                        fontsize=fontsize, va="top")
                y -= lh
            y -= spacing - lh * len(wrapped)
        if y < 0.02:
            break
    return ax


def fancy_box(fig, rect, title, items, color, bg, fontsize=11):
    ax = fig.add_axes(rect)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                 boxstyle="round,pad=0.02",
                                 edgecolor=color, linewidth=2, facecolor=bg))
    ax.text(0.5, 0.90, title, color=color, fontsize=fontsize,
            fontweight="bold", ha="center", va="top")
    y = 0.70
    for item in items:
        ax.text(0.06, y, f"▸  {item}", color=GRAY_TEXT, fontsize=fontsize - 0.5, va="top")
        y -= 0.22
    return ax


# ── Dados ─────────────────────────────────────────────────────────────────────
df_dt = pd.read_csv(RESULTS_DT)
df_nb = pd.read_csv(RESULTS_NB)

TABLE = [
    ("Desktop",  "4-bit sem RAG",  4.01, 80.86, 0.822, 0.122),
    ("Desktop",  "4-bit com RAG",  4.10, 80.13, 0.858, 0.256),
    ("Desktop",  "8-bit sem RAG", 15.52, 13.16, 0.822, 0.124),
    ("Desktop",  "8-bit com RAG", 15.49, 12.66, 0.858, 0.254),
    ("Notebook", "4-bit sem RAG", 15.38, 13.94, 0.822, 0.123),
    ("Notebook", "4-bit com RAG", 15.67, 13.37, 0.858, 0.251),
    ("Notebook", "8-bit sem RAG", 35.66,  5.78, 0.822, 0.124),
    ("Notebook", "8-bit com RAG", 35.30,  5.61, 0.859, 0.257),
]

# ══════════════════════════════════════════════════════════════════════════════
# SLIDES
# ══════════════════════════════════════════════════════════════════════════════

with PdfPages(OUT_PDF) as pdf:

    # ── Slide 1: Titulo ───────────────────────────────────────────────────────
    fig = plt.figure(figsize=(SLIDE_W, SLIDE_H), facecolor=UFC_BLUE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(UFC_BLUE)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 0.008, 1, color=ORANGE, transform=ax.transAxes))
    ax.text(0.5, 0.72,
            "Avaliacao de Desempenho e Qualidade das\nRespostas de LLMs Locais Quantizados",
            color=WHITE, fontsize=22, fontweight="bold",
            ha="center", va="center", linespacing=1.4)
    ax.text(0.5, 0.53, "Um Estudo com 4-bit, 8-bit e RAG no Ollama",
            color="#A8C8F0", fontsize=15, ha="center", va="center")
    ax.plot([0.2, 0.8], [0.44, 0.44], color=ORANGE, linewidth=1.5)
    ax.text(0.5, 0.36, "Daniel Sullivan",
            color=WHITE, fontsize=13, ha="center", va="center")
    ax.text(0.5, 0.27, "Universidade Federal do Ceara — Fortaleza, CE",
            color="#A8C8F0", fontsize=11, ha="center", va="center")
    ax.text(0.5, 0.10, "2026", color=WHITE, fontsize=11,
            ha="center", va="center", alpha=0.6)
    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 2: Motivacao ────────────────────────────────────────────────────
    fig = new_slide("Motivacao")
    bullet_ax(fig, [0.03, 0.12, 0.44, 0.74], [
        "##Contexto",
        "- LLMs locais: privacidade, controle, sem APIs externas",
        "- Bilhoes de parametros -> alto custo de memoria e inferencia",
        "- Necessidade de execucao eficiente em hardware comum",
        "",
        "##Estrategias avaliadas",
        "- Quantizacao: reduz precisao numerica (4-bit vs 8-bit)",
        "  -> menos memoria, maior velocidade",
        "- RAG: recupera contexto externo e insere no prompt",
        "  -> respostas mais fundamentadas",
    ], fontsize=12)

    # Caixa azul: Pergunta Central (proporcao reduzida)
    ax2 = fig.add_axes([0.53, 0.50, 0.44, 0.36])
    ax2.set_facecolor("#E8F0FC"); ax2.set_xlim(0, 1); ax2.set_ylim(0, 1); ax2.axis("off")
    ax2.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                  boxstyle="round,pad=0.02",
                                  edgecolor=UFC_BLUE, linewidth=2, facecolor="#E8F0FC"))
    ax2.text(0.5, 0.88, "Pergunta Central", color=UFC_BLUE,
             fontsize=13, fontweight="bold", ha="center", va="top")
    ax2.text(0.5, 0.52,
             "Qual e o trade-off entre quantizacao,\nRAG e hardware em\ndesempenho e qualidade?",
             color=GRAY_TEXT, fontsize=12, ha="center", va="center", linespacing=1.45)

    # Caixa laranja: Diferencial (mais conteudo para preencher)
    ax3 = fig.add_axes([0.53, 0.12, 0.44, 0.34])
    ax3.set_facecolor("#FFF3E0"); ax3.set_xlim(0, 1); ax3.set_ylim(0, 1); ax3.axis("off")
    ax3.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                  boxstyle="round,pad=0.02",
                                  edgecolor=ORANGE, linewidth=2, facecolor="#FFF3E0"))
    ax3.text(0.5, 0.90, "Diferencial deste trabalho", color=ORANGE,
             fontsize=12, fontweight="bold", ha="center", va="top")
    for i, txt in enumerate([
        "Avaliacao conjunta: desempenho + qualidade",
        "Dois hardwares distintos (desktop e notebook)",
        "Validacao estatistica nao-parametrica",
    ]):
        ax3.text(0.06, 0.68 - i * 0.24, f"▸  {txt}",
                 color=GRAY_TEXT, fontsize=11, va="top")

    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 3: Metodologia ──────────────────────────────────────────────────
    fig = new_slide("Metodologia")
    bullet_ax(fig, [0.03, 0.12, 0.44, 0.74], [
        "##Sistema sob teste",
        "- Modelo: Llama 3.1 8B Instruct via Ollama",
        "- Versoes: 4-bit e 8-bit (quantizacao pos-treinamento)",
        "- Configuracoes: com RAG e sem RAG",
        "",
        "##Dataset: TechQA",
        "- 450 perguntas reais de suporte tecnico (IBM Technote)",
        "- Cada instancia: pergunta + documento + resposta de referencia",
        "- 3.600 execucoes: 450 x 2 x 2 x 2",
        "",
        "##Parametros fixos",
        "- Temperatura = 0   |   Max. tokens = 1.000",
        "- 1 execucao por configuracao por amostra",
    ], fontsize=12)

    # Coluna direita: spacing reduzido para caber ROUGE-L e Mann-Whitney
    bullet_ax(fig, [0.52, 0.12, 0.44, 0.74], [
        "##Metricas de desempenho",
        "- Latencia (s): tempo total por resposta",
        "- Throughput (tok/s): tokens por segundo",
        "- RAM pico (MB): psutil",
        "- VRAM pico (MB): pynvml",
        "##Metricas de qualidade",
        "- BERTScore F1: similaridade semantica",
        "- ROUGE-L F1: sobreposicao textual (LCS)",
        "##Teste estatistico",
        "- Mann-Whitney U bilateral (alfa = 0,05)",
        "- Tamanho de efeito: coeficiente r",
    ], fontsize=11, spacing=0.085)

    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 4: Planejamento do Experimento (ADS) ────────────────────────────
    fig = new_slide("Planejamento do Experimento — Projeto 2³ Fatorial")

    # Esquerda superior: SUT
    bullet_ax(fig, [0.03, 0.60, 0.44, 0.26], [
        "##Sistema sob Teste (SUT)",
        "- Llama 3.1 8B Instruct via Ollama (execucao local)",
        "- Acesso via API REST — sem GPU cloud",
    ], fontsize=12, spacing=0.14)

    # Esquerda meio: Workload
    bullet_ax(fig, [0.03, 0.40, 0.44, 0.18], [
        "##Workload",
        "- TechQA: 450 perguntas de suporte tecnico (IBM Technote)",
        "- Cada instancia: pergunta + documento + gabarito",
    ], fontsize=12, spacing=0.14)

    # Esquerda inferior: tabela de fatores e niveis
    ax_ft = fig.add_axes([0.03, 0.12, 0.44, 0.26])
    ax_ft.axis("off")
    fator_rows = [
        ["Quantizacao", "4-bit", "8-bit"],
        ["RAG",         "Sem RAG", "Com RAG"],
        ["Hardware",    "Desktop", "Notebook"],
    ]
    tbl_f = ax_ft.table(cellText=fator_rows,
                         colLabels=["Fator", "Nivel 1", "Nivel 2"],
                         loc="center", cellLoc="center")
    tbl_f.auto_set_font_size(False)
    tbl_f.set_fontsize(12)
    tbl_f.scale(1, 2.2)
    for (r, c), cell in tbl_f.get_celld().items():
        cell.set_edgecolor("#AAAAAA")
        if r == 0:
            cell.set_facecolor(UFC_BLUE)
            cell.set_text_props(color=WHITE, fontweight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#EAF0FB")
        else:
            cell.set_facecolor(WHITE)

    # Direita superior: variaveis de resposta — desempenho
    fancy_box(fig, [0.52, 0.60, 0.44, 0.26],
              "Variaveis de Resposta — Desempenho",
              ["Latencia (s)   |   Throughput (tok/s)",
               "RAM pico (MB)   |   VRAM pico (MB)"],
              UFC_BLUE, "#E8F0FC", fontsize=11)

    # Direita medio: variaveis de resposta — qualidade
    fancy_box(fig, [0.52, 0.42, 0.44, 0.16],
              "Variaveis de Resposta — Qualidade",
              ["BERTScore F1   |   ROUGE-L F1"],
              GREEN, "#E8F4E8", fontsize=11)

    # Direita inferior: parametros controlados
    bullet_ax(fig, [0.52, 0.12, 0.44, 0.28], [
        "##Parametros Controlados",
        "- Temperatura = 0 (geracao deterministica)",
        "- Max. tokens de saida = 1.000",
        "- RAG: top-3 chunks, max 300 palavras/chunk",
        "- Embedding: all-MiniLM-L6-v2 (cosseno)",
    ], fontsize=11, spacing=0.13)

    # Nota de rodape do slide: total de execucoes
    ax_fn = fig.add_axes([0.03, 0.047, 0.94, 0.058])
    ax_fn.set_facecolor(GRAY_BG); ax_fn.set_xlim(0, 1); ax_fn.set_ylim(0, 1); ax_fn.axis("off")
    ax_fn.add_patch(FancyBboxPatch((0.01, 0.05), 0.98, 0.90,
                                    boxstyle="round,pad=0.01",
                                    edgecolor="#CCCCCC", linewidth=1, facecolor=GRAY_BG))
    ax_fn.text(0.5, 0.5,
               "2^3 = 8 configuracoes  x  450 amostras  =  3.600 execucoes no total",
               color=UFC_BLUE, fontsize=11.5, fontweight="bold", ha="center", va="center")

    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 5: Ambientes + RAG ──────────────────────────────────────────────
    fig = new_slide("Ambientes de Hardware e Configuracao RAG")

    ax_tab = fig.add_axes([0.03, 0.18, 0.44, 0.66])
    ax_tab.axis("off")
    hw_rows = [
        ["Processador",  "Ryzen 7 7700X",   "i7-12700H"],
        ["Memoria RAM",  "32 GB",             "16 GB (3200 MT/s)"],
        ["GPU (VRAM)",   "NVIDIA 8 GB",       "NVIDIA 4 GB"],
        ["Armazenamento","1 TB SSD",          "477 GB SSD"],
        ["Sistema Op.",  "Windows 11 Pro",    "Windows 11 Home"],
    ]
    tbl = ax_tab.table(cellText=hw_rows,
                        colLabels=["Componente", "Desktop", "Notebook"],
                        loc="center", cellLoc="center")
    tbl.auto_set_font_size(False); tbl.set_fontsize(11); tbl.scale(1, 2.0)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor(UFC_BLUE); cell.set_text_props(color=WHITE, fontweight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#EAF0FB")
        else:
            cell.set_facecolor(WHITE)

    # Box RAG: passos com texto de uma unica linha (sem quebras forçadas)
    ax_rag = fig.add_axes([0.52, 0.18, 0.44, 0.66])
    ax_rag.set_facecolor("#E8F4E8"); ax_rag.set_xlim(0, 1); ax_rag.set_ylim(0, 1); ax_rag.axis("off")
    ax_rag.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                     boxstyle="round,pad=0.02",
                                     edgecolor=GREEN, linewidth=2, facecolor="#E8F4E8"))
    ax_rag.text(0.5, 0.92, "Configuracao RAG (controlada)",
                color=GREEN, fontsize=13, fontweight="bold", ha="center", va="top")

    steps = [
        ("1", "Segmentar documento em trechos <= 300 palavras"),
        ("2", "Calcular embeddings: all-MiniLM-L6-v2"),
        ("3", "Selecionar top-3 trechos por similaridade cosseno"),
        ("4", "Inserir trechos no prompt com a pergunta"),
    ]
    y = 0.76
    for num, desc in steps:
        ax_rag.add_patch(plt.Circle((0.09, y - 0.01), 0.055, color=GREEN, zorder=2))
        ax_rag.text(0.09, y - 0.01, num, color=WHITE,
                    fontsize=11, fontweight="bold", ha="center", va="center", zorder=3)
        ax_rag.text(0.19, y, desc, color=GRAY_TEXT, fontsize=11, va="top")
        y -= 0.20

    ax_rag.text(0.5, 0.07,
                "Recuperacao restrita ao documento da propria pergunta"
                " -> isola o efeito da adicao de contexto",
                color="#555555", fontsize=9.5, ha="center", va="bottom",
                style="italic", linespacing=1.3)

    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 6: Desempenho Desktop ───────────────────────────────────────────
    pdf_dp = FIG_DT / "panel_computational_performance.pdf"
    ok = False
    if pdf_dp.exists():
        fig = new_slide("Desempenho Computacional — Desktop")
        ok = embed_pdf_as_img(fig, pdf_dp, [0.02, 0.10, 0.96, 0.74])
        if ok:
            ax_note = fig.add_axes([0.02, 0.05, 0.96, 0.06])
            ax_note.axis("off")
            ax_note.text(0.5, 0.5,
                         "4-bit: lat. ~4 s  |  thr. ~80 tok/s  |  mem. ~7,3 GB      "
                         "8-bit: lat. ~15,5 s  |  thr. ~13 tok/s  |  mem. ~11,2 GB      "
                         "RAG: +0,09 s de latencia no 4-bit",
                         color="#555555", fontsize=10.5, ha="center", va="center")
            add_footer(fig)
            pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    if not ok:
        fig = new_slide("Desempenho Computacional — Desktop")
        configs = ["Q4", "Q4+RAG", "Q8", "Q8+RAG"]
        colors  = ["#1f77b4", "#6baed6", "#d62728", "#ff9896"]
        lat  = [4.01, 4.10, 15.52, 15.49]
        thr  = [80.86, 80.13, 13.16, 12.66]
        x = np.arange(4)
        ax1 = fig.add_axes([0.06, 0.18, 0.38, 0.62])
        ax1.bar(x, lat, color=colors); ax1.set_xticks(x); ax1.set_xticklabels(configs)
        ax1.set_title("Latencia (s)"); ax1.grid(axis="y", alpha=0.3)
        ax2 = fig.add_axes([0.55, 0.18, 0.38, 0.62])
        ax2.bar(x, thr, color=colors); ax2.set_xticks(x); ax2.set_xticklabels(configs)
        ax2.set_title("Throughput (tok/s)"); ax2.grid(axis="y", alpha=0.3)
        add_footer(fig)
        pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 7: Qualidade Desktop ────────────────────────────────────────────
    pdf_qd = FIG_DT / "panel_response_quality.pdf"
    ok = False
    if pdf_qd.exists():
        fig = new_slide("Qualidade das Respostas — Desktop")
        ok = embed_pdf_as_img(fig, pdf_qd, [0.02, 0.10, 0.96, 0.74])
        if ok:
            ax_note = fig.add_axes([0.02, 0.05, 0.96, 0.06])
            ax_note.axis("off")
            ax_note.text(0.5, 0.5,
                         "4-bit: BERTScore 0,8224->0,8580  |  ROUGE-L 0,1218->0,2559      "
                         "8-bit: BERTScore 0,8216->0,8584  |  ROUGE-L 0,1235->0,2537      "
                         "RAG impactou mais a qualidade do que a quantizacao",
                         color="#555555", fontsize=10.5, ha="center", va="center")
            add_footer(fig)
            pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    if not ok:
        fig = new_slide("Qualidade das Respostas — Desktop")
        configs = ["Q4", "Q4+RAG", "Q8", "Q8+RAG"]
        colors  = ["#1f77b4", "#6baed6", "#d62728", "#ff9896"]
        bert  = [0.8224, 0.8580, 0.8216, 0.8584]
        rouge = [0.1218, 0.2559, 0.1235, 0.2537]
        x = np.arange(4)
        ax1 = fig.add_axes([0.08, 0.20, 0.38, 0.62])
        ax1.bar(x, bert, color=colors); ax1.set_xticks(x); ax1.set_xticklabels(configs)
        ax1.set_ylim(0.78, 0.90); ax1.set_title("BERTScore F1"); ax1.grid(axis="y", alpha=0.3)
        ax2 = fig.add_axes([0.55, 0.20, 0.38, 0.62])
        ax2.bar(x, rouge, color=colors); ax2.set_xticks(x); ax2.set_xticklabels(configs)
        ax2.set_title("ROUGE-L F1"); ax2.grid(axis="y", alpha=0.3)
        add_footer(fig)
        pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 8: Notebook ─────────────────────────────────────────────────────
    pdf_np = FIG_NB / "panel_computational_performance_notebook.pdf"
    pdf_nq = FIG_NB / "panel_response_quality_notebook.pdf"
    ok = False
    if pdf_np.exists() and pdf_nq.exists():
        try:
            import fitz
            fig = new_slide("Resultados — Maquina Notebook")
            for path, rect in [(pdf_np, [0.01, 0.10, 0.49, 0.76]),
                                (pdf_nq, [0.51, 0.10, 0.49, 0.76])]:
                doc = fitz.open(str(path))
                pix = doc[0].get_pixmap(matrix=fitz.Matrix(2.5, 2.5), alpha=False)
                img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
                doc.close()
                ax = fig.add_axes(rect); ax.imshow(img); ax.axis("off")
            ax_note = fig.add_axes([0.02, 0.05, 0.96, 0.06])
            ax_note.axis("off")
            ax_note.text(0.5, 0.5,
                         "4-bit: lat.~15,4 s | thr.~13,9 tok/s    "
                         "8-bit: lat.~35,5 s | thr.~5,8 tok/s    "
                         "8-bit pressiona RAM: 2.468->6.379 MB    Qualidade: igual ao desktop",
                         color="#555555", fontsize=10.5, ha="center", va="center")
            ok = True
            add_footer(fig)
            pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)
        except Exception:
            plt.close("all")

    if not ok:
        fig = new_slide("Resultados — Maquina Notebook")
        configs = ["Q4", "Q4+RAG", "Q8", "Q8+RAG"]
        colors  = ["#1f77b4", "#6baed6", "#d62728", "#ff9896"]
        lat_nb   = [15.38, 15.67, 35.66, 35.30]
        bert_nb  = [0.8220, 0.8575, 0.8218, 0.8590]
        rouge_nb = [0.1226, 0.2514, 0.1238, 0.2566]
        x = np.arange(4)
        ax1 = fig.add_axes([0.06, 0.20, 0.27, 0.60])
        ax1.bar(x, lat_nb, color=colors); ax1.set_xticks(x); ax1.set_xticklabels(configs)
        ax1.set_title("Latencia (s)"); ax1.grid(axis="y", alpha=0.3)
        ax2 = fig.add_axes([0.38, 0.20, 0.27, 0.60])
        ax2.bar(x, bert_nb, color=colors); ax2.set_xticks(x); ax2.set_xticklabels(configs)
        ax2.set_ylim(0.78, 0.90); ax2.set_title("BERTScore F1"); ax2.grid(axis="y", alpha=0.3)
        ax3 = fig.add_axes([0.70, 0.20, 0.27, 0.60])
        ax3.bar(x, rouge_nb, color=colors); ax3.set_xticks(x); ax3.set_xticklabels(configs)
        ax3.set_title("ROUGE-L F1"); ax3.grid(axis="y", alpha=0.3)
        add_footer(fig)
        pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 9: Comparacao entre maquinas ───────────────────────────────────
    pdf_cmp = FIG_CMP / "main_comparison_panel.pdf"
    ok = False
    if pdf_cmp.exists():
        fig = new_slide("Comparacao: Desktop vs. Notebook")
        ok = embed_pdf_as_img(fig, pdf_cmp, [0.05, 0.10, 0.90, 0.76])
        if ok:
            ax_note = fig.add_axes([0.05, 0.05, 0.90, 0.06])
            ax_note.axis("off")
            ax_note.text(0.5, 0.5,
                         "Hardware impacta fortemente o desempenho (p<0,001)  "
                         "mas NAO afeta a qualidade das respostas (p>0,05)",
                         color="#555555", fontsize=11, ha="center", va="center")
            add_footer(fig)
            pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    if not ok:
        fig = new_slide("Comparacao: Desktop vs. Notebook")
        configs  = ["Q4", "Q4+RAG", "Q8", "Q8+RAG"]
        colors   = ["#1f77b4", "#6baed6", "#d62728", "#ff9896"]
        lat_all  = [[4.01,  4.10,  15.52, 15.49], [15.38, 15.67, 35.66, 35.30]]
        thr_all  = [[80.86, 80.13, 13.16, 12.66], [13.94, 13.37,  5.78,  5.61]]
        x = np.arange(2); w = 0.18
        offsets = [-1.5*w, -0.5*w, 0.5*w, 1.5*w]
        ax1 = fig.add_axes([0.06, 0.20, 0.40, 0.62])
        for i, (cfg, col, off) in enumerate(zip(configs, colors, offsets)):
            ax1.bar(x + off, [lat_all[m][i] for m in range(2)], w, color=col, label=cfg)
        ax1.set_xticks(x); ax1.set_xticklabels(["Desktop", "Notebook"])
        ax1.set_title("Latencia (s)"); ax1.legend(fontsize=9); ax1.grid(axis="y", alpha=0.3)
        ax2 = fig.add_axes([0.55, 0.20, 0.40, 0.62])
        for i, (cfg, col, off) in enumerate(zip(configs, colors, offsets)):
            ax2.bar(x + off, [thr_all[m][i] for m in range(2)], w, color=col)
        ax2.set_xticks(x); ax2.set_xticklabels(["Desktop", "Notebook"])
        ax2.set_title("Throughput (tok/s)"); ax2.grid(axis="y", alpha=0.3)
        add_footer(fig)
        pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 10: Distribuicoes (violin) — Justificativa estatistica ──────────
    pdf_vln = FIG_VLN / "violin_quantization.pdf"
    ok = False
    if pdf_vln.exists():
        fig = new_slide("Distribuicoes das Metricas — Justificativa Estatistica")
        ok = embed_pdf_as_img(fig, pdf_vln, [0.05, 0.10, 0.90, 0.74])
        if ok:
            ax_note = fig.add_axes([0.05, 0.06, 0.90, 0.06])
            ax_note.axis("off")
            ax_note.text(0.5, 0.5,
                         "Latencia: assimetria com cauda para baixo (skewness entre -1,5 e -6,5)  •  "
                         "VRAM: assimetria extrema (ate 15,7)  ->  distribuicoes nao-normais  ->  Mann-Whitney U",
                         color="#555555", fontsize=10, ha="center", va="center")
            add_footer(fig)
            pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    if not ok:
        fig = new_slide("Justificativa: Distribuicoes Nao-Normais")
        bullet_ax(fig, [0.05, 0.12, 0.88, 0.74], [
            "##Por que Mann-Whitney U?",
            "- Latencia: assimetria com cauda para baixo (skewness entre -1,5 e -6,5)",
            "- VRAM: assimetria extrema (skewness ate 15,7)",
            "- ROUGE-L com RAG: assimetria com cauda para cima (skewness aprox 1,3)",
            "- BERTScore: mais simetrico (|skew| < 0,35)",
            "",
            "##Conclusao",
            "- Distribuicoes nao-normais -> testes parametricos inadequados",
            "- Mann-Whitney U (bilateral, alfa=0,05) e o teste adequado",
            "- Tamanho de efeito: coeficiente de correlacao de postos r",
        ], fontsize=12)
        add_footer(fig)
        pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 11: Sintese – Tabela ────────────────────────────────────────────
    fig = new_slide("Sintese dos Resultados")
    ax_tab = fig.add_axes([0.04, 0.16, 0.92, 0.70])
    ax_tab.axis("off")
    formatted = []
    for r in TABLE:
        formatted.append([r[0], r[1],
                          f"{r[2]:.2f}", f"{r[3]:.2f}",
                          f"{r[4]:.3f}", f"{r[5]:.3f}"])
    col_labels = ["Maquina", "Configuracao", "Latencia (s)", "Throughput (tok/s)",
                  "BERTScore F1", "ROUGE-L F1"]
    tbl2 = ax_tab.table(cellText=formatted, colLabels=col_labels,
                         loc="center", cellLoc="center")
    tbl2.auto_set_font_size(False); tbl2.set_fontsize(11); tbl2.scale(1, 2.2)
    for (r, c), cell in tbl2.get_celld().items():
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor(UFC_BLUE); cell.set_text_props(color=WHITE, fontweight="bold")
        elif r in [1, 2, 3, 4]:
            cell.set_facecolor("#EAF0FB" if r % 2 == 1 else "#D6E4F7")
        elif r in [5, 6, 7, 8]:
            cell.set_facecolor("#FFF8E1" if r % 2 == 1 else "#FFF0C0")
    ax_note = fig.add_axes([0.04, 0.09, 0.92, 0.07])
    ax_note.axis("off")
    ax_note.text(0.01, 0.5,
                 "Quantizacao 4-bit vs 8-bit: desempenho p<0,001  •  qualidade p>0,05 (n.s.)      "
                 "RAG: qualidade p<0,001,  r~0,63 (BERTScore),  r~0,62 (ROUGE-L)",
                 color=UFC_BLUE, fontsize=11, va="center", fontweight="bold")
    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 12: Discussao – Trade-offs ──────────────────────────────────────
    fig = new_slide("Discussao — Trade-offs")

    def tradeoff_box(fig, rect, title, items, color, bg):
        ax = fig.add_axes(rect)
        ax.set_facecolor(bg); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
                                     boxstyle="round,pad=0.02",
                                     edgecolor=color, linewidth=2, facecolor=bg))
        ax.text(0.5, 0.93, title, color=color, fontsize=13,
                fontweight="bold", ha="center", va="top")
        y = 0.78
        for item in items:
            for w in textwrap.wrap(item, width=30):
                ax.text(0.07, y, f"▸ {w}" if item == w else f"  {w}",
                        color=GRAY_TEXT, fontsize=10.5, va="top")
                y -= 0.12

    tradeoff_box(fig, [0.02, 0.14, 0.30, 0.72], "Quantizacao",
                 ["4-bit: ate 4x mais rapido",
                  "4-bit: 35% menos memoria",
                  "Qualidade: sem diferenca (p>0,05)",
                  "-> 4-bit e preferivel"],
                 UFC_BLUE, "#E8F0FC")

    tradeoff_box(fig, [0.35, 0.14, 0.30, 0.72], "RAG",
                 ["ROUGE-L ~2x maior com RAG",
                  "BERTScore: +0,036 (desktop)",
                  "Custo extra: < 0,3 s latencia",
                  "Efeito grande (r~0,63)",
                  "-> RAG vale o custo"],
                 GREEN, "#E8F4E8")

    tradeoff_box(fig, [0.68, 0.14, 0.30, 0.72], "Hardware",
                 ["Desktop: ~4x mais rapido (4-bit)",
                  "8-bit no notebook: forte pressao na RAM",
                  "Qualidade: sem diferenca entre maquinas",
                  "-> Hardware limitado: use 4-bit"],
                 ORANGE, "#FFF3E0")

    ax_best = fig.add_axes([0.10, 0.04, 0.80, 0.10])
    ax_best.set_facecolor(UFC_BLUE); ax_best.set_xlim(0, 1); ax_best.set_ylim(0, 1); ax_best.axis("off")
    ax_best.add_patch(FancyBboxPatch((0.01, 0.05), 0.98, 0.90,
                                      boxstyle="round,pad=0.02",
                                      edgecolor=ORANGE, linewidth=2, facecolor=UFC_BLUE))
    ax_best.text(0.5, 0.5,
                 "Melhor compromisso:  4-bit + RAG  ->  baixo custo computacional com melhoria consistente de qualidade",
                 color=WHITE, fontsize=12, fontweight="bold", ha="center", va="center")

    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    # ── Slide 13: Conclusoes ──────────────────────────────────────────────────
    fig = new_slide("Conclusoes e Trabalhos Futuros")
    bullet_ax(fig, [0.03, 0.12, 0.50, 0.74], [
        "##Conclusoes",
        "- Quantizacao 4-bit reduz custo sem perda significativa de qualidade",
        "- RAG melhora metricas automaticas com custo adicional baixo",
        "- Hardware afeta desempenho, mas nao altera a qualidade das respostas",
        "- Configuracao 4-bit + RAG = melhor trade-off no cenario avaliado",
        "",
        "##Limitacoes",
        "- Qualidade avaliada apenas por metricas automaticas (sem avaliacao humana)",
        "- RAG controlado (1 documento por pergunta, nao uma base global)",
        "- Apenas 1 modelo avaliado (Llama 3.1 8B Instruct)",
    ], fontsize=12)
    bullet_ax(fig, [0.57, 0.12, 0.40, 0.74], [
        "##Trabalhos Futuros",
        "- Outros modelos e tamanhos de parametros",
        "- Outros niveis de quantizacao (2-bit, 3-bit)",
        "- RAG com base documental global",
        "- Avaliacao humana das respostas",
        "- Outras ferramentas de inferencia (llama.cpp, vLLM)",
    ], fontsize=12)
    ax_gh = fig.add_axes([0.57, 0.04, 0.40, 0.10])
    ax_gh.set_facecolor(GRAY_BG); ax_gh.set_xlim(0, 1); ax_gh.set_ylim(0, 1); ax_gh.axis("off")
    ax_gh.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.90,
                                    boxstyle="round,pad=0.02",
                                    edgecolor=UFC_BLUE, linewidth=1.5, facecolor=GRAY_BG))
    ax_gh.text(0.5, 0.55, "Codigo e dados disponiveis em:",
               color=GRAY_TEXT, fontsize=10, ha="center", va="center")
    ax_gh.text(0.5, 0.18, "github.com/danielsullivancl/rag-quantization-evaluation",
               color=UFC_BLUE, fontsize=9.5, ha="center", va="center", fontweight="bold")
    add_footer(fig)
    pdf.savefig(fig, bbox_inches="tight"); plt.close(fig)

    print(f"\nApresentacao gerada: {OUT_PDF}")
    print(f"  Total de slides: 13")
