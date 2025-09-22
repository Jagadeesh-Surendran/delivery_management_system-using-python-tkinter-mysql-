import mysql.connector
from mysql.connector import Error

# --- IMPORTANT: UPDATE YOUR MYSQL CREDENTIALS HERE ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',           # e.g., 'root'
    'password': 'Wethebest@2024',   # Your MySQL password
    'database': 'delivery_db'      # The database you created
}

def get_connection():
    """Get a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def add_delivery(customer_name, address, item, status):
    """Add a new delivery record to the database."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO deliveries (customer_name, address, item, status) VALUES (%s, %s, %s, %s)",
                       (customer_name, address, item, status))
        conn.commit()
        cursor.close()
        conn.close()

# THIS IS THE MISSING FUNCTION
def view_deliveries():
    """Fetch all delivery records from the database."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM deliveries")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    return []

def update_delivery(id, customer_name, address, item, status):
    """Update an existing delivery record."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE deliveries SET customer_name = %s, address = %s, item = %s, status = %s
            WHERE id = %s
        """, (customer_name, address, item, status, id))
        conn.commit()
        cursor.close()
        conn.close()

def delete_delivery(id):
    """Delete a delivery record from the database."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM deliveries WHERE id = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()

def search_deliveries(query):
    """Search for deliveries by customer name, address, or item."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        search_query = f"%{query}%"
        cursor.execute("""
            SELECT * FROM deliveries
            WHERE customer_name LIKE %s OR address LIKE %s OR item LIKE %s
        """, (search_query, search_query, search_query))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    return []

def get_status_counts():
    """Get the count of deliveries for each status."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True) # Fetch results as dictionaries
        cursor.execute("SELECT status, COUNT(*) as count FROM deliveries GROUP BY status")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    return []