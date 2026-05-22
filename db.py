import mysql.connector

def create_database():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz"
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS skygeek")
    conn.close()


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="skygeek"
    )


def create_url_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cat_url_table (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cat_url TEXT,
            status VARCHAR(20) DEFAULT 'pending'
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def insert_url(urls):
    conn = get_connection()
    cursor = conn.cursor()

    data = [(u,) for u in urls]

    cursor.executemany(
        "INSERT IGNORE INTO cat_url_table (cat_url) VALUES (%s)",
        data
    )

    conn.commit()
    cursor.close()
    conn.close()


def create_product_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(500),
            url TEXT,
            image TEXT,
            price VARCHAR(100),
            availability VARCHAR(100),
            category_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def insert_product(name, url, image, price, availability, category_url):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        INSERT INTO products (name, url, image, price, availability, category_url)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        name,
        url,
        image,
        price,
        availability,
        category_url
    )

    cursor.execute(sql, values)

    conn.commit()
    cursor.close()
    conn.close()