import streamlit as st
import pickle
import pandas as pd
import requests

# Load pickled data
movies_df = pickle.load(open('movies.pkl', 'rb'))
similarity_df = pickle.load(open('similarity.pkl', 'rb'))

# Movie titles for dropdown
movies_list = movies_df['title'].tolist()


# Function to fetch poster from TMDb
def fetch_poster(movie_id):
    api_key = "YOUR_TMDB_API_KEY"  # Replace with your TMDb API key
    url = f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US'
    response = requests.get(url)
    data = response.json()
    if "poster_path" in data and data["poster_path"]:
        poster_path = data["poster_path"]
        full_path = f"https://image.tmdb.org/t/p/w500{poster_path}"
        return full_path
    else:
        return "https://via.placeholder.com/200x300?text=No+Image"


# Recommend movies based on similarity
def recommend(movie_title):
    if movie_title not in movies_df['title'].values:
        return [], []

    idx = movies_df[movies_df['title'] == movie_title].index[0]
    sim_scores = list(enumerate(similarity_df[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:6]  # Top 5 recommendations

    recommended_movies = []
    recommended_posters = []
    for i in sim_scores:
        movie_idx = i[0]
        recommended_movies.append(movies_df.iloc[movie_idx]['title'])
        movie_id = movies_df.iloc[movie_idx]['movie_id']
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters


# Streamlit app
st.title("🎬 Movie Recommender")

selected_movie = st.selectbox("Select a movie:", movies_list)

if st.button("Show Recommendations"):
    names, posters = recommend(selected_movie)

    if names:
        cols = st.columns(5)
        for col, name, poster in zip(cols, names, posters):
            with col:
                st.text(name)
                st.image(poster)
    else:
        st.warning("Movie not found or no recommendations available.")
