"""
populate_db.py
==============
Gera 800 pedidos realistas e insere direto no MySQL.
Rode UMA VEZ depois de criar o banco pelo Workbench.

Como rodar:
    python populate_db.py
"""

import os
import random
from datetime import datetime, timedelta
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# ──────────────────────────────────────────────
#  CONFIGURAÇÃO DE PERFIS DE CLIENTES
#  Cada perfil vai gerar um padrão de compra
#  diferente, deixando a análise RFM interessante
# ──────────────────────────────────────────────
PROFILES = {
    # (qtd_clientes, min_pedidos, max_pedidos, dias_passados_min, dias_passados_max, valor_min, valor_max)
    "vip":        (15,  8, 15,   1,  60,  500, 2000),  # Compra muito, recente, alto valor
    "fiel":       (20,  5,  9,  30, 120,  200,  700),  # Frequente, valor médio
    "promissor":  (20,  2,  4,   1,  45,  300,  900),  # Recente, poucas compras ainda
    "em_risco":   (20,  4,  8, 120, 270,  150,  600),  # Sumiu mas já foi bom cliente
    "hibernando": (25,  1,  3, 270, 540,   30,  200),  # Muito tempo sem comprar, baixo valor
}

TODAY = datetime.today()


def random_date(days_min: int, days_max: int) -> str:
    """Gera uma data aleatória dentro de uma janela de dias atrás."""
    offset = random.randint(days_min, days_max)
    return (TODAY - timedelta(days=offset)).strftime("%Y-%m-%d")


def generate_records() -> list[tuple]:
    """Gera todos os registros (id_cliente, data_compra, valor_total)."""
    records = []
    client_counter = 1

    for profile, (n_clients, min_p, max_p, d_min, d_max, v_min, v_max) in PROFILES.items():
        for _ in range(n_clients):
            client_id = f"CLI_{client_counter:03d}"
            n_orders  = random.randint(min_p, max_p)

            for _ in range(n_orders):
                date  = random_date(d_min, d_max)
                value = round(random.uniform(v_min, v_max), 2)
                records.append((client_id, date, value))

            client_counter += 1

    random.shuffle(records)   # Embaralha para parecer dados reais
    return records


def insert_records(records: list[tuple]):
    """Conecta ao MySQL e insere todos os registros."""
    conn = mysql.connector.connect(
        host     = os.getenv("DB_HOST"),
        user     = os.getenv("DB_USER"),
        password = os.getenv("DB_PASS"),
        database = os.getenv("DB_NAME"),
    )
    cursor = conn.cursor()

    sql = "INSERT INTO pedidos (id_cliente, data_compra, valor_total) VALUES (%s, %s, %s)"

    cursor.executemany(sql, records)   # Insere tudo de uma vez (muito mais rápido)
    conn.commit()

    print(f"✅ {cursor.rowcount} registros inseridos com sucesso!")
    cursor.close()
    conn.close()


if __name__ == "__main__":
    print("🔄 Gerando dados...")
    records = generate_records()
    print(f"   → {len(records)} pedidos gerados para {sum(p[0] for p in PROFILES.values())} clientes")

    print("🔌 Conectando ao banco...")
    insert_records(records)
    print("🎉 Banco populado! Agora rode: python main.py")
