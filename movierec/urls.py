from django.contrib import admin
from django.urls import path, include

from movies.views import movie_list_html

urlpatterns = [
    path("", movie_list_html, name="home"),
    path("movies/", movie_list_html),
    path('admin/', admin.site.urls),
    path('api/movies/', include('movies.urls')),  # Important!
     path('api/reviews/', include('reviews.urls')),
       path('users/', include('users.urls')),
]
