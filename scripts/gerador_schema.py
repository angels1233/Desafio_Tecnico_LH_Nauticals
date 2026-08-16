import csv
import os
from datetime import datetime

csv_path = "nautical_csv"
output_file = "schema.sql"
sample_size = 50

def is_boolean(value):
    # Verifica se é boolean verificando se tem True ou False
    return value.lower() in ("true", "false")

def is_integer(value):
    # Verifica se é inteiro atrevez da conversão pra int
    try:
        int(value)
        return True
    except ValueError:
        return False

def is_numeric(value):
    # Verifica se é numeric atravez da conversão para float
    try:
        float(value)
        return True
    except ValueError:
        return False

def is_timestamp(value):
    # Verifica se é timestamp se for de acordo com o modelo padrão
    try:
        datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False

def is_date(value):
    # Verifica se é date se for de acordo com o modelo padrão
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def teste_column_type(column, values):
    # Remove os valores vazios
    values = [value.strip() for value in values if value is not None and value.strip() != ""]

    if not values:
        if column.endswith("_id"):
            return "INTEGER"
        return "TEXT"

    if all(is_boolean(value) for value in values):
        return "BOOLEAN"

    if all(is_timestamp(value) for value in values):
            return "TIMESTAMP"

    if all(is_date(value) for value in values):
            return "DATE"

    if all(is_integer(value) for value in values):
            if all(len(value) <= 10 for value in values):
                return "INTEGER"
            return "TEXT"

    if all(is_numeric(value) for value in values):
            return "NUMERIC"

    return "TEXT"

def get_table_name(filename):
    # Pega somente o nome do arquivo sem o .csv
    return os.path.splitext(filename)[0]

def process_csv(filepath):

    with open(filepath, "r", encoding = "utf-8-sig", newline = "") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError("O arquivo não possui cabeçalho válido")

        columns = reader.fieldnames
        rows = []

        for row in reader:
            rows.append(row)

            if len(rows) == sample_size:
                break

    column_types = {}

    for column in columns:
        values = [row.get(column,"") for row in rows]

        column_types[column] = teste_column_type(column, values)

    return columns, column_types

def generate_create_table(filename):

    filepath = os.path.join(csv_path, filename)

    columns, column_types = process_csv(filepath)

    table_name = get_table_name(filename)

    column_definitions = []

    for column in columns:
        column_definition = (f"{column} {column_types[column]}")

        if column == "id":
            column_definition += " PRIMARY KEY"

        column_definitions.append(column_definition)
    
    sql = [f"-- Tabela criada do arquivo {filename}",
           f"CREATE TABLE {table_name} (",
           ",\n".join(column_definitions),
           ");",
           ""
           ]

    return "\n".join(sql)

def generate_foreign_keys(csv_files):

    tables = {get_table_name(filename) for filename in csv_files}
    foreign_keys = []

    for filename in csv_files:
        table_name = get_table_name(filename)
        columns, _ = process_csv(os.path.join(csv_path, filename))

        for column in columns:

            if not column.endswith("_id"):
                continue
            prefix = column[:-3]
            referenced_table = prefix + "s"
            if referenced_table not in tables and prefix.endswith("y"):
                referenced_table = prefix[:-1] + "ies"
            #não cria fk com relação com a mesma tabela
            if referenced_table == table_name:
                continue
            #não cria se a tabela não existe
            if referenced_table not in tables:
                continue

            foreign_keys.append(f"ALTER TABLE {table_name} "
                                f"ADD FOREIGN KEY ({column}) "
                                f"REFERENCES {referenced_table}(id) "
                                f"DEFERRABLE INITIALLY DEFERRED;")

    return foreign_keys

def generate_schema():

    if not os.path.isdir(csv_path):
        raise FileNotFoundError(f"Pasta não encontrada: '{csv_path}'")

    csv_files = sorted(filename for filename in os.listdir(csv_path) if filename.lower().endswith(".csv"))

    if not csv_files:
        raise FileNotFoundError(f"Nenhum arquivo csv encontrado na pasta '{csv_path}'.")

    statements = []

    for filename in csv_files:
        print(f"Processando: {filename}")

        try:
            create_table = generate_create_table(filename)
            statements.append(create_table)

        except Exception as error:
            raise RuntimeError(f"Error ao processar '{filename}': {error}") from error

    foreign_keys = generate_foreign_keys(csv_files)

    statements.append("-- FOREIGN KEYS")
    statements.extend(foreign_keys)

    with open(output_file, "w", encoding= "utf-8") as file:
        file.write("\n".join(statements))

    print("\nSchema criado com sucesso!")
    print(f"Arquivo: {output_file}")
    print(f"Tabelas criadas: {len(csv_files)}")
    print(f"Foreign keys criadas: {len(foreign_keys)}")


if __name__ == "__main__":
    generate_schema()