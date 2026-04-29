document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('weatherForm');
    form.addEventListener('submit', async function(event) {
        event.preventDefault();
        const city = document.getElementById('cityInput').value.trim();
        const display = document.getElementById('weatherDisplay');
        if (!city) {
            display.innerHTML = "<p style='color:red;'>Please enter a city name.</p>";
            return;
        }
        display.innerHTML = "<p>Loading weather data...</p>";
        try {
            const response = await fetch(`http://localhost:8000/weather?city=${encodeURIComponent(city)}`);
            if (!response.ok) {
                if (response.status === 404) {
                    display.innerHTML = "<p style='color:red;'>City not found.</p>";
                } else if (response.status === 500) {
                    display.innerHTML = "<p style='color:red;'>API key not configured on server.</p>";
                } else {
                    display.innerHTML = "<p style='color:red;'>Error fetching weather data.</p>";
                }
                return;
            }
            const data = await response.json();
            display.innerHTML = `
                <div class="weather-card">
                    <h2>${data.city}</h2>
                    <p><strong>🌡️ Temperature:</strong> ${data.temp}°C</p>
                    <p><strong>💧 Humidity:</strong> ${data.humidity}%</p>
                    <p><strong>☁️ Condition:</strong> ${data.weather}</p>
                    <p><strong>💨 Wind:</strong> ${data.wind} m/s</p>
                </div>
            `;
        } catch (error) {
            display.innerHTML = "<p style='color:red;'>Network error fetching weather data.</p>";
        }
    });
});