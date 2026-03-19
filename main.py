"""
main.py
=======
Orquestrador do pipeline RFM. Rode depois de popular o banco.

    python main.py
"""

from database  import fetch_orders
from rfm       import calculate_rfm, score_rfm
from visualize import plot_treemap, plot_scatter


def main():
    print("\n" + "═" * 52)
    print("   📊  ANÁLISE RFM — PIPELINE COMPLETO")
    print("═" * 52)

    # 1 ── Busca dados do MySQL
    print("\n🔌  Conectando ao banco de dados...")
    df = fetch_orders()
    print(f"    ✅ {len(df)} pedidos | {df['id_cliente'].nunique()} clientes únicos")

    # 2 ── Calcula métricas
    print("\n🧮  Calculando Recência, Frequência e Valor...")
    rfm = calculate_rfm(df)

    # 3 ── Pontua e segmenta
    print("🏷️   Aplicando scores e segmentando clientes...")
    rfm = score_rfm(rfm)

    # 4 ── Resumo no terminal
    print("\n" + "─" * 52)
    print("  SEGMENTO          CLIENTES    RECEITA TOTAL")
    print("─" * 52)
    resumo = (
        rfm.groupby("Segmento")
        .agg(Clientes=("id_cliente", "count"), Receita=("Valor", "sum"))
        .reset_index()
        .sort_values("Receita", ascending=False)
    )
    for _, r in resumo.iterrows():
        print(f"  {r['Segmento']:<18} {r['Clientes']:>5}     R$ {r['Receita']:>10,.2f}")
    print("─" * 52)

    # 5 ── Tabela RFM completa
    print("\n📄  TOP 15 CLIENTES POR SCORE RFM:")
    top = (
        rfm[["id_cliente", "Recencia", "Frequencia", "Valor", "RFM_Score", "Segmento"]]
        .sort_values("RFM_Score", ascending=False)
        .head(15)
    )
    print(top.to_string(index=False))

    # 6 ── Gráficos
    print("\n🎨  Gerando visualizações profissionais...")
    plot_treemap(rfm)
    plot_scatter(rfm)

    print("\n✅  Pipeline concluído! Gráficos salvos como PNG.")
    print("═" * 52 + "\n")


if __name__ == "__main__":
    main()
