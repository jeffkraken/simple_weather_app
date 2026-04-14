from flask import Flask, render_template, request
import sqlite3
import requests

app = Flask(__name__)

API_KEY = "YOUR_API_KEY_HERE"  # Get from OpenWeatherMap

# Initialize database
def init_db():
    conn = sqlite3.connect("weather.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            temperature REAL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


@app.route("/", methods=["GET", "POST"])
def index():
    weather = None

    if request.method == "POST":
        city = request.form["city"]

        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()

        if data.get("main"):
            weather = {
                "city": city,
                "temperature": data["main"]["temp"],
                "description": data["weather"][0]["description"]
            }

            # Save to database
            conn = sqlite3.connect("weather.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO searches (city, temperature, description) VALUES (?, ?, ?)",
                (weather["city"], weather["temperature"], weather["description"])
            )
            conn.commit()
            conn.close()

    # Fetch history
    conn = sqlite3.connect("weather.db")
    cursor = conn.cursor()
    cursor.execute("SELECT city, temperature, description FROM searches ORDER BY id DESC")
    history = cursor.fetchall()
    conn.close()

    return render_template("index.html", weather=weather, history=history)


if __name__ == "__main__":
    app.run(debug=True)