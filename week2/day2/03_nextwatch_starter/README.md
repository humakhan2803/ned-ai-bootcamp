# NextWatch — Movie Analytics & Recommendation Platform

## 1. Project Overview

NextWatch is a data engineering and analytics project developed as part of the NED AI Bootcamp.

It processes raw movie catalog and user rating data through a reproducible ETL pipeline, stores cleaned data in SQLite, performs SQL-based analytics, recommends similar movies using NumPy cosine similarity, and displays insights through an interactive Streamlit dashboard.

## 2. Features

- **ETL Pipeline:** Cleans movie genres, validates release years, removes duplicate ratings, and filters invalid ratings.
- **SQLite Database:** Stores cleaned movies and ratings.
- **SQL Analytics:** Uses INNER JOIN, LEFT JOIN, GROUP BY, and HAVING to analyze movie ratings.
- **Movie Recommender:** Uses NumPy cosine similarity to recommend the four most similar movies.
- **Interactive Dashboard:** Includes genre and minimum-vote filters.
- **Data Visualization:** Bar chart, scatter chart, and line chart.
- **Data Quality Report:** Tracks raw, cleaned, duplicate, and invalid records.

## 3. Project Structure

```text
03_nextwatch_starter/
│
├── app.py
├── etl.py
├── queries.py
├── recommender.py
├── README.md
│
├── data/
│   ├── raw/
│   │   ├── movies_raw.json
│   │   └── ratings_raw.csv
│   │
│   └── cleaned/
│       ├── movies.db
│       ├── quality_report.json
│       └── ratings_cleaned.csv
│
└── tests/
```

## 4. Technologies Used

- Python
- Pandas
- NumPy
- SQLite
- Streamlit
- Matplotlib
- Pytest

## 5. Installation

Open a terminal in the project folder.

Install the required packages:

```bash
python -m pip install pandas numpy streamlit matplotlib pytest
```

## 6. Run the Project

### Step 1: Run the ETL Pipeline

```bash
python -c "import json, pandas as pd; from pathlib import Path; from etl import run_etl; p=Path('data/raw'); movies=json.loads((p/'movies_raw.json').read_text(encoding='utf-8')); ratings=pd.read_csv(p/'ratings_raw.csv'); print(run_etl(movies, ratings))"
```

### Step 2: Launch the Dashboard

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

The dashboard also provides a button to run the ETL pipeline.

## 7. Data Quality Results

The pipeline processed the supplied dataset and produced these results:

| Metric | Result |
|---|---:|
| Raw movies | 15 |
| Clean movies | 15 |
| Invalid future release years | 2 |
| Raw ratings | 2,085 |
| Ratings after deduplication | 1,945 |
| Duplicate ratings removed | 140 |
| Invalid ratings removed | 54 |
| Final clean ratings | 1,891 |

All 15 movies were preserved. Invalid future release years were replaced with NULL rather than deleting the movies.

## 8. SQL Analytics

The project includes three main SQL queries:

1. **Ranked Movies:** Calculates average ratings and vote counts, using a minimum-vote HAVING condition to reduce low-vote ranking bias.
2. **Unwatched Movies:** Uses LEFT JOIN to identify catalog movies without ratings.
3. **Yearly Rating Trend:** Calculates average ratings grouped by release year.

## 9. Movie Recommendation System

The recommender uses cosine similarity on movie feature vectors.

It accepts a selected movie and returns the four most similar movies, excluding the selected movie itself.

## 10. Dashboard Insights

The dashboard displays three charts:

- Average Rating by Movie (Bar Chart)
- Votes vs Average Rating (Scatter Chart)
- Average Rating by Release Year (Line Chart)

It also displays three findings based on the current dataset and selected filters.

Example findings from the verified dataset:

- The Dark Knight achieved an average rating of approximately 4.78 with 260 votes under the default filters.
- The Dark Knight had the highest vote count among the movies matching those filters.
- The highest yearly average rating was 5.00 for 2023.

## 11. Output Files

The ETL pipeline generates:

- `data/cleaned/movies.db`
- `data/cleaned/quality_report.json`
- `data/cleaned/ratings_cleaned.csv`

## 12. Project Status

The ETL pipeline, SQL analytics, NumPy recommender, and Streamlit dashboard have been implemented and manually verified.

---

**Project:** NextWatch  
**Course:** NED AI Bootcamp — Week 2, Day 2, Class 5
