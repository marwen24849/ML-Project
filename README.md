# Movie KMeans App

Description
- Petite application Flask qui génère une liste de films de démonstration, les regroupe en "clusters" et propose des recommandations simples.
- Par défaut le clustering et les recommandations sont simulés (logique basée sur les genres).
- L'application tente de charger un vrai modèle KMeans (`kmeans_model.pkl`) et la liste de caractéristiques (`movie_features_columns.pkl`). Si ces fichiers sont fournis et valides, le code peut être adapté pour utiliser le vrai modèle.

Prérequis
- Python 3.8+
- Paquets (exemples) : Flask, joblib, numpy, pandas
- Installer : `pip install -r requirements.txt` (créer ce fichier si nécessaire)

Lancer l'application
1. Placer (optionnel) `kmeans_model.pkl` et `movie_features_columns.pkl` dans le dossier du projet pour activer l'utilisation du vrai modèle.
2. Exécuter :
   ```
   python app.py
   ```
3. Accéder à `http://127.0.0.1:5000/`

Endpoints utiles
- GET / : page principale (rend template `index.html`)
- GET /api/movies : retourne les films groupés par cluster (JSON)
- POST /api/recommend : corps JSON { "title": "Nom du film" } → recommandations (JSON)
- GET /api/analysis : analyse courte de l'app (fichiers tentés, état du chargement)
- GET /api/is_real_model : renvoie { uses_real_model: bool, message: string } — indique si le vrai modèle est chargé

Activer le vrai modèle KMeans
- Fournir deux fichiers à la racine :
  - `kmeans_model.pkl` : modèle scikit-learn KMeans sérialisé (joblib)
  - `movie_features_columns.pkl` : liste/array des noms de features utilisés pour construire les vecteurs d'entrée
- Redémarrer l'application. Le démarrage affichera un message indiquant si le modèle et les features ont été chargés.
- Remplacer la logique simulée dans `cluster_movies()` et `recommend()` pour utiliser `kmeans_model.predict(...)` et calculer la similarité sur les vraies features.

Exemples d'appels
- Vérifier si le vrai modèle est chargé :
  ```
  curl http://127.0.0.1:5000/api/is_real_model
  ```
- Obtenir analyse rapide :
  ```
  curl http://127.0.0.1:5000/api/analysis
  ```
- Demander recommandations (JSON) :
  ```
  curl -X POST -H "Content-Type: application/json" \
    -d '{"title":"Inception"}' \
    http://127.0.0.1:5000/api/recommend
  ```

Notes
- Les affichages utilisent des posters externes (TMDB) ; vérifier la connectivité réseau.
- Pour production, remplacer `app.secret_key` et désactiver `debug=True`.
