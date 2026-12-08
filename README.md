# Chess Opening Observatory

**Chess Opening Observatory** is a data analysis project focused on the historical evolution of chess openings and the playing styles of World Chess Champions.

The project analyzes chess games from 1850 to 2026, exploring opening popularity, player performance, and changes in opening repertoires over time.

The application provides an interactive dashboard built with Streamlit and Plotly.

## Features

### 1. Historical Opening Analysis

Analysis of chess openings using the Lumbra's Gigabase dataset.

Available analyses include:

- First move popularity (1.e4, 1.d4, 1.c4, 1.Nf3, etc.).
- Responses to 1.e4 and 1.d4.
- Sicilian Defense variations.
- French Defense variations.
- Caro-Kann Defense variations.
- Open games and closed games.
- Evolution of opening popularity over time.
- Results and performance statistics.

Available metrics:

- **Popularity:** percentage of games featuring a particular move or opening.
- **White Score:** average score from White's perspective.
- **Draw Rate:** percentage of drawn games.

### 2. World Champions Analysis

A dedicated section for analyzing the opening repertoires and performance of 16 World Chess Champions, from Wilhelm Steinitz to Magnus Carlsen.

Players included:

- Wilhelm Steinitz
- Emanuel Lasker
- José Raúl Capablanca
- Alexander Alekhine
- Max Euwe
- Mikhail Botvinnik
- Vasily Smyslov
- Mikhail Tal
- Tigran Petrosian
- Boris Spassky
- Bobby Fischer
- Anatoly Karpov
- Garry Kasparov
- Vladimir Kramnik
- Viswanathan Anand
- Magnus Carlsen

The player analysis includes:

- Opening repertoire as White.
- Opening repertoire as Black.
- Frequency of first moves by age.
- Responses to specific opponent openings.
- Win Rate and Draw Rate by age.
- Opening popularity throughout a player's career.
- Direct comparisons between multiple champions.

#### Separate analysis by color

White and Black repertoires are analyzed independently.

**White:**
- 1.e4
- 1.d4
- 1.Nf3
- 1.c4
- Other moves

**Black:**
- Responses to 1.e4: 1...e5, 1...c5, 1...c6, 1...e6, and others.
- Responses to 1.d4: 1...d5, 1...Nf6, 1...e6, 1...f5, 1...g6, and others.
- Responses to 1.c4: 1...e5, 1...c5, 1...Nf6, 1...e6, 1...g6, and others.

#### Age-based analysis

Player statistics are organized by completed years of age.

Each point in the age-based charts represents one year of a player's life, allowing the analysis of changes in opening preferences throughout their careers.

#### Champion comparison

Users can select multiple champions and compare one specific opening at a time.

This avoids overcrowded charts and makes it easier to identify differences in opening preferences between players.

Available comparison metrics:

- Popularity
- Win Rate
- Draw Rate

## Data Sources

### Lumbra's Gigabase

Used for the general historical opening analysis.

The dataset contains approximately **5.5 million chess games** in PGN format.

Games are processed into Parquet files for efficient analytical queries.

### PGN Mentor

Used exclusively for the individual World Champions analysis.

Individual PGN collections are used to identify each champion's games, opening repertoire, results, and age at the time of each game.

The processed player dataset contains approximately **37,807 identified games across 16 champions**.

## Technologies

- **Python** — Main programming language.
- **python-chess** — PGN parsing and chess move processing.
- **Pandas** — Data manipulation and analysis.
- **DuckDB** — Analytical database queries.
- **PyArrow / Parquet** — Columnar data storage.
- **Plotly** — Interactive charts and visualizations.
- **Streamlit** — Interactive web dashboard.
- **Jupyter Notebook** — Exploratory data analysis.

## Project Structure

```text
chess-observatory/
│
├── dashboard/
│   ├── app.py
│   └── pages/
│       └── 2_Player_Analysis.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── aggregated/
│   └── players/
│       └── processed/
│
├── notebooks/
│
├── src/
│   ├── ingestion/
│   ├── processing/
│   │   └── process_player_games.py
│   ├── classification/
│   ├── analytics/
│   └── database/
│
├── tests/
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/vidigalgabriel/chess-observatory.git
cd chess-observatory
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Data Processing

### World Champions

Place the individual PGN files in:

```text
data/players/
```

Process the games:

```bash
python src/processing/process_player_games.py
```

Validate the processed player data:

```bash
python src/analytics/validate_player_data.py
```

Processed Parquet files are saved in:

```text
data/players/processed/
```

### Historical Opening Dataset

The historical dataset is processed separately from the individual player collections.

The general pipeline includes PGN ingestion, processing, opening classification, and analytical aggregation.

## Running the Dashboard

Start the Streamlit application:

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## Methodology and Limitations

- Opening popularity is calculated from the games available in each dataset.
- White and Black repertoires are analyzed independently.
- Player results are calculated from the champion's perspective.
- Age-based statistics use the player's completed age in years.
- Some historical PGN records contain incomplete dates. Approximate dates are marked with a precision field (`year`, `month`, or `day`).
- Age-based analyses should be interpreted with caution when dates have only year or month precision.
- Player collections come from different PGN sources and may contain incomplete records or differences in metadata.
- Opening classifications depend on the available move sequences and classification reference.
- The datasets are not necessarily representative of every competitive chess game played throughout history.

## Project Goal

The goal of Chess Opening Observatory is to explore how chess openings have evolved throughout history and how the repertoires of the world's strongest players have changed over their careers.

By combining large-scale historical game analysis with individual champion statistics, the project provides an interactive way to investigate chess opening trends and playing styles.