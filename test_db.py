import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="MYSQL2006",
        database="academic_predictor"
    )

    print("Connected Successfully")

except Exception as e:
    print("Error:", e)