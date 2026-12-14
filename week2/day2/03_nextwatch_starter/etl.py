
import json
import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"

DEFAULT_DB_PATH = CLEAN_DIR / "movies.db"
DEFAULT_REPORT_PATH = CLEAN_DIR / "quality_report.json"


GENRE_MAP = {
    "sci-fi": "Sci-Fi",
    "science fiction": "Sci-Fi",
    "action": "Action",
    "drama": "Drama",
    "thriller": "Thriller",
    "comedy": "Comedy",
}


def run_etl(
    movies_raw,
    ratings_df,
    db_path=DEFAULT_DB_PATH,
    report_path=DEFAULT_REPORT_PATH,
    on_step=None
):
    def log(message):
        if on_step:
            on_step(message)

    log("Starting ETL pipeline...")

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    movies = pd.DataFrame(movies_raw).copy()
    ratings = ratings_df.copy()

    raw_movies_count = len(movies)
    raw_ratings_count = len(ratings)

    # 1. Normalize movie genres
    movies["genre"] = (
        movies["genre"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(lambda value: GENRE_MAP.get(value, value.title()))
    )

    genres_normalized = int(movies["genre"].nunique())

    # 2. Nullify future release years
    movies["release_year"] = pd.to_numeric(
        movies["release_year"],
        errors="coerce"
    )

    invalid_release_years = int(
        (movies["release_year"] > 2026).sum()
    )

    movies.loc[
        movies["release_year"] > 2026,
        "release_year"
    ] = None

    movies["release_year"] = movies["release_year"].astype("Int64")

    # 3. Remove duplicate ratings, keeping the latest
    ratings["rated_at"] = pd.to_datetime(
        ratings["rated_at"],
        errors="coerce"
    )

    ratings = ratings.sort_values(
        "rated_at",
        na_position="first"
    )

    before_deduplication = len(ratings)

    ratings = ratings.drop_duplicates(
        subset=["user_id", "movie_id"],
        keep="last"
    ).copy()

    duplicates_removed = (
        before_deduplication - len(ratings)
    )

    after_deduplication = len(ratings)

    # 4. Remove invalid ratings outside 1 to 5
    ratings["rating"] = pd.to_numeric(
        ratings["rating"],
        errors="coerce"
    )

    before_validation = len(ratings)

    ratings = ratings[
        ratings["rating"].between(1.0, 5.0)
    ].copy()

    invalid_ratings_removed = (
        before_validation - len(ratings)
    )

    # 5. Convert dates to strings
    ratings["rated_at"] = ratings["rated_at"].astype(str)

    # 6. Convert movie vectors into JSON strings
    if "vec" in movies.columns:
        movies["vec_json"] = movies["vec"].apply(json.dumps)
        movies = movies.drop(columns=["vec"])

    # 7. Select database columns
    movie_columns = [
        "movie_id",
        "title",
        "genre",
        "release_year",
        "vec_json"
    ]

    rating_columns = [
        "user_id",
        "movie_id",
        "rating",
        "rated_at"
    ]

    movies = movies[movie_columns]
    ratings = ratings[rating_columns]

    # 8. Prepare output paths
    db_path = Path(db_path)
    report_path = Path(report_path)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    # 9. Load cleaned data into SQLite
    with sqlite3.connect(db_path) as conn:
        movies.to_sql(
            "movies",
            conn,
            if_exists="replace",
            index=False
        )

        ratings.to_sql(
            "ratings",
            conn,
            if_exists="replace",
            index=False
        )

    # 10. Save cleaned ratings CSV
    ratings.to_csv(
        CLEAN_DIR / "ratings_cleaned.csv",
        index=False
    )

    # 11. Create quality report
    report = {
        "raw_movies": raw_movies_count,
        "clean_movies": len(movies),
        "invalid_release_years": invalid_release_years,
        "future_years_nulled": invalid_release_years,
        "genres_normalized": genres_normalized,
        "raw_ratings": raw_ratings_count,
        "ratings_after_deduplication": after_deduplication,
        "clean_ratings": len(ratings),
        "duplicates_removed": duplicates_removed,
        "invalid_ratings_dropped": invalid_ratings_removed,
        "duplicate_ratings_removed": duplicates_removed,
        "invalid_ratings_removed": invalid_ratings_removed,
    }

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    log("ETL pipeline completed successfully!")

    return report
