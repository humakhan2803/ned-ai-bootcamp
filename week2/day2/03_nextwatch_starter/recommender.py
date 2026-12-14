
import json

import numpy as np
import pandas as pd


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


def recommend_movies(
    movies_df: pd.DataFrame,
    target_title: str,
    top_n: int = 4
) -> pd.DataFrame:

    movies = movies_df.copy()

    target = movies[
        movies["title"].str.lower() == target_title.lower()
    ]

    if target.empty:
        raise ValueError(f"Movie not found: {target_title}")

    target_vector = np.array(
        json.loads(target.iloc[0]["vec_json"]),
        dtype=float
    )

    similarities = []

    for _, movie in movies.iterrows():
        movie_vector = np.array(
            json.loads(movie["vec_json"]),
            dtype=float
        )

        score = cosine_similarity(
            target_vector,
            movie_vector
        )

        similarities.append(score)

    movies["similarity"] = similarities

    # Remove the selected movie from recommendations
    movies = movies[
        movies["title"].str.lower() != target_title.lower()
    ].copy()

    # Convert similarity to a percentage
    movies["match_pct"] = movies["similarity"] * 100

    return (
        movies.sort_values(
            by="similarity",
            ascending=False
        )
        .head(top_n)
        [["movie_id", "title", "genre", "similarity", "match_pct"]]
        .reset_index(drop=True)
    )
