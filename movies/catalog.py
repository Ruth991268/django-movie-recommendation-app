"""Editorial selections used for discovery even when OMDb is unavailable."""

FILMS = [
    ("tt2543164", "Arrival", 2016, "Denis Villeneuve", "Sci-Fi, Drama", "A linguist searches for common ground when twelve mysterious vessels arrive on Earth.", "orbit"),
    ("tt0816692", "Interstellar", 2014, "Christopher Nolan", "Sci-Fi, Adventure", "A pilot leaves his family for a journey through a wormhole, where time itself becomes an obstacle.", "eclipse"),
    ("tt0245429", "Spirited Away", 2001, "Hayao Miyazaki", "Animation, Adventure", "A girl takes a job in a bathhouse for spirits to find a way home for her family.", "lantern"),
    ("tt2278388", "The Grand Budapest Hotel", 2014, "Wes Anderson", "Comedy, Adventure", "A concierge and his young lobby boy become unlikely allies in a dispute over a stolen painting.", "hotel"),
    ("tt0062622", "2001: A Space Odyssey", 1968, "Stanley Kubrick", "Sci-Fi, Adventure", "A strange discovery on the Moon sends a spacecraft and its watchful computer toward Jupiter.", "orbit"),
    ("tt0118694", "In the Mood for Love", 2000, "Wong Kar-wai", "Romance, Drama", "Two neighbors in Hong Kong grow close through chance meetings and a shared suspicion.", "lantern"),
    ("tt0092067", "Castle in the Sky", 1986, "Hayao Miyazaki", "Animation, Adventure", "Two children follow a crystal pendant toward a lost city above the clouds.", "eclipse"),
    ("tt0120382", "The Truman Show", 1998, "Peter Weir", "Comedy, Drama", "A small-town insurance salesman begins to question the coincidences that shape his life.", "hotel"),
    ("tt1254207", "Big Buck Bunny", 2008, "Sacha Goedegebure", "Animation, Comedy", "A gentle rabbit devises a plan to outwit three woodland bullies.", "lantern"),
    ("tt1727587", "Sintel", 2010, "Colin Levy", "Animation, Fantasy", "A young traveler searches for a dragon she once rescued.", "eclipse"),
]

CATALOG = {
    imdb_id: dict(imdbID=imdb_id, Title=title, Year=year, Director=director,
                  Genre=genres, Plot=plot, art=art)
    for imdb_id, title, year, director, genres, plot, art in FILMS
}
# Full films published for embedding by the official Blender channel.
FULL_FILMS = {"tt1254207": "aqz-KE-bpKQ", "tt1727587": "eRsGyueVLvQ"}
GENRES = sorted({genre for film in CATALOG.values() for genre in film["Genre"].split(", ")})


def recommend(seed, exclude=()):
    """Prefer shared genres and break ties in editorial order."""
    tags = seed["Genre"].split(", ")
    matches = []
    for film in CATALOG.values():
        shared = [tag for tag in tags if tag in film["Genre"].split(", ")]
        if shared and film != seed and film["imdbID"] not in exclude:
            matches.append((len(shared), film, shared))
    if matches:
        _, film, shared = max(matches, key=lambda match: match[0])
        return {"film": film, "reason": " and ".join(shared), "seed": seed}
