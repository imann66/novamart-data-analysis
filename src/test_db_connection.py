from config import get_db_connection


connection = get_db_connection()

print("Successfully connected to PostgreSQL!")

connection.close()