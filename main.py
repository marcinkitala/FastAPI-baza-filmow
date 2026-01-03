from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
import sqlite3
from typing import Any

app = FastAPI()

# refaktoryzacja - funkcja łącząca się z bazą danych
def execute_query(query: str, params: tuple = (), fetchall: bool = False, fetchone: bool = False):
    db = sqlite3.connect('movies-extended.db')
    cursor = db.cursor()
    cursor.execute(query, params)
    
    result = None
    if fetchall:
        result = cursor.fetchall()
    elif fetchone:
        result = cursor.fetchone()
    
    db.commit()
    row_count = cursor.rowcount
    last_id = cursor.lastrowid
    db.close()
    return result, row_count, last_id

# nowe get all refaktoryzacja
@app.get("/")
def read_root(request: Request):
    return {"message": "Aplikacja do obsługi bazy filmów"}

# nowe get refaktoryzacja
@app.get('/movies')
def get_movies():
    movies, _, _ = execute_query('SELECT id, title, year, director, description FROM movie', fetchall=True)
    return [{"id": m[0], "title": m[1], "year": m[2], "director": m[3], "description": m[4]} for m in movies]

# nowe add refaktoryzacja
@app.post("/movies")
def add_movie(params: dict[str, Any]):
    query = 'INSERT INTO movie (title, year, director, description) VALUES (?, ?, ?, ?)'
    data = (params.get("title"), params.get("year"), params.get("director"), params.get("description"))
    _, _, new_id = execute_query(query, data)
    return {"message": "Movie added", "id": new_id}

# nowe get movie po id refaktoryzacja
@app.get('/movies/{movie_id}')
def get_single_movie(movie_id: int):
    query = 'SELECT id, title, year, director, description FROM movie WHERE id = ?'
    movie, _, _ = execute_query(query, (movie_id,), fetchone=True)
    if movie is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono filmu o tym ID")
    return {'id': movie[0], 'title': movie[1], 'year': movie[2], 'director': movie[3], 'description': movie[4]}

# nowe delete movie po ID refaktoryzacja
@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    _, count, _ = execute_query('DELETE FROM movie WHERE id = ?', (movie_id,))
    if count == 0:
        raise HTTPException(status_code=404, detail="Film nie istnieje")
    return {"message": "Movie deleted"}

# nowe update movie refaktoryzacja
@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, params: dict[str, Any]):

    title = params.get("title")
    year = params.get("year")
    director = params.get("director")
    description = params.get("description")

    query = 'UPDATE movie SET title=?, year=?, director=?, description=? WHERE id=?'
    _, count, _ = execute_query(query, (title, year, director, description, movie_id))

    if count == 0:
        raise HTTPException(status_code=404, detail="Nie znaleziono filmu do edycji")
    
    return {"message": "Movie updated"}

# nowe delete refaktoryzacja
@app.delete("/movies")
def delete_all_movies():
    _, count, _ = execute_query('DELETE FROM movie')
    return {"message": f"Deleted all {count} movies."}


# zadanie 8 nowe endpointy dotyczące aktorów

#1. GET http://127.0.0.1:8000/actors
@app.get('/actors')
def get_actors():
    actors, _, _ = execute_query('SELECT id, name, surname FROM actor', fetchall=True)
    return [{"id": a[0], "name": a[1], "surname": a[2]} for a in actors]

#2. GET http://127.0.0.1:8000/actors/{id}
@app.get('/actors/{actor_id}')
def get_single_actor(actor_id: int):
    actor, _, _ = execute_query('SELECT id, name, surname FROM actor WHERE id = ?', (actor_id,), fetchone=True)
    if not actor:
        raise HTTPException(status_code=404, detail="Nie znaleziono aktora")
    return {"id": actor[0], "name": actor[1], "surname": actor[2]}

#3. POST http://127.0.0.1:8000/actors
@app.post('/actors')
def add_actor(params: dict[str, Any]):
    name = params.get("name")
    surname = params.get("surname")

    if not name:
        raise HTTPException(status_code=400, detail="Imię aktora jest wymagane")
    if not surname:
        raise HTTPException(status_code=400, detail="Nazwisko aktora jest wymagane")
    
    query = 'INSERT INTO actor (name, surname) VALUES (?, ?)'
    _, _, new_id = execute_query(query, (name, surname))
    return {"message": "Actor added", "id": new_id}

#4. DELETE http://127.0.0.1:8000/actors/{id}
@app.delete("/actors/{actor_id}")
def delete_actor(actor_id: int):
    _, count, _ = execute_query('DELETE FROM actor WHERE id = ?', (actor_id,))
    if count == 0:
        raise HTTPException(status_code=404, detail="Nie znaleziono aktora do usunięcia")
    return {"message": "Actor deleted."}

#5. PUT http://127.0.0.1:8000/actors/{id}
@app.put("/actors/{actor_id}")
def update_actor(actor_id: int, params: dict[str, Any]):
    name = params.get("name")
    surname = params.get("surname")
    
    query = 'UPDATE actor SET name = ?, surname = ? WHERE id = ?'
    _, count, _ = execute_query(query, (name, surname, actor_id))
    
    if count == 0:
        raise HTTPException(status_code=404, detail="Nie znaleziono aktora")
    return {"message": "Actor updated"}

# endpoint pobierający aktorów dla danego filmu - GET http://127.0.0.1:8000/movies/{movie_id}/actors
@app.get('/movies/{movie_id}/actors')
def get_movie_actors(movie_id: int):
    query = '''
        SELECT a.id, a.name, a.surname 
        FROM actor a
        JOIN movie_actor_through ma ON a.id = ma.actor_id
        WHERE ma.movie_id = ?
    '''
    actors, _, _ = execute_query(query, (movie_id,), fetchall=True)
    return [{"id": a[0], "name": a[1]} for a in actors]