import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("movie.csv")

# --- Preprocess ---
df["release_year"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year

st.title("🎬 Movie Filter Dashboard")

# --- Sidebar Filters ---
st.sidebar.header("Filter Options")

# Release Year
min_year, max_year = int(df["release_year"].min()), int(df["release_year"].max())
year_range = st.sidebar.slider("Release Year Range", min_year, max_year, (2000, 2020))

# Genres
all_genres = sorted(set(g for sublist in df["genres"].dropna().str.split(",") for g in sublist))
selected_genres = st.sidebar.multiselect("Genres", all_genres)

# Original Language
languages = df["original_language"].dropna().unique()
selected_languages = st.sidebar.multiselect("Languages", languages)

# Production Companies
all_companies = sorted(set(c for sublist in df["production_companies"].dropna().str.split(",") for c in sublist))
selected_companies = st.sidebar.multiselect("Production Companies", all_companies)

# Vote Average
min_vote = st.sidebar.slider("Minimum Vote Average", 0.0, 10.0, 7.0)

# Vote Count
min_votes = st.sidebar.slider("Minimum Vote Count", 0, int(df["vote_count"].max()), 100)

# Runtime
runtime_range = st.sidebar.slider("Runtime (minutes)", 0, int(df["runtime"].max()), (60, 180))

# Adult Content
adult_only = st.sidebar.checkbox("Include Adult Content?", value=False)

# --- Filtering Logic ---
filtered_df = df[
    (df["release_year"].between(year_range[0], year_range[1])) &
    (df["vote_average"] >= min_vote) &
    (df["vote_count"] >= min_votes) &
    (df["runtime"].between(runtime_range[0], runtime_range[1]))
]

if not adult_only:
    filtered_df = filtered_df[filtered_df["adult"] == False]

if selected_genres:
    filtered_df = filtered_df[filtered_df["genres"].apply(lambda x: any(g in str(x) for g in selected_genres))]

if selected_languages:
    filtered_df = filtered_df[filtered_df["original_language"].isin(selected_languages)]

if selected_companies:
    filtered_df = filtered_df[filtered_df["production_companies"].apply(lambda x: any(c in str(x) for c in selected_companies))]

# --- Show Results or Default Summaries ---
if not (selected_genres or selected_languages or selected_companies):
    # 1. Total number of movies
    st.subheader("📊 Total Number of Movies")
    st.write(len(df))

    # 2. Bar graph of vote_average distribution (0-1,1-2,...9-10)
    st.subheader("🎯 Distribution of Movies by Vote Average Ranges (Top 20)")
    vote_bins = pd.cut(df["vote_average"], bins=range(0, 12), right=False)
    vote_counts = vote_bins.value_counts().sort_index().head(20)
    fig, ax = plt.subplots()
    vote_counts.plot(kind="bar", ax=ax)
    st.pyplot(fig)

    # 3. Movies per production_countries
    st.subheader("🌍 Movies per Production Country (Top 20)")
    country_counts = df["production_countries"].dropna().str.split(",").explode().value_counts().head(20)
    st.bar_chart(country_counts)
    st.table(country_counts)

    # 4. Movies per spoken_languages
    st.subheader("🗣 Movies per Spoken Language (Top 20)")
    lang_counts = df["spoken_languages"].dropna().str.split(",").explode().value_counts().head(20)
    st.bar_chart(lang_counts)
    st.table(lang_counts)

    # 5. For vote_average > 7 → histogram of keywords
    st.subheader("🏷 Keywords (for movies with Vote Average > 7, Top 20)")
    keywords = df[df["vote_average"] > 7]["keywords"].dropna().str.split(",").explode().value_counts().head(20)
    fig, ax = plt.subplots()
    keywords.plot(kind="bar", ax=ax)
    st.pyplot(fig)
    st.table(keywords)

    # 6. Movies with revenue >= 5 * budget
    st.subheader("💰 Movies with Revenue ≥ 5 × Budget (Top 20)")
    profitable_movies = df[df["revenue"] >= 5 * df["budget"]]["title"].head(20)
    st.write(profitable_movies.tolist())

    # 7. Movies per production_companies
    st.subheader("🏭 Movies per Production Company (Top 20)")
    company_counts = df["production_companies"].dropna().str.split(",").explode().value_counts().head(20)
    st.table(company_counts)

    # 8. Movies per genres
    st.subheader("🎬 Movies per Genre (Top 20)")
    genre_counts = df["genres"].dropna().str.split(",").explode().value_counts().head(20)
    st.table(genre_counts)

else:
    # Show filtered results
    st.subheader(f"Found {len(filtered_df)} movies 🎥")
    st.dataframe(filtered_df[[
        "title", "release_year", "vote_average", "runtime",
        "genres", "original_language", "production_companies"
    ]].reset_index(drop=True))
