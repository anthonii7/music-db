import sqlite3

connection = sqlite3.connect("music.db")
cursor = connection.cursor()

# SQLite doesn't check foreign keys unless you turn it on
cursor.execute("PRAGMA foreign_keys = ON")

# start fresh each run so the data doesn't get added twice
cursor.execute("DROP TABLE IF EXISTS albums")
cursor.execute("DROP TABLE IF EXISTS artists")

cursor.execute("""
    CREATE TABLE artists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        genre TEXT
    )
""")

cursor.execute("""
    CREATE TABLE albums (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        year INTEGER,
        artist_id INTEGER,
        FOREIGN KEY (artist_id) REFERENCES artists(id)
    )
""")

artists = [
    ("Kendrick Lamar", "Hip-Hop"),
    ("Fleetwood Mac", "Rock"),
    ("Daft Punk", "Electronic"),
]
cursor.executemany("INSERT INTO artists (name, genre) VALUES (?, ?)", artists)

# artist_id matches the order above: 1 = Kendrick, 2 = Fleetwood Mac, 3 = Daft Punk
albums = [
    ("good kid, m.A.A.d city", 2012, 1),
    ("To Pimp a Butterfly", 2015, 1),
    ("DAMN.", 2017, 1),
    ("Rumours", 1977, 2),
    ("Tusk", 1979, 2),
    ("Discovery", 2001, 3),
    ("Random Access Memories", 2013, 3),
]
cursor.executemany("INSERT INTO albums (title, year, artist_id) VALUES (?, ?, ?)", albums)

connection.commit()

# build a lookup of artist id -> (name, genre) so each album can show its artist
cursor.execute("SELECT id, name, genre FROM artists")
artist_lookup = {}
for artist_id, name, genre in cursor.fetchall():
    artist_lookup[artist_id] = (name, genre)

print("All albums:\n")
cursor.execute("SELECT title, year, artist_id FROM albums")
for title, year, artist_id in cursor.fetchall():
    name, genre = artist_lookup[artist_id]
    print(f"  {title} ({year}) belongs to {name} - {genre}")

# test the foreign key: artist 99 doesn't exist, so this should be rejected
try:
    cursor.execute("INSERT INTO albums (title, year, artist_id) VALUES (?, ?, ?)", ("Fake Album", 2020, 99))
    connection.commit()
except sqlite3.IntegrityError as error:
    print(f"\nForeign key works - blocked an album for artist 99: {error}")

connection.close()
print("\nConnection closed.")
