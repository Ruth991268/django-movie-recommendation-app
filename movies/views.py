import requests
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import redirect, render

from reviews.models import Movie, Review
from .catalog import CATALOG, FULL_FILMS, GENRES, recommend
from .models import FavoriteMovie


def fetch_from_omdb(params):
    if not settings.OMDB_API_KEY:
        return None
    try:
        response = requests.get("https://www.omdbapi.com/",
                                params={**params, "apikey": settings.OMDB_API_KEY}, timeout=4)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError):
        return None


def movie_list_html(request):
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    top = bool(request.GET.get("top_rated"))
    films = list(CATALOG.values())
    notice = ""
    if query:
        films = [film for film in films if query.casefold() in film["Title"].casefold()]
        data = fetch_from_omdb({"s": query, "type": "movie", "page": request.GET.get("page", 1)})
        seen = {film["imdbID"] for film in films}
        if data:
            films.extend(film for film in data.get("Search", []) if film["imdbID"] not in seen)
        if not data or (data.get("Response") == "False" and data.get("Error") != "Movie not found!"):
            notice = "Showing matches from the house collection. Live search is unavailable."
    elif genre:
        films = [film for film in films if genre in film["Genre"].split(", ")]
    elif top:
        scores = Review.objects.exclude(movie=None).values("movie_id", "movie__title").annotate(
            score=Avg("rating")).order_by("-score", "movie__title")
        films = [{**CATALOG.get(row["movie_id"], {"imdbID": row["movie_id"],
                  "Title": row["movie__title"]}), "score": row["score"]} for row in scores]
    return render(request, "movies/movie_list.html", {
        "movies": films, "genres": GENRES, "genre": genre, "query": query,
        "top": top, "notice": notice, "featured": CATALOG["tt2543164"],
        "watchable": [CATALOG[film_id] for film_id in FULL_FILMS],
    })


def movie_detail_html(request, movie_id):
    """Fetches and displays detailed information for a single movie."""
    # Fetch movie details from OMDB
    movie_data = CATALOG.get(movie_id) or fetch_from_omdb({'i': movie_id, 'plot': 'full'})
    if not movie_data or movie_data.get('Response') == 'False':
        return render(request, 'movies/unavailable.html', {'message': f"Movie with ID '{movie_id}' not found."}, status=404)

    # Find or create movie in local DB to associate reviews with
    movie, created = Movie.objects.get_or_create(
        imdb_id=movie_id,
        defaults={'title': movie_data.get('Title', 'N/A')}
    )

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        rating = request.POST.get('rating')
        content = request.POST.get('content')
        error_message = None

        try:
            rating_int = int(rating)
            if not 1 <= rating_int <= 10:
                raise ValueError("Rating must be between 1 and 10.")

            if content:
                Review.objects.create(user=request.user, movie=movie, rating=rating_int, content=content)
                return redirect('movies-detail-html', movie_id=movie_id)
        except (ValueError, TypeError):
            error_message = "Invalid rating. Please provide a number between 1 and 10."
        
        # Re-render page with error if submission fails
        reviews = Review.objects.filter(movie=movie).order_by('-created_at')
        context = {'movie': movie_data, 'reviews': reviews, 'error_message': error_message, 'video_id': FULL_FILMS.get(movie_id)}
        return render(request, 'movies/movie_detail.html', context)

    reviews = Review.objects.filter(movie=movie).order_by('-created_at')
    saved = request.user.is_authenticated and FavoriteMovie.objects.filter(
        user=request.user, movie_id=movie_id).exists()
    return render(request, "movies/movie_detail.html", {
        "movie": movie_data, "reviews": reviews, "saved": saved, "video_id": FULL_FILMS.get(movie_id),
        "match": recommend(movie_data) if movie_id in CATALOG else None,
    })


@login_required
def toggle_favorite_view(request):
    """Add or remove a movie from the user's favorites."""
    if request.method == 'POST':
        movie_id = request.POST.get('movie_id')
        movie_title = request.POST.get('movie_title')
        poster_url = request.POST.get('poster_url')

        favorite, created = FavoriteMovie.objects.get_or_create(
            user=request.user,
            movie_id=movie_id,
            defaults={'movie_title': movie_title, 'poster_url': poster_url}
        )

        if not created:
            # If the favorite already existed, delete it
            favorite.delete()

    return redirect('movie-favorites')

@login_required
def favorite_list_view(request):
    favorites = FavoriteMovie.objects.filter(user=request.user)
    saved_ids = {item.movie_id for item in favorites}
    match = None
    for item in favorites:
        if item.movie_id in CATALOG:
            match = recommend(CATALOG[item.movie_id], exclude=saved_ids)
            if match:
                break
    return render(request, "movies/favorites.html", {"favorites": favorites, "match": match})
