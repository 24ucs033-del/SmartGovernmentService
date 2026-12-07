
from database import get_connection

try:
    connection = get_connection()

    print("XAMPP MySQL connected successfully!")

    connection.close()

except Exception as error:
    print("Connection error:", error)

