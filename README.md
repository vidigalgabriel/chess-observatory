# Chess Opening Observatory

Análise estatística e histórica da evolução das aberturas de xadrez entre 1850 e 2026, utilizando milhões de partidas reais de torneios e competições presenciais (OTB).

O projeto investiga como as preferências dos jogadores mudaram ao longo das décadas, comparando a popularidade das aberturas, o desempenho das peças brancas e a frequência de empates.

## Visão geral

O Chess Opening Observatory processa aproximadamente **5,5 milhões de partidas** e transforma os registros em análises estatísticas e visualizações interativas.

O projeto utiliza Python para processamento, DuckDB para consultas analíticas, Parquet para armazenamento eficiente e Streamlit para disponibilizar os resultados em um dashboard interativo.

## Dashboard

O dashboard permite explorar diferentes grupos de aberturas, selecionar períodos históricos e alternar entre três indicadores estatísticos:

- **Popularidade:** percentual de partidas da categoria dentro do respectivo grupo de comparação.
- **White Score:** pontuação das brancas, considerando vitória como 1 ponto e empate como 0,5 ponto.
- **Draw Rate:** percentual de partidas que terminaram empatadas.

## Análises disponíveis

O projeto contempla os seguintes comparativos:

1. Primeiros lances: 1.e4, 1.d4, 1.c4, 1.Nf3 e outros.
2. Respostas a 1.e4.
3. Respostas e principais defesas contra 1.d4.
4. Respostas a 1.c4.
5. Respostas a 1.Nf3.
6. Principais variantes da Defesa Siciliana.
7. Principais variantes da Defesa Francesa.
8. Principais variantes da Defesa Caro-Kann.
9. Aberturas após 1.e4 e5.
10. Principais aberturas e defesas iniciadas por 1.d4.

As análises são apresentadas por década, permitindo observar tendências e mudanças históricas.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| python-chess | Leitura e processamento de partidas PGN |
| DuckDB | Consultas e agregações analíticas |
| Pandas | Manipulação de dados |
| PyArrow / Parquet | Armazenamento dos dados processados |
| Plotly | Visualizações interativas |
| Streamlit | Dashboard |
| Git / GitHub | Controle de versão |

## Fonte de dados

A principal fonte utilizada é a **Lumbra's Gigabase — TrustedIdentity**, contendo partidas de xadrez presenciais de diferentes períodos históricos.

Os registros foram processados e convertidos para arquivos Parquet, permitindo consultas eficientes sem a necessidade de carregar toda a base original em memória.

Também foi utilizada a referência de aberturas do projeto [Lichess Chess Openings](https://github.com/lichess-org/chess-openings), como apoio à identificação e classificação das linhas de abertura.

Os arquivos PGN originais não fazem parte do repositório.

## Arquitetura do projeto

```text
chess-observatory/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── aggregated/
│
├── notebooks/
│
├── src/
│   ├── ingestion/
│   ├── processing/
│   ├── classification/
│   ├── analytics/
│   └── database/
│
├── dashboard/
│   ├── app.py
│   └── pages/
│
├── tests/
│
├── .gitignore
└── README.md
```

### Fluxo de processamento

1. Leitura das partidas PGN.
2. Extração dos metadados e movimentos.
3. Conversão dos movimentos para notação UCI.
4. Armazenamento dos dados processados em Parquet.
5. Identificação das sequências de abertura.
6. Agregação estatística por década e categoria.
7. Geração dos dados consolidados.
8. Exibição dos resultados no dashboard.

## Como executar

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/chess-observatory.git

cd chess-observatory
```

Substitua `SEU_USUARIO` pelo seu usuário do GitHub.

### 2. Criar ambiente virtual

```bash
python -m venv .venv
```

Linux:

```bash
source .venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install python-chess pandas duckdb pyarrow plotly streamlit jupyter tqdm
```

### 4. Disponibilizar os dados

Os arquivos de dados originais e processados não são distribuídos pelo repositório.

Para reproduzir o projeto, disponibilize a base PGN original localmente e execute os scripts de ingestão e processamento correspondentes.

### 5. Executar o dashboard

Com os arquivos agregados disponíveis em `data/aggregated/`, execute:

```bash
streamlit run dashboard/app.py
```

O dashboard estará disponível em:

```text
http://localhost:8501
```

## Considerações metodológicas

- As análises são agrupadas por década.
- Os resultados consideram vitórias das brancas, vitórias das negras e empates.
- A popularidade é calculada em relação ao grupo de comparação correspondente.
- As estatísticas representam as partidas presentes na base utilizada, não necessariamente toda a atividade enxadrística mundial.
- A classificação das variantes depende das sequências de movimentos identificadas e das referências utilizadas.
- A quantidade de partidas disponíveis varia significativamente entre os períodos históricos.

Os resultados devem ser interpretados considerando a distribuição desigual de partidas entre décadas e as limitações inerentes aos registros históricos.

## Objetivos do projeto

O Chess Opening Observatory foi desenvolvido como projeto pessoal de análise de dados, combinando engenharia de dados, processamento de informação, estatística e visualização interativa.

O objetivo é investigar a evolução histórica da teoria e das preferências de abertura no xadrez por meio de dados reais.

---

**Chess Opening Observatory**  
Historical Chess Opening Analysis | 1850–2026