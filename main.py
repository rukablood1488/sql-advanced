import sqlite3

DB_NAME = "shop.db"

def connect_db():
    return sqlite3.connect(DB_NAME)


def create_tables(cursor):
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        order_date DATE NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    """)


def insert_initial_data(cursor):
    cursor.executescript("""
    INSERT INTO products (name, category, price) VALUES
    ('iPhone 14', 'смартфони', 32000),
    ('Samsung Galaxy S23', 'смартфони', 28000),
    ('MacBook Air M1', 'ноутбуки', 42000),
    ('Dell XPS 13', 'ноутбуки', 38000),
    ('iPad Air', 'планшети', 25000),
    ('Samsung Galaxy Tab S8', 'планшети', 23000);

    INSERT INTO customers (first_name, last_name, email) VALUES
    ('Іван', 'Петренко', 'ivan.petrenko@gmail.com'),
    ('Олена', 'Коваль', 'olena.koval@gmail.com'),
    ('Андрій', 'Шевченко', 'andriy.shevchenko@gmail.com');

    INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES
    (1, 1, 1, '2026-02-01'),
    (1, 3, 1, '2026-02-02'),
    (2, 2, 2, '2026-02-02'),
    (3, 5, 1, '2026-02-03'),
    (3, 1, 1, '2026-02-03');
    """)


def menu():
    print("""
===== Онлайн-магазин електроніки =====
1 - Сумарний обсяг продажів
2 - Кількість замовлень по клієнтах
3 - Середній чек замовлення
4 - Найпопулярніша категорія
5 - Кількість товарів по категоріях
6 - Підвищити ціни смартфонів на 10%
0 - Вихід
""")


def main():
    conn = connect_db()
    cursor = conn.cursor()

    create_tables(cursor)

    try:
        insert_initial_data(cursor)
        conn.commit()
    except sqlite3.IntegrityError:
        pass

    while True:
        menu()
        choice = input("Ваш вибір: ")

        if choice == "1":
            cursor.execute("""
                SELECT SUM(p.price * o.quantity)
                FROM orders o
                JOIN products p ON o.product_id = p.product_id
            """)
            print("Сумарний обсяг продажів:", cursor.fetchone()[0])

        elif choice == "2":
            cursor.execute("""
                SELECT c.first_name, c.last_name, COUNT(o.order_id)
                FROM customers c
                JOIN orders o ON c.customer_id = o.customer_id
                GROUP BY c.customer_id
            """)
            for row in cursor.fetchall():
                print(row)

        elif choice == "3":
            cursor.execute("""
                SELECT AVG(order_total) FROM (
                    SELECT o.order_id, SUM(p.price * o.quantity) AS order_total
                    FROM orders o
                    JOIN products p ON o.product_id = p.product_id
                    GROUP BY o.order_id
                )
            """)
            print("Середній чек:", cursor.fetchone()[0])

        elif choice == "4":
            cursor.execute("""
                SELECT p.category, COUNT(o.order_id)
                FROM orders o
                JOIN products p ON o.product_id = p.product_id
                GROUP BY p.category
                ORDER BY COUNT(o.order_id) DESC
                LIMIT 1
            """)
            print("Найпопулярніша категорія:", cursor.fetchone())

        elif choice == "5":
            cursor.execute("""
                SELECT category, COUNT(*)
                FROM products
                GROUP BY category
            """)
            for row in cursor.fetchall():
                print(row)

        elif choice == "6":
            cursor.execute("""
                UPDATE products
                SET price = price * 1.10
                WHERE category = 'смартфони'
            """)
            print("Ціни смартфонів оновлено")

        elif choice == "0":
            save = input("Зберегти зміни? (y/n): ").lower()
            if save == "y":
                conn.commit()
                print("Зміни збережено")
            else:
                conn.rollback()
                print("Зміни скасовано")
            break

        else:
            print("Невірний вибір")

    conn.close()


if __name__ == "__main__":
    main()