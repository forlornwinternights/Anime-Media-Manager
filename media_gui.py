
import sqlite3
import tkinter as tk
from tkinter import scrolledtext, messagebox


from medianew import (
    get_titles,
    get_classics,
    get_high_rated_titles,
    get_unique_genres,
    get_average_rating,
    get_highest_rating,
    display_media_info, 
    filter_by_rating_input,  
    save_classics_to_file,
    save_high_rated_to_file,
    favorite_media,
    current_year,
    search_anime_api,
    save_to_database,
    init_database,
    delete_entry_from_db,
    get_all_media_from_db
)


def fetch_media_details(title):
    
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT year, rating, genres FROM media WHERE title = ?", (title,))
    row = cursor.fetchone()
    conn.close()
    return row  

def format_media_info(title):
   
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT year, rating, genres, synopsis FROM media WHERE title = ?", (title,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        years_ago = current_year - row[0]
        output = f"Found: {title}\n"
        output += f"  Year: {row[0]} ({years_ago} years ago)\n"
        output += f"  Rating: {row[1]}\n"
        output += f"  Genres: {row[2]}\n"
        if title == favorite_media:
            output += f"  ⭐ {title} is your favorite series! ⭐"
        return output
    else:
        return f"'{title}' not found in the database."

def filter_ratings_gui(min_rating, max_rating=10.0):
    
    conn = sqlite3.connect("media.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, year, rating FROM media WHERE rating BETWEEN ? AND ? ORDER BY rating DESC", (min_rating, max_rating))
    rows = cursor.fetchall()
    conn.close()
    
    output = f"Titles with rating between {min_rating} and {max_rating}:\n"
    output += "-" * 40 + "\n"
    if rows:
        for title, year, rating in rows:
            output += f"  {title} ({year}) - Rating: {rating}\n"
    else:
        output += "  No titles found in this range."
    return output


def main_gui():
   
    root = tk.Tk()
    root.title("Media Collection Manager")
    root.geometry("600x700")  

    init_database()
    
    output_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=25, font=("Consolas", 10))
    output_area.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

    
    def show_output(text):
        output_area.delete(1.0, tk.END)  
        output_area.insert(tk.END, text)  

   
    button_frame = tk.Frame(root)
    button_frame.pack(pady=5)

   
    def cmd_show_all():
        output = get_all_media_from_db()
        show_output(output)

    btn_all = tk.Button(button_frame, text="View All", width=12, command=cmd_show_all)
    btn_all.grid(row=0, column=0, padx=5)

  
    def cmd_show_classics():
        classics = get_classics()
        if not classics:
            show_output("No classics found before 2010.")
            return
        output = "Classics (before 2010):\n" + "-"*20 + "\n"
        for title in classics:
            row = fetch_media_details(title)
            if row:
                output += f"  {title} ({row[0]})\n"
        show_output(output)
    

    btn_classics = tk.Button(button_frame, text="Classics", width=12, command=cmd_show_classics)
    btn_classics.grid(row=0, column=1, padx=5)

    def cmd_show_high_rated():
        high = get_high_rated_titles()
        if not high:
            show_output("No high-rated titles found (> 8.5).")
            return
        output = "High Rated (> 8.5):\n" + "-"*20 + "\n"
        for title in high:
            row = fetch_media_details(title)
            if row:
                output += f"  {title} (Rating: {row[1]})\n"   
        show_output(output)


    btn_high = tk.Button(button_frame, text="High Rated", width=12, command=cmd_show_high_rated)
    btn_high.grid(row=0, column=2, padx=5)

  
    def cmd_show_stats():
        avg = get_average_rating()
        highest = get_highest_rating()
        unique = get_unique_genres()
        output = "STATISTICS\n" + "-"*20 + "\n"
        output += f"Average Rating: {avg:.2f}\n"
        output += f"Highest Rating: {highest}\n"
        output += f"Unique Genres: {', '.join(sorted(unique))}\n"
        conn = sqlite3.connect("media.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM media")
        total = cursor.fetchone()[0]
        conn.close()
        output += f"Total Titles: {total}"
        show_output(output)

    btn_stats = tk.Button(button_frame, text="Statistics", width=12, command=cmd_show_stats)
    btn_stats.grid(row=0, column=3, padx=5)

   
    def cmd_save():
        save_classics_to_file()
        save_high_rated_to_file()
        show_output("Reports saved successfully!\nCheck your folder for classics.txt and high_rated.txt")

    btn_save = tk.Button(button_frame, text="Save Reports", width=12, command=cmd_save)
    btn_save.grid(row=0, column=4, padx=5)

   
    search_frame = tk.Frame(root)
    search_frame.pack(pady=10)

    lbl_search = tk.Label(search_frame, text="Enter Title:")
    lbl_search.grid(row=0, column=0, padx=5)

    entry_title = tk.Entry(search_frame, width=30)
    entry_title.grid(row=0, column=1, padx=5)

    def cmd_lookup():
        title = entry_title.get().strip()
        if not title:
            show_output("Please enter a title.")
            return
        result = format_media_info(title)
        show_output(result)

    btn_lookup = tk.Button(search_frame, text="Look Up", width=10, command=cmd_lookup)
    btn_lookup.grid(row=0, column=2, padx=5)

   
    filter_frame = tk.Frame(root)
    filter_frame.pack(pady=10)

    api_frame = tk.Frame(root)
    api_frame.pack(pady=10)

    lbl_api = tk.Label(api_frame, text="Search Online (AniList):")
    lbl_api.grid(row=0, column=0, padx=5)

    entry_api = tk.Entry(api_frame, width=30)
    entry_api.grid(row=0, column=1, padx=5)

    last_search_data = [None]

    def cmd_api_search():
        title = entry_api.get().strip()
        formatted_result, raw_data = search_anime_api(title)
        show_output(formatted_result)
        last_search_data[0] = raw_data 

    def cmd_save_to_db():
        raw_data = last_search_data[0]
        if raw_data is None:
            show_output("Please search for a title first before saving.")
            return
        
        result = save_to_database(
            raw_data["title"],
            raw_data["year"],
            raw_data["rating"],
            raw_data["genres"],
            raw_data["synopsis"]
        )

        show_output(result)

    btn_api = tk.Button(api_frame, text="Search API", width=10, command=cmd_api_search)
    btn_api.grid(row=0, column=2, padx=5)

    btn_api_save = tk.Button(api_frame, text="Save to DB", width=12, command=cmd_save_to_db)
    btn_api_save.grid(row=0, column=3, padx=5)

    lbl_rating = tk.Label(filter_frame, text="Min Rating (0-10):")
    lbl_rating.grid(row=0, column=0, padx=5)

    entry_rating = tk.Entry(filter_frame, width=10)
    entry_rating.grid(row=0, column=1, padx=5)

    def cmd_filter():
        try:
            min_val = float(entry_rating.get())
            if min_val < 0 or min_val > 10:
                show_output("Please enter a number between 0 and 10.")
                return
            result = filter_ratings_gui(min_val)
            show_output(result)
        except ValueError:
            show_output("Invalid input. Please enter a valid number.")

    btn_filter = tk.Button(filter_frame, text="Filter by Rating", width=15, command=cmd_filter)
    btn_filter.grid(row=0, column=2, padx=5)
 
    delete_frame = tk.Frame(root)
    delete_frame.pack(pady=10)

    lbl_delete = tk.Label(delete_frame, text="Delete Title:")
    lbl_delete.grid(row=0, column=0, padx=5)

    entry_delete = tk.Entry(delete_frame, width=30)
    entry_delete.grid(row=0, column=1, padx=5)

    def cmd_delete():
        title = entry_delete.get().strip()
        if not title:
            show_output("Please enter a title to delete.")
            return
        result = delete_entry_from_db(title)
        show_output(result)


    btn_delete = tk.Button(delete_frame, text="Delete Entry", width=12, command=cmd_delete)
    btn_delete.grid(row=0, column=2, padx=5)
    
    root.mainloop()


if __name__ == "__main__":
    main_gui()