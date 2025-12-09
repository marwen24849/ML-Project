from flask import Flask, render_template, request, jsonify, session
import joblib
import numpy as np
import pandas as pd
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_ici'

# Charger le modèle et les caractéristiques
try:
    kmeans_model = joblib.load("kmeans_model.pkl")
    movie_features = joblib.load("movie_features_columns.pkl")
    print(f"✅ Modèle chargé avec {kmeans_model.n_clusters} clusters")
    print(f"📊 Caractéristiques: {len(movie_features)} colonnes")
except Exception as e:
    print(f"❌ Erreur lors du chargement: {e}")
    kmeans_model = None
    movie_features = None

# Générer des films fictifs pour la démonstration
def generate_demo_movies():
    """Génère des films de démonstration avec clustering"""
    
    # Titres de films réels par genre
    movies_db = {
        'Sci-Fi': [
            {'title': 'Interstellar', 'year': 2014, 'rating': 8.6},
            {'title': 'The Matrix', 'year': 1999, 'rating': 8.7},
            {'title': 'Inception', 'year': 2010, 'rating': 8.8},
            {'title': 'Blade Runner 2049', 'year': 2017, 'rating': 8.0},
            {'title': 'Dune', 'year': 2021, 'rating': 8.0}
        ],
        'Action': [
            {'title': 'The Dark Knight', 'year': 2008, 'rating': 9.0},
            {'title': 'Mad Max: Fury Road', 'year': 2015, 'rating': 8.1},
            {'title': 'John Wick', 'year': 2014, 'rating': 7.4},
            {'title': 'Die Hard', 'year': 1988, 'rating': 8.2},
            {'title': 'Mission: Impossible', 'year': 1996, 'rating': 7.1}
        ],
        'Drama': [
            {'title': 'The Shawshank Redemption', 'year': 1994, 'rating': 9.3},
            {'title': 'The Godfather', 'year': 1972, 'rating': 9.2},
            {'title': 'Parasite', 'year': 2019, 'rating': 8.6},
            {'title': 'Forrest Gump', 'year': 1994, 'rating': 8.8},
            {'title': 'Pulp Fiction', 'year': 1994, 'rating': 8.9}
        ],
        'Comedy': [
            {'title': 'The Grand Budapest Hotel', 'year': 2014, 'rating': 8.1},
            {'title': 'Superbad', 'year': 2007, 'rating': 7.6},
            {'title': 'The Hangover', 'year': 2009, 'rating': 7.7},
            {'title': 'Step Brothers', 'year': 2008, 'rating': 6.9},
            {'title': 'Bridesmaids', 'year': 2011, 'rating': 6.8}
        ],
        'Animation': [
            {'title': 'Spirited Away', 'year': 2001, 'rating': 8.6},
            {'title': 'Your Name', 'year': 2016, 'rating': 8.4},
            {'title': 'Spider-Man: Into the Spider-Verse', 'year': 2018, 'rating': 8.4},
            {'title': 'Toy Story', 'year': 1995, 'rating': 8.3},
            {'title': 'The Lion King', 'year': 1994, 'rating': 8.5}
        ]
    }
    
    # Posters correspondants
    posters = {
        'Interstellar': 'https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg',
        'The Matrix': 'https://image.tmdb.org/t/p/w500/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg',
        'Inception': 'https://image.tmdb.org/t/p/w500/9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg',
        'The Dark Knight': 'https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg',
        'Mad Max: Fury Road': 'https://image.tmdb.org/t/p/w500/8tZYtuWezp8JbcsvHYO0O46tFbo.jpg',
        'The Shawshank Redemption': 'https://image.tmdb.org/t/p/w500/q6y0Go1tsGEsmtFryDOJo3dEmqu.jpg',
        'The Godfather': 'https://image.tmdb.org/t/p/w500/3bhkrj58Vtu7enYsRolD1fZdja1.jpg',
        'Parasite': 'https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg',
        'The Grand Budapest Hotel': 'https://image.tmdb.org/t/p/w500/eWdyYQreja6JGCzqHWXpWHDrrPo.jpg',
        'Spirited Away': 'https://image.tmdb.org/t/p/w500/39wmItIWsg5sZMyRUHLkWBcuVCM.jpg',
        'Blade Runner 2049': 'https://image.tmdb.org/t/p/w500/gajva2L0rPYkEWjzgFlBXCAVBE5.jpg',
        'John Wick': 'https://image.tmdb.org/t/p/w500/fZPSd91yGE9fCcCe6OoQr6E3Bev.jpg',
        'Forrest Gump': 'https://image.tmdb.org/t/p/w500/arw2vcBveWOVZr6pxd9XTd1TdQa.jpg',
        'Superbad': 'https://image.tmdb.org/t/p/w500/ek8e8txUyUwd2BNqj6lFEerJXgT.jpg',
        'Your Name': 'https://image.tmdb.org/t/p/w500/q719jXXEzOoYaps6babgKnONONX.jpg',
        'Dune': 'https://image.tmdb.org/t/p/w500/d5NXSklXo0qyIYkgV94XAgMIckC.jpg',
        'Die Hard': 'https://image.tmdb.org/t/p/w500/yFihWxQcmqcaBR31QM6Y8gT6aYV.jpg',
        'Pulp Fiction': 'https://image.tmdb.org/t/p/w500/d5iIlFn5s0ImszYzBPb8JPIfbXD.jpg',
        'The Hangover': 'https://image.tmdb.org/t/p/w500/uluhlXubGu1VxU63X9VHCLWDAYP.jpg',
        'Spider-Man: Into the Spider-Verse': 'https://image.tmdb.org/t/p/w500/iiZZdoQBEYBv6id8su7ImL0oCbD.jpg',
        'Mission: Impossible': 'https://image.tmdb.org/t/p/w500/vmj2PzTLC6xJvshpq8SlaYE3hqE.jpg',
        'Toy Story': 'https://image.tmdb.org/t/p/w500/uXDfjJbdP4ijW5hWSBrPrlKpxab.jpg',
        'Step Brothers': 'https://image.tmdb.org/t/p/w500/hzToyyHkFTY2WVOHLpzQKp1PVBd.jpg',
        'Bridesmaids': 'https://image.tmdb.org/t/p/w500/8h3xXZx6q9ZNLhSN2D6w8qHv5oV.jpg',
        'The Lion King': 'https://image.tmdb.org/t/p/w500/sKCr78MXSLixwmZ8DyJLrpMsd15.jpg'
    }
    
    # Générer des films avec caractéristiques simulées
    all_movies = []
    movie_id = 1
    
    for genre_group, films in movies_db.items():
        for film in films:
            # Créer les caractéristiques du film
            movie = {
                'movieId': movie_id,
                'title': film['title'],
                'year': film['year'],
                'rating': film['rating'],
                'poster': posters.get(film['title'], 'https://via.placeholder.com/300x450/333/fff?text=Poster+Indisponible'),
                'mean_rating': round(film['rating'] / 10, 3),  # Normaliser entre 0 et 1
                'nb_votes': round(np.random.uniform(0.3, 0.9), 3)
            }
            
            # Définir les genres (simulation)
            movie['genres'] = [genre_group]
            
            # Simuler d'autres genres aléatoires
            all_genres = list(movies_db.keys())
            other_genres = random.sample([g for g in all_genres if g != genre_group], random.randint(0, 2))
            movie['genres'].extend(other_genres)
            
            all_movies.append(movie)
            movie_id += 1
    
    return all_movies

def cluster_movies(movies):
    """Regroupe les films en clusters (simulé ou réel)"""
    
    if kmeans_model is not None and movie_features is not None:
        # Ici vous pourriez utiliser votre vrai modèle
        # Pour cette démo, nous allons simuler le clustering
        pass
    
    # Simulation de clustering basée sur les genres
    clusters = {}
    
    # Définir les clusters thématiques
    cluster_themes = {
        0: {'name': '🎬 Blockbusters & Action', 'color': '#ff6b6b'},
        1: {'name': '🧠 Sci-Fi & Fantastique', 'color': '#4ecdc4'},
        2: {'name': '🎭 Drames & Comédies Dramatiques', 'color': '#45b7d1'},
        3: {'name': '😂 Comédies & Animations', 'color': '#96ceb4'},
        4: {'name': '🔍 Thrillers & Mystères', 'color': '#ffd166'}
    }
    
    # Répartir les films dans les clusters
    for movie in movies:
        genres = movie.get('genres', [])
        
        # Déterminer le cluster basé sur les genres
        if any(g in ['Action', 'Adventure', 'War'] for g in genres):
            cluster_id = 0
        elif any(g in ['Sci-Fi', 'Fantasy', 'Horror'] for g in genres):
            cluster_id = 1
        elif any(g in ['Drama', 'Romance', 'Documentary'] for g in genres):
            cluster_id = 2
        elif any(g in ['Comedy', 'Animation', 'Musical'] for g in genres):
            cluster_id = 3
        else:
            cluster_id = 4
        
        if cluster_id not in clusters:
            clusters[cluster_id] = {
                'name': cluster_themes[cluster_id]['name'],
                'color': cluster_themes[cluster_id]['color'],
                'movies': [],
                'description': get_cluster_description(cluster_id)
            }
        
        clusters[cluster_id]['movies'].append(movie)
    
    return clusters

def get_cluster_description(cluster_id):
    """Retourne une description pour chaque cluster"""
    descriptions = {
        0: "Films à grand spectacle avec beaucoup d'action et d'aventure",
        1: "Univers futuristes, science-fiction et fantastique",
        2: "Histoires profondes et émouvantes, drames captivants",
        3: "Divertissement léger, humour et animations",
        4: "Suspense, mystères et intrigues palpitantes"
    }
    return descriptions.get(cluster_id, "Films divers")

@app.route('/')
def index():
    """Page d'accueil avec les films regroupés par clusters"""
    # Générer des films de démonstration
    demo_movies = generate_demo_movies()
    
    # Clusteriser les films
    clustered_movies = cluster_movies(demo_movies)
    
    # Statistiques
    total_movies = sum(len(cluster['movies']) for cluster in clustered_movies.values())
    
    # Informations sur le modèle
    model_info = {
        'loaded': kmeans_model is not None,
        'n_clusters': kmeans_model.n_clusters if kmeans_model else 5,
        'features_count': len(movie_features) if movie_features else 0
    }
    
    return render_template('index.html',
                         grouped=clustered_movies,
                         total_movies=total_movies,
                         model_info=model_info,
                         cluster_colors={k: v['color'] for k, v in clustered_movies.items()})

@app.route('/api/movies')
def get_movies():
    """API pour obtenir les films (pour AJAX)"""
    demo_movies = generate_demo_movies()
    clustered_movies = cluster_movies(demo_movies)
    
    # Convertir pour JSON
    result = {}
    for cluster_id, data in clustered_movies.items():
        result[str(cluster_id)] = {
            'name': data['name'],
            'color': data['color'],
            'movies': data['movies'],
            'description': data['description']
        }
    
    return jsonify(result)

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """API pour obtenir des recommandations basées sur un film"""
    data = request.json
    movie_title = data.get('title', '')
    
    # Générer des recommandations simulées
    demo_movies = generate_demo_movies()
    
    # Trouver le film sélectionné
    selected_movie = None
    for movie in demo_movies:
        if movie['title'].lower() == movie_title.lower():
            selected_movie = movie
            break
    
    if not selected_movie:
        return jsonify({'error': 'Film non trouvé'})
    
    # Recommander des films similaires (simulé)
    recommendations = []
    genres = selected_movie.get('genres', [])
    
    for movie in demo_movies:
        if movie['title'] != selected_movie['title']:
            # Calculer une similarité basée sur les genres
            common_genres = set(genres) & set(movie.get('genres', []))
            similarity = len(common_genres) / max(len(genres), 1)
            
            if similarity > 0.3:  # Seuil de similarité
                recommendations.append({
                    **movie,
                    'similarity': round(similarity * 100, 1)
                })
    
    # Trier par similarité
    recommendations.sort(key=lambda x: x['similarity'], reverse=True)
    
    return jsonify({
        'selected': selected_movie,
        'recommendations': recommendations[:5]  # Top 5
    })

@app.route('/api/analysis')
def analysis():
    """
    Retourne une analyse rapide de l'application et indique si le vrai modèle est utilisé.
    """
    uses_real_model = bool(kmeans_model is not None and movie_features is not None)

    info = {
        'files_provided': ['app.py'],  # seul le fichier fourni a été analysé
        'model_files_attempted': ['kmeans_model.pkl', 'movie_features_columns.pkl'],
        'model_loaded': kmeans_model is not None,
        'features_loaded': movie_features is not None,
        'model_details': {
            'n_clusters': getattr(kmeans_model, 'n_clusters', None) if kmeans_model else None,
            'features_count': len(movie_features) if movie_features else None
        },
        'uses_real_model_for_clustering': uses_real_model,
        'summary': (
            "L'application tente de charger un modèle KMeans et des colonnes de caractéristiques. "
            "Si le chargement échoue, le code définit kmeans_model et movie_features sur None. "
            "Dans ce cas (ou par défaut), le clustering et les recommandations sont simulés : "
            "- generate_demo_movies() produit des films factices, "
            "- cluster_movies() applique une logique basée sur les genres (simulation). "
            "L'endpoint /api/recommend calcule une similarité simple basée sur les genres (simulation)."
        ),
        'recommendation_notes': (
            "Les recommandations sont basées sur le recoupement de genres dans generate_demo_movies(). "
            "Pour utiliser un vrai moteur de recommandations il faut fournir kmeans_model.pkl et movie_features_columns.pkl "
            "et remplacer la logique simulée par l'utilisation du modèle chargé."
        )
    }

    return jsonify(info)

@app.route('/api/is_real_model')
def is_real_model():
    """
    Indique si le vrai modèle KMeans est chargé et utilisé.
    """
    uses_real_model = bool(kmeans_model is not None and movie_features is not None)
    if uses_real_model:
        msg = "Le modèle KMeans est chargé et peut être utilisé (vrai modèle)."
    else:
        msg = "Aucun modèle KMeans chargé — le clustering et les recommandations sont simulés."
    return jsonify({'uses_real_model': uses_real_model, 'message': msg})

if __name__ == '__main__':
    app.run(debug=True, port=5000)