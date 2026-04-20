from database import get_db_connection

def init_db():
    conn = get_db_connection()

    with open("sql/schema.sql", "r") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()