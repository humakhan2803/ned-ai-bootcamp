import json
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from etl import run_etl
from queries import get_ranked_movies, get_unwatched_movies, get_year_trend
from recommender import recommend_movies


# Project paths
BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
DB_PATH = CLEAN_DIR / "movies.db"
REPORT_PATH = CLEAN_DIR / "quality_report.json"


# Page setup
st.set_page_config(
    page_title="NextWatch - Movie Analytics",
    layout="wide"
)

st.title("NextWatch")
st.caption("Movie ETL Pipeline | SQLite Analytics | AI Movie Recommender")


# --------------------------------------------------
# 1. ETL PIPELINE
# --------------------------------------------------

st.header("1. Upload and Run ETL Pipeline")

uploaded_csv = st.file_uploader(
    "Upload ratings CSV (optional)",
    type=["csv"]
)

if st.button("Run ETL Pipeline", type="primary"):

    try:
        movies_raw = json.loads(
            (RAW_DIR / "movies_raw.json").read_text(encoding="utf-8")
        )

        ratings_raw = (
            pd.read_csv(uploaded_csv)
            if uploaded_csv is not None
            else pd.read_csv(RAW_DIR / "ratings_raw.csv")
        )

        with st.status("Running ETL pipeline...", expanded=True) as status:

            report = run_etl(
                movies_raw,
                ratings_raw,
                db_path=DB_PATH,
                report_path=REPORT_PATH,
                on_step=lambda message: st.write(message)
            )

            status.update(
                label="ETL completed successfully!",
                state="complete",
                expanded=False
            )

        st.success(
            f"Cleaned {report['raw_ratings']:,} raw ratings "
            f"into {report['clean_ratings']:,} valid ratings."
        )

        st.json(report)

        st.rerun()

    except Exception as error:
        st.error(f"ETL failed: {error}")


# Stop if database does not exist
if not DB_PATH.exists():
    st.info("Run the ETL pipeline above to create the movie database.")
    st.stop()


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

with sqlite3.connect(DB_PATH) as connection:
    movies_df = pd.read_sql_query(
        "SELECT * FROM movies",
        connection
    )


# --------------------------------------------------
# 3. CATALOG EXPLORER
# --------------------------------------------------

st.header("2. Movie Catalog Explorer")

col1, col2 = st.columns(2)

with col1:
    genre = st.selectbox(
        "Select Genre",
        ["All", "Sci-Fi", "Action", "Drama", "Thriller", "Comedy"]
    )

with col2:
    min_votes = st.slider(
        "Minimum Votes",
        min_value=1,
        max_value=200,
        value=50
    )


ranked_df = get_ranked_movies(
    DB_PATH,
    genre=genre,
    min_votes=min_votes
)

st.subheader("Ranked Movies")

if ranked_df.empty:
    st.warning("No movies match these filters. Try lowering Minimum Votes.")
else:
    st.dataframe(
        ranked_df[
            ["title", "genre", "release_year", "avg_rating", "vote_count"]
        ],
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# 4. AI MOVIE RECOMMENDER
# --------------------------------------------------

st.header("3. AI Movie Recommender")

movie_titles = sorted(movies_df["title"].dropna().tolist())

selected_movie = st.selectbox(
    "Choose a movie",
    movie_titles
)

if st.button("Find Similar Movies"):

    recommendations = recommend_movies(
        movies_df,
        selected_movie,
        top_n=4
    )

    st.subheader(f"Movies similar to {selected_movie}")

    st.dataframe(
        recommendations,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# 5. CHARTS
# --------------------------------------------------

st.header("4. Data Visualization")

chart_col1, chart_col2 = st.columns(2)


# BAR CHART
with chart_col1:

    st.subheader("Average Rating by Movie")

    if not ranked_df.empty:

        bar_data = ranked_df.nlargest(10, "avg_rating")

        fig, ax = plt.subplots()

        ax.barh(
            bar_data["title"],
            bar_data["avg_rating"]
        )

        ax.set_xlabel("Average Rating")
        ax.set_ylabel("Movie")
        ax.set_xlim(0, 5)
        ax.invert_yaxis()

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No data available for this chart.")


# SCATTER CHART
with chart_col2:

    st.subheader("Votes vs Average Rating")

    if not ranked_df.empty:

        fig, ax = plt.subplots()

        ax.scatter(
            ranked_df["vote_count"],
            ranked_df["avg_rating"]
        )

        ax.set_xlabel("Number of Votes")
        ax.set_ylabel("Average Rating")
        ax.set_ylim(0, 5)

        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No data available for this chart.")


# LINE CHART
st.subheader("Average Rating by Release Year")

trend_df = get_year_trend(DB_PATH)

if not trend_df.empty:

    fig, ax = plt.subplots()

    ax.plot(
        trend_df["release_year"],
        trend_df["avg_rating"],
        marker="o"
    )

    ax.set_xlabel("Release Year")
    ax.set_ylabel("Average Rating")
    ax.set_ylim(0, 5)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

else:
    st.info("No yearly trend data available.")


# --------------------------------------------------
# 6. EVIDENCE-BASED FINDINGS
# --------------------------------------------------

st.header("5. Data Insights and Findings")

if not ranked_df.empty:

    best_movie = ranked_df.iloc[0]

    st.markdown(
        f"**Finding 1:** {best_movie['title']} has the highest "
        f"average rating of {best_movie['avg_rating']:.2f} "
        f"among movies matching the current filters, with "
        f"{int(best_movie['vote_count'])} votes."
    )

    popular_movie = ranked_df.loc[
        ranked_df["vote_count"].idxmax()
    ]

    st.markdown(
        f"**Finding 2:** {popular_movie['title']} has the most votes "
        f"({int(popular_movie['vote_count'])}) among the currently "
        f"filtered movies."
    )

else:
    st.info("Findings 1 and 2 need matching ranked movies. Adjust the filters.")


if not trend_df.empty:

    highest_year = trend_df.loc[
        trend_df["avg_rating"].idxmax()
    ]

    st.markdown(
        f"**Finding 3:** The highest average rating in the yearly trend "
        f"is {highest_year['avg_rating']:.2f}, recorded for "
        f"{int(highest_year['release_year'])}."
    )


# --------------------------------------------------
# 7. UNWATCHED MOVIES
# --------------------------------------------------

st.header("6. Unwatched Movies")

unwatched_df = get_unwatched_movies(DB_PATH)

if unwatched_df.empty:
    st.success("Every movie in the catalog has at least one rating.")
else:
    st.write(
        f"There are {len(unwatched_df)} movies without any ratings."
    )

    st.dataframe(
        unwatched_df,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# 8. DATA QUALITY REPORT
# --------------------------------------------------

st.header("7. Data Quality Report")

if REPORT_PATH.exists():

    with open(REPORT_PATH, "r", encoding="utf-8") as file:
        quality_report = json.load(file)

    st.json(quality_report)

