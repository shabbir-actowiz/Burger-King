import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "actowiz",
}

DATABASE = 'burger_king'


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_connection_thread():
    return mysql.connector.connect(**{**DB_CONFIG, "database": DATABASE})


def create_database(cursor):
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE}")
    cursor.execute(f"USE {DATABASE}")


def create_table(cursor):
    cursor.execute("""CREATE TABLE IF NOT EXISTS stores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    link TEXT,
    address TEXT,
    state VARCHAR(255),
    phone VARCHAR(50),
    timings VARCHAR(255)
);""")


def insert_data(cursor, data):
    if not data:
        return

    query = """
        INSERT INTO stores (link, address, state, phone, timings)
        VALUES (%s, %s, %s, %s, %s)
    """

    values = [
        (
            item.get("link"),
            item.get("address"),
            item.get("state"),
            item.get("phone"),
            item.get("time"),
        )
        for item in data
    ]

    cursor.executemany(query, values)
    print(f"Inserted {len(data)} records")
