"""
database.py
===========
Gerencia toda a comunicação com o banco MySQL.
Lê as credenciais do arquivo .env — nunca hardcoded.
"""

import os
import mysql.connector
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Cria e retorna uma conexão autenticada com o MySQL."""
    return mysql.connector.connect(
        host     = os.getenv("DB_HOST"),
        user     = os.getenv("DB_USER"),
        password = os.getenv("DB_PASS"),
        database = os.getenv("DB_NAME"),
    )


def fetch_orders() -> pd.DataFrame:
    """
    Busca todos os pedidos e retorna como DataFrame pandas.
    Garante que data_compra seja datetime para cálculos de recência.
    """
    query = """
        SELECT id_cliente, data_compra, valor_total
        FROM   pedidos
        ORDER  BY data_compra DESC
    """
    conn = get_connection()
    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    df["data_compra"] = pd.to_datetime(df["data_compra"])
    return df
