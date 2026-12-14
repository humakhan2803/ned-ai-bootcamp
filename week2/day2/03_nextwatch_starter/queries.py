
import sqlite3
from pathlib import Path

import pandas as pd


def get_ranked_movies(
    db_path: Path,
    genre: str = "All",
    min_votes: int = 50
) -> pd.DataFrame:

    query = """
        SELECT
            m.movie_id,
            m.title,
            m.genre,
            m.release_year,
            m.vec_json,
            AVG(r.rating) AS avg_rating,
            COUNT(r.rating) AS vote_count
        FROM movies AS m
        INNER JOIN ratings AS r
            ON m.movie_id = r.movie_id
        WHERE (? = 'All' OR m.genre = ?)
        GROUP BY
            m.movie_id,
            m.title,
            m.genre,
            m.release_year,
            m.vec_json
        HAVING COUNT(r.rating) >= ?
        ORDER BY avg_rating DESC
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            query,
            conn,
            params=(genre, genre, min_votes)
        )


def get_unwatched_movies(db_path: Path) -> pd.DataFrame:

    query = """
        SELECT
            m.movie_id,
            m.title,
            m.genre,
            m.release_year
        FROM movies AS m
        LEFT JOIN ratings AS r
            ON m.movie_id = r.movie_id
        WHERE r.rating IS NULL
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


def get_year_trend(db_path: Path) -> pd.DataFrame:

    query = """
        SELECT
            m.release_year,
            AVG(r.rating) AS avg_rating,
            COUNT(r.rating) AS vote_count
        FROM movies AS m
        INNER JOIN ratings AS r
            ON m.movie_id = r.movie_id
        WHERE m.release_year IS NOT NULL
        GROUP BY m.release_year
        ORDER BY m.release_year ASC
    """

    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)
