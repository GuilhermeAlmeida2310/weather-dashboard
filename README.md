# Weather Dashboard ☀️🌧

A clean and organized FastAPI backend with a simple HTML/JS frontend to search real-time weather for any city using the OpenWeather API — featuring a local search history and modular code for easy enhancement and learning.

## Features

- 🔎 Real-time weather search (OpenWeather API)
- 🗂️ Search history stored in SQLite (recent 10 searches)
- 🗃️ Professional code structure (models, database, utils)
- 🌈 Responsive and modern frontend
- 🚀 Ready for local development, demo, and easy deployment

## Project Structure

```
weather-dashboard/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api.py
│   ├── database.py
│   ├── models.py
│   └── utils.py
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── requirements.txt
└── README.md
```

## Getting Started

1. **Clone the repository:**
    ```sh
    git clone https://github.com/youruser/weather-dashboard.git
    cd weather-dashboard
    ```

2. **Create and activate a virtual environment (Windows):**
    ```sh
    python -m venv venv
    .\venv\Scripts\activate
    ```
    **(Linux/macOS:**
    ```sh
    source venv/bin/activate
    ```
    **)**

3. **Install dependencies:**
    ```sh
    pip install -r requirements.txt
    ```

4. **Add your OpenWeather API key** (in `app/api.py`, set `OPENWEATHER_API_KEY = "YOUR_KEY_HERE"`).

5. **Run the backend:**
    ```sh
    uvicorn app.main:app --reload
    ```

6. **Open `frontend/index.html` in your browser** to access the dashboard.

## API Reference

- `GET /weather?city=CityName`  
  Returns JSON with city, temperature, humidity, weather, and wind.
- `GET /history`  
  Returns a JSON list of the last 10 searches.

Full interactive docs at [http://localhost:8000/docs](http://localhost:8000/docs) after running the backend.

## Professional Practices

- Clean separation of concerns: API logic, database access, data models, and utility functions.
- Typed and documented code (using Pydantic models).
- Responsive and modern front end.
- Easy to extend with new features (favorites, authentication, etc).

## License

This project is MIT licensed.

---

Proudly crafted by Guilherme Almeida.