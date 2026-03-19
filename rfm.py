"""
rfm.py
======
Lógica de negócio: calcula métricas RFM e segmenta clientes.
"""

import pandas as pd
from datetime import datetime


def calculate_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """
    Recebe DataFrame de pedidos e calcula as 3 métricas por cliente.

    Recência  → dias desde a última compra      (menor = melhor)
    Frequência → total de pedidos realizados     (maior = melhor)
    Valor      → soma total gasta                (maior = melhor)
    """
    reference_date = datetime.now()

    rfm = df.groupby("id_cliente").agg(
        Recencia   = ("data_compra", lambda x: (reference_date - x.max()).days),
        Frequencia = ("data_compra", "count"),
        Valor      = ("valor_total", "sum"),
    ).reset_index()

    return rfm


def score_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    """
    Pontua cada métrica de 1 a 3 usando quartis, soma as pontuações
    e classifica cada cliente no seu segmento de negócio.
    """

    # Recência: invertida — quem comprou MAIS RECENTE leva nota MAIOR
    rfm["R_Score"] = pd.qcut(
        rfm["Recencia"], q=3, labels=[3, 2, 1]
    ).astype(int)

    # Frequência e Valor: maior → melhor → nota maior
    rfm["F_Score"] = pd.qcut(
        rfm["Frequencia"].rank(method="first"), q=3, labels=[1, 2, 3]
    ).astype(int)

    rfm["V_Score"] = pd.qcut(
        rfm["Valor"].rank(method="first"), q=3, labels=[1, 2, 3]
    ).astype(int)

    rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["V_Score"]

    def classify(row):
        r, f, score = row["R_Score"], row["F_Score"], row["RFM_Score"]
        if score >= 8:                    return "VIP"
        if r >= 2 and f == 1:             return "Promissor"
        if f >= 2 and r >= 2:             return "Fiel"
        if r == 1 and score >= 5:         return "Em Risco"
        return "Hibernando"

    rfm["Segmento"] = rfm.apply(classify, axis=1)
    return rfm
