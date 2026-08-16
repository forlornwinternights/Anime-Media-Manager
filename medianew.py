
import requests
import sqlite3
import re




favorite_media = "Code Geass"   
current_year = 2026

def init_database():
   
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            year INTEGER,
            rating REAL,
            genres TEXT,
            synopsis TEXT
        )
    ''')
    conn.commit()
    conn.close()



def get_titles(media_dict=None):
    
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title FROM media ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def get_classics(media_dict=None, cutoff_year=2010):
   
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title FROM media WHERE year < ? ORDER BY title", (cutoff_year,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def get_high_rated_titles(media_dict=None, rating_threshold=8.5):
    
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title FROM media WHERE rating > ? ORDER BY title", (rating_threshold,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def get_unique_genres(media_dict=None):
    
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT genres FROM media")
    rows = cursor.fetchall()
    conn.close()
    
    unique = set()
    for (genres_str,) in rows:
        if genres_str:
            for g in genres_str.split(", "):
                unique.add(g)
    return unique

def get_average_rating(media_dict=None):

    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(rating) FROM media")
    result = cursor.fetchone()[0]
    conn.close()
    return result if result is not None else 0.0

def get_highest_rating(media_dict=None):
   
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(rating) FROM media")
    result = cursor.fetchone()[0]
    conn.close()
    return result if result is not None else 0.0

def get_all_media_from_db():
   
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, year, rating, genres, synopsis FROM media ORDER BY title")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return "The database is currently empty."
    
    output = "--- DATABASE CONTENTS ---\n"
    output += f"Total entries: {len(rows)}\n"
    output += "-" * 40 + "\n"
    
    for row in rows:
        output += f"Title: {row[1]}\n"
        output += f"  Year: {row[2]}\n"
        output += f"  Rating: {row[3]}\n"
        output += f"  Genres: {row[4]}\n"
        synopsis = row[5] if row[5] else "No synopsis"
        if len(synopsis) > 200:
            synopsis = synopsis[:200] + "..."
        output += f"  Synopsis: {synopsis}\n"
        output += "-" * 20 + "\n"
    
    return output

def display_media_info(media_dict=None, title=None):
    
    if not title:
        return False
        
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT year, rating, genres, synopsis FROM media WHERE title = ?", (title,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        years_ago = current_year - row[0]
        print(f"Found: {title}, Year: ({row[0]}) ({years_ago} years ago), Rating: ({row[1]}), Genre: ({row[2]})")
        return True
    else:
        print(f"{title} not found in the database. Please try again or type 'exit' to quit.")
        return False

def filter_by_rating_input(media_dict=None, max_rating=10.0):
    
    while True: 
        try:
            min_rating = float(input(f"Enter a minimum rating (0.0 to {max_rating}): "))
            if 0 <= min_rating <= max_rating:
                break
            else:
                print(f"Please enter a number between 0.0 and {max_rating}.")
        except ValueError:
            print("Invalid input. Please enter a valid number.")
    
    init_database()
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, year, rating FROM media WHERE rating BETWEEN ? AND ? ORDER BY rating DESC", (min_rating, max_rating))
    rows = cursor.fetchall()
    conn.close()
    
    print(f"Titles with rating above {min_rating} to {max_rating}:")
    if rows:
        for title, year, rating in rows:
            print(f"{title}:({year}) - Rating: {rating}")
    else:
        print("No titles found in this range.")
    print(f"These are all the shows from {min_rating} to {max_rating} rating range.")


def save_to_database(title, year, rating, genres, synopsis=""):
    
    if not title or title == "N/A":
        return "Error: Invalid title. Cannot save."
    
    try:
        init_database()
        conn = sqlite3.connect("media.db")
        cursor = conn.cursor()
        
        if isinstance(genres, list):
            genres_str = ", ".join(genres)
        else:
            genres_str = genres
        
        cursor.execute('''
            INSERT OR IGNORE INTO media (title, year, rating, genres, synopsis)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, year, rating, genres_str, synopsis))
        
        conn.commit()
        
        if cursor.rowcount > 0:
            result = f"Successfully saved '{title}' to the database!"
        else:
            result = f"'{title}' already exists in the database. No duplicates added."
        
        conn.close()
        return result
        
    except Exception as e:
        return f"Database error: {e}"

def delete_entry_from_db(title):
    
    if not title or title.strip() == "":
        return "Error: Please provide a valid title to delete."
    
    try:
        init_database()
        conn = sqlite3.connect("media.db")
        cursor = conn.cursor()
        
        cursor.execute("SELECT title FROM media WHERE title = ?", (title,))
        exists = cursor.fetchone()
        
        if not exists:
            conn.close()
            return f"Error: '{title}' not found in the database."
        
        cursor.execute("DELETE FROM media WHERE title = ?", (title,))
        conn.commit()
        conn.close()
        
        return f"Successfully deleted '{title}' from the database."
        
    except Exception as e:
        return f"Database error while deleting: {e}"

def save_classics_to_file(media_dict=None, filename="classics.txt"):
    
    classics = get_classics()
    with open(filename, "w") as file:
        for title in classics:
            file.write(title + "\n")
    print(f"Classics saved to {filename}")

def save_high_rated_to_file(media_dict=None, filename="high_rated.txt"):
    
    high_rated = get_high_rated_titles()
    with open(filename, "w") as file:
        for title in high_rated:
            file.write(title + "\n")
    print(f"{len(high_rated)} high rated titles saved to {filename}")



def search_anime_api(title):
   
    if not title.strip():
        return "Please enter a title to search.", None

    query = """
    query ($search: String) {
        Media (search: $search, type: ANIME) {
            title {
                romaji
                english
            }
            startDate {
                year
            }
            averageScore
            genres
            description(asHtml: false)
        }
    }
    """
    
    variables = {'search': title}
    
    try:
        response = requests.post(
            'https://graphql.anilist.co',
            json={'query': query, 'variables': variables},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            media = data.get('data', {}).get('Media')
            
            if media:
            
                title_romaji = media.get('title', {}).get('romaji', 'N/A')
                title_english = media.get('title', {}).get('english', 'N/A')
                display_title = title_english if title_english != 'N/A' else title_romaji
                
                
                year = media.get('startDate', {}).get('year', 'N/A')
                
               
                score_raw = media.get('averageScore')
                if score_raw:
                    score_display = f"{score_raw / 10:.1f} / 10"
                    score_float = round(score_raw / 10, 1)
                else:
                    score_display = 'N/A'
                    score_float = None
                
                
                genres = media.get('genres', [])
                genre_str = ', '.join(genres) if genres else 'N/A'
                
                
                synopsis = media.get('description', 'No synopsis available.')
                synopsis = re.sub(r'<[^>]+>', '', synopsis)
                
                
                result = "\n--- ONLINE SEARCH RESULT (AniList) ---\n"
                result += f"Title: {display_title}\n"
                result += f"Year:  {year}\n"
                result += f"Score: {score_display}\n"
                result += f"Genres: {genre_str}\n"
                result += f"\nSynopsis: {synopsis}\n"
                
                raw_data = {
                    "title": display_title,
                    "year": year if year != 'N/A' else None,
                    "rating": score_float,
                    "genres": genres,
                    "synopsis": synopsis
                }
                
                return result, raw_data
            else:
                return f"No results found for '{title}'.", None
        else:
            return f"API error: {response.status_code}", None
            
    except requests.exceptions.ConnectionError:
        return "Network error: Please check your internet connection.", None
    except Exception as e:
        return f"An unexpected error occurred: {e}", None