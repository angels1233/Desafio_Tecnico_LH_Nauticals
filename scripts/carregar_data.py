import csv
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

db_config = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

csv_path = "nautical_csv"
schema_file = "schema.sql"


def get_table_name(filename):
    # Pega o nome do aquivo
    return os.path.splitext(filename)[0]

def get_csv_files():

    if not os.path.isdir(csv_path):
        raise FileNotFoundError(f"Pasta não encontrada: {csv_path}")

    csv_files = sorted(filename for filename in os.listdir(csv_path) if filename.lower().endswith(".csv"))

    if not csv_files:
        raise FileNotFoundError(f"Nenhum arquivo csv encontrado na pasta: {csv_path}")

    return csv_files

def recreate_schema(connection, csv_files):

    print("Removendo tabelas existentes...")

    with connection.cursor() as cursor:

        for filename in csv_files:
            table_name = get_table_name(filename)

            cursor.execute(f'DROP TABLE IF EXISTS "{table_name}" CASCADE;')

            print(f" {table_name}")

    print("Executando schema.sql...")

    if not os.path.isfile(schema_file):
        raise FileNotFoundError(f"Arquivo '{schema_file}' não encontrado.")

    with open(schema_file, "r", encoding="utf-8-sig") as file:
        schema_sql = file.read()

    with connection.cursor() as cursor:
        cursor.execute(schema_sql)

    print("Schema criado com sucesso.")

def load_csvs(connection, csv_files):

    for filename in csv_files:

        filepath = os.path.join(csv_path,filename)

        table_name = get_table_name(filename)
        print(f"Carregando: {filename}")

        with open(filepath, "r", encoding = "utf-8-sig", newline = "") as file:

            reader = csv.reader(file)
            columns = next(reader)
            column_names = ", ".join(f'"{column}"' for column in columns)

            query = f"""COPY {table_name} ({column_names})
                        FROM STDIN
                        WITH (FORMAT CSV, HEADER FALSE)
                    """

            with connection.cursor() as cursor:
                cursor.copy_expert(query, file)

        print(f" Tabela '{table_name}' carregada.")


def main():

    csv_files = get_csv_files()

    print(f"CSV encontrados: {len(csv_files)}")
    print("\n Conectando ao PostgreSQL...")

    connection = psycopg2.connect(**db_config)

    print("Conexão realizada com sucesso.")

    try:
        recreate_schema(connection, csv_files)

        load_csvs(connection, csv_files)

        connection.commit()

        print("\n---------------------------------------------------------")
        print("Carregamento concluído com sucesso!")
        print("---------------------------------------------------------")
        print(f"Arquivos carregados: {len(csv_files)}")

    except Exception as error:

        connection.rollback()

        print("\n---------------------------------------------------------")
        print("ERRO DURANTE O CARREGAMENTO")
        print("---------------------------------------------------------")
        print(f"Datalhes: {error}")
        print("Todas as alterações foram desfeitas.")

        raise

    finally:

        connection.close()
        print("Conexão encerrada.")

if __name__ == "__main__":
    main()