# ♟ Chess Opening Observatory

**Chess Opening Observatory** is a data analysis project focused on the historical evolution of chess openings and the playing styles of World Chess Champions.

The project analyzes over-the-board (OTB) chess games from **1850 to 2026**, exploring opening popularity, player performance, and changes in opening repertoires over time.

The application provides an interactive multi-page dashboard built with **Streamlit** and **Plotly**, featuring a top navigation bar and a dark analytical theme.

---

## Features

### 1. Home Overview (`dashboard/app.py`)

- High-level overview of the observatory, historical coverage, and available studies.
- Quick navigation cards to the Historical Opening Analysis and World Champions Analysis.
- **1.e4 vs. 1.d4 over time:** historical popularity comparison between the two main first moves.
- **Games per decade:** distribution of classified games across decades in the aggregated dataset.

### 2. Historical Opening Analysis (`dashboard/pages/1_Opening_Analysis.py`)

Analysis of chess openings across 10 thematic studies using the **Lumbra's Gigabase** dataset:

- First move popularity (`1.e4`, `1.d4`, `1.c4`, `1.Nf3`, etc.).
- Responses to `1.e4`, `1.d4`, `1.c4` (English), and `1.Nf3` (Réti).
- Sicilian Defense, French Defense, and Caro-Kann Defense variations.
- Open games (`1.e4 e5`) and Queen's Pawn openings (`1.d4`).

Available views and metrics:

- **Trends:** line charts (with optional smoothing), heatmaps, and 100% stacked participation charts.
- **Decade in Focus:** horizontal ranking and popularity-vs-score bubble chart for a selected decade.
- **Results:** weighted breakdown of White wins, draws, and Black wins by variation and across decades.
- **Summary & Export:** consolidated table with trend sparklines and CSV export.
- **Metrics:** **Popularity**, **White Score** (1 for win, 0.5 for draw, 0 for loss), and **Draw Rate**.

### 3. World Champions Analysis (`dashboard/pages/2_Player_Analysis.py`)

A dedicated section for analyzing the opening repertoires and performance of **16 World Chess Champions**, from Wilhelm Steinitz to Magnus Carlsen:

- Wilhelm Steinitz, Emanuel Lasker, José Raúl Capablanca, Alexander Alekhine, Max Euwe, Mikhail Botvinnik, Vasily Smyslov, Mikhail Tal, Tigran Petrosian, Boris Spassky, Bobby Fischer, Anatoly Karpov, Garry Kasparov, Vladimir Kramnik, Viswanathan Anand, and Magnus Carlsen.

The player analysis includes:

- **Separate analysis by color:**
  - **White:** `1.e4`, `1.d4`, `1.Nf3`, `1.c4`, and `Outros` (Other moves).
  - **Black:** responses to `1.e4` (`1...e5`, `1...c5`, `1...c6`, `1...e6`, others), `1.d4` (`1...d5`, `1...Nf6`, `1...e6`, `1...f5`, `1...g6`, others), and `1.c4` (`1...e5`, `1...c5`, `1...Nf6`, `1...e6`, `1...g6`, others).
- **Age-based analysis:** each point in the age-based charts represents one completed year of a player's life, tracking how preferences, Win Rate, and Draw Rate evolved throughout their career.
- **Champion comparison:** side-by-side comparison of multiple champions on a specific opening or response across age, with line charts and pivot tables.
- **Data precision filtering & export:** filter by date precision (`day`, `month`, `year`) and export filtered games to CSV.

---

## Data Sources

### Lumbra's Gigabase

Used for the general historical opening analysis.

- Contains approximately **5.5 million OTB chess games** in PGN format.
- Processed in batches and stored in columnar Parquet files (`data/aggregated/all_analyses.parquet`) for fast querying with DuckDB.

### PGN Mentor

Used exclusively for the individual World Champions analysis.

- Individual PGN collections are processed to identify each champion's games, color, opening moves, results, and completed age at the time of each game.
- The processed player dataset contains approximately **37,807 identified games across 16 champions** (`data/players/processed/`).

---

## Technologies

- **Python** — Main programming language.
- **python-chess** — PGN parsing and chess move processing.
- **Pandas** — Data manipulation and analysis.
- **DuckDB** — Analytical database queries over Parquet files.
- **PyArrow / Parquet** — Columnar data storage.
- **Plotly** — Interactive charts and visualizations.
- **Streamlit** — Interactive multi-page web dashboard.
- **Jupyter Notebook** — Exploratory data analysis.

---

## Project Structure

```text
chess-observatory/
│
├── dashboard/
│   ├── app.py                          # Home page and top navigation router
│   └── pages/
│       ├── 1_Opening_Analysis.py       # Historical opening analysis by theme and decade
│       └── 2_Player_Analysis.py        # Individual and comparative World Champions analysis
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── aggregated/
│   │   └── all_analyses.parquet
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
│   │   └── validate_player_data.py
│   └── database/
│
├── tests/
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Installation

Clone the repository:

```bash
git clone [https://github.com/vidigalgabriel/chess-observatory.git](https://github.com/vidigalgabriel/chess-observatory.git)
cd chess-observatory
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Data Processing

### World Champions

Place the individual PGN files in `data/players/`, then run:

```bash
python src/processing/process_player_games.py
python src/analytics/validate_player_data.py
```

Processed Parquet files are saved in `data/players/processed/`.

### Historical Opening Dataset

The historical dataset is processed separately from the individual player collections through PGN ingestion, move normalization, opening classification, and decade-level analytical aggregation into `data/aggregated/all_analyses.parquet`.

---

## Running the Dashboard

Start the Streamlit application:

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal (usually `http://localhost:8501`).

---

## Methodology and Limitations

- Opening popularity is calculated relative to the classified games available in each thematic study or player subset.
- White and Black repertoires are analyzed independently.
- Player results are calculated from the champion's perspective.
- Age-based statistics use the player's completed age in years.
- Some historical PGN records contain incomplete dates. Approximate dates are tagged with a precision field (`year`, `month`, or `day`) and should be interpreted with caution when only year or month precision is available.
- Opening classifications rely on initial SAN move sequences and heuristic rules; late transpositions may remain grouped under their original move order.
- Coverage varies across historical periods, tournaments, and sources, so trends reflect the compiled datasets rather than every competitive game ever played.

---

## Project Goal

The goal of **Chess Opening Observatory** is to explore how chess openings have evolved throughout history and how the repertoires of the world's strongest players have changed over their careers. By combining large-scale historical game aggregation with individual champion statistics, the project provides an interactive environment to investigate opening trends and playing styles.