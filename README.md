# Desafio Técnico — LH Nauticals

Projeto desenvolvido como parte do desafio técnico da LH Nauticals, com foco na análise de dados de vendas, previsão de demanda e recomendação de produtos.

## Sobre o projeto

O trabalho utiliza dados de clientes, pedidos, produtos, vendas e estoque para gerar análises que podem apoiar decisões comerciais e operacionais.

A primeira etapa envolveu a organização dos dados em PostgreSQL e a criação das estruturas necessárias para trabalhar com os arquivos fornecidos.

Depois, foi desenvolvido um dashboard no Power BI para acompanhar os principais indicadores da operação, incluindo faturamento, pedidos, clientes e itens vendidos, além de análises por produto, categoria e período.

Também foram desenvolvidas duas soluções em Python:

* **Previsão de demanda:** utilização de um modelo baseline baseado na média dos três últimos meses para estimar as vendas da "Bússola de Bordo 702", com avaliação utilizando MAE e separação entre treinamento e teste para evitar data leakage.
* **Sistema de recomendação:** criação de uma matriz cliente × produto e cálculo da similaridade de cosseno para identificar produtos com comportamento de compra semelhante ao "Motor de Popa 1949".

## Tecnologias utilizadas

* Python
* Pandas
* NumPy
* Scikit-learn
* PostgreSQL
* Docker
* Power BI
* SQL
* Git/GitHub

## Estrutura do projeto

```text
├── doc/             # Documentação e materiais complementares
├── powerbi/          # Dashboard desenvolvido no Power BI
├── queries/         # Consultas SQL utilizadas no projeto
├── respostas/       # Respostas das questões do desafio
├── scripts/         # Scripts Python e demais códigos
├── schema.sql        # Estrutura do banco de dados
├── docker-compose.yml
├── requirements.txt
└── README.md
```

Os dados originais utilizados no desafio não estão incluídos no repositório.

## Dashboard

O dashboard foi desenvolvido no Power BI com foco em três perspectivas principais:

* Visão geral dos resultados;
* Análise de produtos e categorias;
* Análise de clientes e comportamento de compra.

Os filtros permitem explorar os indicadores por diferentes períodos e dimensões.

## Previsão de demanda

A previsão foi realizada individualmente para as variantes da "Bússola de Bordo 702".

O treinamento utiliza os dados disponíveis até dezembro de 2025. O primeiro trimestre de 2026 foi reservado para avaliação.

Para evitar o uso de informações futuras, as previsões foram realizadas de forma sequencial. A previsão de um mês é utilizada como entrada para calcular o mês seguinte, enquanto os valores reais são utilizados somente posteriormente para avaliar o desempenho.

## Sistema de recomendação

O sistema de recomendação utiliza o histórico de compras dos clientes.

Foi criada uma matriz de interação cliente × produto, onde:

* `1` indica que o cliente comprou o produto;
* `0` indica que não comprou.

A partir dessa matriz foi calculada a similaridade de cosseno entre os produtos. O resultado é utilizado para encontrar os cinco produtos mais similares ao "Motor de Popa 1949".

## Observações

Durante a análise foram encontradas algumas inconsistências nos dados fornecidos, como registros com nomenclaturas fora do padrão. Como o desafio não permitia alterar os dados originais, esses registros foram mantidos e apenas considerados durante a análise.

## Relatório

Um relatório complementar com o contexto do projeto, principais análises e soluções desenvolvidas está disponível na pasta `doc/`.

---

Desenvolvido por **Mateus Moura**.
