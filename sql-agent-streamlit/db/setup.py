from sqlalchemy import create_engine, text
from faker import Faker
import random

fake = Faker()

def create_demo_db():
    engine = create_engine("sqlite:///demo.db")

    with engine.begin() as conn:

        conn.execute(text("DROP TABLE IF EXISTS customers"))
        conn.execute(text("DROP TABLE IF EXISTS products"))
        conn.execute(text("DROP TABLE IF EXISTS orders"))

        conn.execute(text("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT
        )
        """))

        conn.execute(text("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            price FLOAT
        )
        """))

        conn.execute(text("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER
        )
        """))

        for i in range(10):
            conn.execute(text("INSERT INTO customers (name, email) VALUES (:n, :e)"),
                         {"n": fake.name(), "e": fake.email()})

        for i in range(10):
            conn.execute(text("INSERT INTO products (name, price) VALUES (:n, :p)"),
                         {"n": fake.word(), "p": random.uniform(10, 100)})

        for i in range(20):
            conn.execute(text("""
                INSERT INTO orders (customer_id, product_id, quantity)
                VALUES (:c, :p, :q)
            """), {
                "c": random.randint(1, 10),
                "p": random.randint(1, 10),
                "q": random.randint(1, 5)
            })

    return engine