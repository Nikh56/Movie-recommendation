# netflix_recommender_project.py

# Step 1: Import required libraries
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import streamlit as st

# Step 2: Load and prepare dataset
@st.cache_resource
def load_data():
    df = pd.read_csv(r"C:\Users\Nikhil\Desktop\netflix_titles.csv")
    df.dropna(subset=['title'], inplace=True)
    df.fillna('', inplace=True)
    
    df['content'] = (
        df['title'] + ' ' +
        df['description'] + ' ' +
        df['cast'] + ' ' +
        df['listed_in'] + ' ' +
        df['director']
    )
    return df

# Step 3: Build recommender system
@st.cache_resource
def build_model(df):
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(df['content'])
    similarity_matrix = cosine_similarity(tfidf_matrix)
    return tfidf_matrix, similarity_matrix

# Step 4: Define recommendation function
def recommend(movie_title, df, similarity_matrix, top_n=5):
    movie_title = movie_title.strip().lower()
    df['title_lower'] = df['title'].str.lower()

    if movie_title not in df['title_lower'].values:
        return ["❌ Movie not found in the database."]

    idx = df[df['title_lower'] == movie_title].index[0]
    sim_scores = list(enumerate(similarity_matrix[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n + 1]
    movie_indices = [i[0] for i in sim_scores]

    return df['title'].iloc[movie_indices].tolist()

# Step 5: Streamlit UI
st.set_page_config(page_title="Netflix Movie Recommender", layout="centered")
st.title("🎬 Netflix Movie Recommendation System")
st.markdown("Enter a Netflix movie title and get similar movie recommendations!")

# Load and build model
df = load_data()
tfidf_matrix, similarity_matrix = build_model(df)

# User input
movie_title = st.text_input("Enter a movie title:")

if st.button("Recommend"):
    if not movie_title.strip():
        st.warning("Please enter a valid movie title.")
    else:
        with st.spinner("Finding similar movies..."):
            recommendations = recommend(movie_title, df, similarity_matrix)
        
        st.success(f"Top recommendations similar to **{movie_title}**:")
        for i, movie in enumerate(recommendations, 1):
            st.write(f"{i}. {movie}")
