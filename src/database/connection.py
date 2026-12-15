import os
import pyodbc
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
SERVER = os.getenv("DB_SERVER", "localhost")
DATABASE = os.getenv("DB_NAME", "CommercialDataEngineering")
DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")

# Reusable database connection
def get_connection():

    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(
        connection_string,
        timeout=10,
        autocommit=False
    )

# Standalone connection test
if __name__ == "__main__":

    conn = get_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DB_NAME(), @@SERVERNAME")

        result = cursor.fetchone()

        print("Connection successful")
        print("Database:", result[0])
        print("Server:", result[1])

    finally:
        conn.close()