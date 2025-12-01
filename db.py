# db.py
import sqlite3
import pandas as pd
from datetime import datetime

DB_FILE = "prices.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    # reliability + referential integrity
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            supplier_id INTEGER NOT NULL,
            brand       TEXT,
            category    TEXT NOT NULL,             -- Gros, Demi-Gros, Detail, Revendeur
            price       REAL NOT NULL,
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (product_id)  REFERENCES products(id)  ON DELETE CASCADE,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE
        )
    """)

    # helpful indexes
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_product   ON prices(product_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_supplier  ON prices(supplier_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_category  ON prices(category)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_prices_created   ON prices(created_at)")

    conn.commit()
    conn.close()

# ---------------- Products ----------------
def add_product(name: str) -> tuple[bool, str]:
    name = (name or "").strip()
    if not name:
        return False, "Product name is empty."
    conn = get_connection()
    try:
        conn.execute("INSERT INTO products(name) VALUES (?)", (name,))
        conn.commit()
        return True, f"Added product: {name}"
    except sqlite3.IntegrityError:
        return False, "Product already exists."
    finally:
        conn.close()

def get_products_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT id, name FROM products ORDER BY name", conn)
    conn.close()
    return df

def delete_product(product_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

# ---------------- Suppliers ----------------
def add_supplier(name: str) -> tuple[bool, str]:
    name = (name or "").strip()
    if not name:
        return False, "Supplier name is empty."
    conn = get_connection()
    try:
        conn.execute("INSERT INTO suppliers(name) VALUES (?)", (name,))
        conn.commit()
        return True, f"Added supplier: {name}"
    except sqlite3.IntegrityError:
        return False, "Supplier already exists."
    finally:
        conn.close()

def get_suppliers_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT id, name FROM suppliers ORDER BY name", conn)
    conn.close()
    return df

def delete_supplier(supplier_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM suppliers WHERE id=?", (supplier_id,))
    conn.commit()
    conn.close()

# ---------------- Prices ----------------
CATEGORIES = ["Gros", "Demi-Gros", "Detail", "Revendeur"]

def add_price(product_id: int, supplier_id: int, category: str, price: float, brand: str | None = None,
              created_at: str | None = None):
    if created_at is None:
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    conn.execute("""
        INSERT INTO prices(product_id, supplier_id, brand, category, price, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (product_id, supplier_id, brand, category, float(price), created_at))
    conn.commit()
    conn.close()

def delete_price(price_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM prices WHERE id=?", (price_id,))
    conn.commit()
    conn.close()

def get_all_prices_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT p.id,
               pr.name AS product,
               s.name  AS supplier,
               p.brand,
               p.category,
               p.price,
               p.created_at
        FROM prices p
        JOIN products pr ON pr.id = p.product_id
        JOIN suppliers s ON s.id = p.supplier_id
        ORDER BY p.created_at DESC
    """, conn)
    conn.close()
    return df

def get_prices_by_product_df(product_id: int, supplier_id: int | None = None,
                             categories: list[str] | None = None,
                             start: str | None = None, end: str | None = None) -> pd.DataFrame:
    sql = """
        SELECT p.id, pr.name AS product, s.name AS supplier, p.brand, p.category, p.price, p.created_at
        FROM prices p
        JOIN products pr ON pr.id = p.product_id
        JOIN suppliers s ON s.id = p.supplier_id
        WHERE p.product_id = ?
    """
    params = [product_id]
    if supplier_id:
        sql += " AND p.supplier_id = ?"
        params.append(supplier_id)
    if categories:
        sql += f" AND p.category IN ({','.join('?'*len(categories))})"
        params.extend(categories)
    if start:
        sql += " AND date(p.created_at) >= date(?)"
        params.append(start)
    if end:
        sql += " AND date(p.created_at) <= date(?)"
        params.append(end)
    sql += " ORDER BY p.price ASC, p.created_at DESC"

    conn = get_connection()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df

def get_prices_by_supplier_df(supplier_id: int, product_id: int | None = None,
                              categories: list[str] | None = None,
                              start: str | None = None, end: str | None = None) -> pd.DataFrame:
    sql = """
        SELECT p.id, pr.name AS product, s.name AS supplier, p.brand, p.category, p.price, p.created_at
        FROM prices p
        JOIN products pr ON pr.id = p.product_id
        JOIN suppliers s ON s.id = p.supplier_id
        WHERE p.supplier_id = ?
    """
    params = [supplier_id]
    if product_id:
        sql += " AND p.product_id = ?"
        params.append(product_id)
    if categories:
        sql += f" AND p.category IN ({','.join('?'*len(categories))})"
        params.extend(categories)
    if start:
        sql += " AND date(p.created_at) >= date(?)"
        params.append(start)
    if end:
        sql += " AND date(p.created_at) <= date(?)"
        params.append(end)
    sql += " ORDER BY pr.name ASC, p.created_at DESC"

    conn = get_connection()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df
