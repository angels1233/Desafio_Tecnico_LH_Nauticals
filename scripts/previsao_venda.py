import psycopg2
import os
from sklearn.metrics import mean_absolute_error
from dotenv import load_dotenv

load_dotenv()

db_config = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

dataset = "dataset_previsao_bussola"

def carregar_dados():
    connection = psycopg2.connect(**db_config)

    query = f"""SELECT
                    mes,
                    product_variant_id,
                    sku,
                    quantidade_vendida
                FROM {dataset}
                ORDER BY product_variant_id, mes;
            """

    with connection.cursor() as cursor:
        cursor.execute(query)
        dados = cursor.fetchall()
    connection.close()

    return dados

def organizar_dados(dados):
    variantes = {}

    for mes,variant_id, sku, quantidade in dados:
        if variant_id not in variantes:
            variantes[variant_id] = {"sku": sku, "vendas": {}}
        variantes[variant_id]["vendas"][mes] = float(quantidade)

    return variantes

def gerar_previsao(vendas):
    historico = vendas.copy()
    previsoes = []

    for _ in range(3):
        ultimos_3 = historico[-3:]

        previsao = sum(ultimos_3)/3

        previsoes.append(previsao)

        # Onde a previsão faz parte do histórico para calcular o próximo mês.
        historico.append(previsao)

    return previsoes


def processar_variante(variant_id, dados):
    vendas= dados["vendas"]

    treino = [quantidade for mes, quantidade in vendas.items() if mes.year <= 2025]

    teste = [quantidade for mes, quantidade in vendas.items() if mes.year == 2026 and mes.month <= 3]

    if len(treino) < 3:
        raise ValueError(f"Variante {variant_id} possui menos de 3 meses de histórico.")

    if len(teste) != 3:
        raise ValueError(f"Variante {variant_id} não possui os 3 meses do preíodo de teste")

    previsoes = gerar_previsao(treino)
    mae = mean_absolute_error(teste, previsoes)

    return previsoes, teste, mae

def main():
    total_previsoes = 0

    print("Carregando dados do PostgreSQL...")

    dados = carregar_dados()

    print(f"Registros carregados: {len(dados)}")

    variantes = organizar_dados(dados)

    print(f"Variantes encontradas: {len(variantes)}")

    print("\n" + "-" * 50)
    print("Previsão de demanda - Bússola de bordo 702")
    print("\n" + "-" * 50)

    for variant_id, dados_variante in variantes.items():

        previsoes, reais, mae = processar_variante(variant_id, dados_variante)

        total_previsoes += sum(previsoes)

        print(f"\nVariante: {variant_id}")
        print(f"SKU: {dados_variante["sku"]}")

        print(f"\nMês         Real     Previsão")
        print("-" * 30)

        meses = ["Jan/2026", "Fev/2026", "Mar/2026"]

        for mes, real, previsao in zip(meses, reais, previsoes):
            print(f"{mes:<10} {real:>6.2f} {previsao:>8.2f}")

        print(f"\nMAE: {mae:.2f}")

    print("\n" + "-" * 50)
    print(f"Previsão total para o 1º trimestre de 2026: {round(total_previsoes)} unidades")
    print("-" * 50)

if __name__ == "__main__":
    main()
