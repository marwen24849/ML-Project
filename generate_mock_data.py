import pandas as pd
import numpy as np
import random
from faker import Faker

def generate_mock_movies(n=100):
    """Génère des films fictifs avec des caractéristiques similaires à votre dataset"""
    fake = Faker()
    
    # Listes pour simuler votre dataset
    genres_list = ['Action', 'Adventure', 'Animation', 'Children', 'Comedy', 
                   'Crime', 'Documentary', 'Drama', 'Fantasy', 'Film-Noir', 
                   'Horror', 'IMAX', 'Musical', 'Mystery', 'Romance', 
                   'Sci-Fi', 'Thriller', 'War', 'Western']
    
    # Générer des films fictifs
    movies = []
    
    # Posters d'exemple (images réelles de TMDB)
    posters = [
        "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",  # Interstellar
        "https://image.tmdb.org/t/p/w500/3h1JZGDhZ8nzxdgvkxha0qBqi05.jpg",  # Inception
        "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg",  # The Dark Knight
        "https://image.tmdb.org/t/p/w500/d5iIlFn5s0ImszYzBPb8JPIfbXD.jpg",  # Pulp Fiction
        "https://image.tmdb.org/t/p/w500/oU7Oq2kFAAlGqbU4VoAE36g4hoI.jpg",  # Parasite
        "https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",  # The Matrix
        "https://image.tmdb.org/t/p/w500/ylXCdC106IKiarftHkcacasaAcb.jpg",  # La La Land
        "https://image.tmdb.org/t/p/w500/6oom5QYQ2yQTMJIbnvbkBL9sHoI.jpg",  # The Godfather
    ]
    
    for i in range(n):
        movie = {
            'movieId': i + 1,
            'title': fake.catch_phrase().title(),
            'year': random.randint(1990, 2023),
            'mean_rating': round(np.random.uniform(0.5, 0.95), 3),
            'nb_votes': round(np.random.uniform(0.1, 0.9), 3),
            'poster': random.choice(posters),
        }
        
        # Générer des genres aléatoires (entre 2 et 5 genres)
        num_genres = random.randint(2, 5)
        selected_genres = random.sample(genres_list, num_genres)
        
        # Ajouter les caractéristiques de genre (comme dans votre dataset)
        for genre in genres_list:
            movie[genre] = 1.0 if genre in selected_genres else 0.0
        
        movies.append(movie)
    
    return pd.DataFrame(movies), genres_list

def save_mock_data():
    """Sauvegarde les données fictives"""
    df, genres = generate_mock_movies(100)
    
    # Sauvegarder en CSV
    df.to_csv('mock_movies.csv', index=False)
    
    # Sauvegarder les caractéristiques
    features = ['movieId', 'mean_rating', 'nb_votes'] + genres
    pd.DataFrame(features, columns=['features']).to_csv('movie_features.csv', index=False)
    
    print(f"Généré {len(df)} films fictifs")
    print(f"Caractéristiques: {len(features)} colonnes")
    print("Données sauvegardées dans 'mock_movies.csv'")

if __name__ == "__main__":
    save_mock_data()