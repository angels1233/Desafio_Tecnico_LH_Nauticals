import psycopg2
import pandas as pd
import os
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv

load_dotenv()

db_config = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

def carregar_dados():
    connection = psycopg2.connect(**db_config)

    query ="""SELECT DISTINCT
                o.customer_id,
                p.id AS product_id,
                p.name AS product_name
            FROM orders o
            JOIN order_items oi
                ON oi.order_id = o.id
            JOIN product_variants pv
                ON pv.id = oi.product_variant_id
            JOIN products p
                ON p.id = pv.product_id;
           """
    dados = pd.read_sql(query, connection)

    connection.close()

    return dados

def criar_matriz_interacao(dados):
    matriz = pd.crosstab(dados["customer_id"], dados["product_id"])

    matriz = (matriz > 0).astype(int)

    return matriz

def calcular_similaridade(matriz):
    similaridade = cosine_similarity(matriz.T)

    return pd.DataFrame(similaridade, index= matriz.columns, columns= matriz.columns)

def gerar_ranking(dados, matriz_similaridade, nome_produto):
    produtos = dados[["product_id", "product_name"]].drop_duplicates()

    produto = produtos[produtos["product_name"] == nome_produto]

    if produto.empty:
        raise ValueError(f"Produto '{nome_produto}' não encontrado.")

    product_id = produto.iloc[0]["product_id"]

    ranking = matriz_similaridade[product_id].sort_values(ascending=False)
    ranking = ranking.drop(product_id)
    ranking = ranking.head(5)
    ranking = ranking.reset_index()
    ranking.columns = ["product_id", "similaridade"]
    ranking = ranking.merge(produtos, on="product_id")

    return ranking[["product_name", "similaridade"]]

def main():
    print("Carregando dados...")

    dados = carregar_dados()

    print(f"Registros de compra: {len(dados)}")

    matriz = criar_matriz_interacao(dados)

    print(f"Clientes: {matriz.shape[0]}")
    print(f"Produtos: {matriz.shape[1]}")

    similaridade = calcular_similaridade(matriz)

    ranking = gerar_ranking(dados, similaridade, "Motor de Popa 1949")

    for _, produto in ranking.iterrows():
        print(f"{produto["product_name"]:<40}  {produto["similaridade"]:.4f}")


if __name__ == "__main__":
    main()