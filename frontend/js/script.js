document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('weatherForm');
    const display = document.getElementById('weatherDisplay');
    const historyList = document.getElementById('historyList');

    loadHistory();

    form.addEventListener('submit', async function (event) {
        event.preventDefault();
        const city = document.getElementById('cityInput').value.trim();

        if (!city) {
            display.innerHTML = "<p class='error'>Please enter a city name.</p>";
            return;
        }

        display.innerHTML = "<p>Loading weather data...</p>";

        try {
            const response = await fetch(`${API_BASE_URL}/weather?city=${encodeURIComponent(city)}`);

            if (!response.ok) {
                const messages = {
                    404: "City not found.",
                    429: "Too many requests — please wait a moment and try again.",
                    500: "Server configuration error.",
                    502: "Weather provider is unavailable right now.",
                    504: "Weather provider timed out.",
                };
                display.innerHTML = `<p class="error">${messages[response.status] || "Error fetching weather data."}</p>`;
                return;
            }

            const data = await response.json();
            display.innerHTML = `
                <div class="weather-card">
                    <h2>${escapeHtml(data.city)}</h2>
                    <p><strong>🌡️ Temperature:</strong> ${data.temp}°C</p>
                    <p><strong>💧 Humidity:</strong> ${data.humidity}%</p>
                    <p><strong>☁️ Condition:</strong> ${escapeHtml(data.weather)}</p>
                    <p><strong>💨 Wind:</strong> ${data.wind} m/s</p>
                </div>
            `;
            loadHistory();
        } catch (error) {
            display.innerHTML = "<p class='error'>Network error fetching weather data.</p>";
        }
    });

    async function loadHistory() {
        try {
            const response = await fetch(`${API_BASE_URL}/history`);
            if (!response.ok) return;

            const items = await response.json();
            if (items.length === 0) {
                historyList.innerHTML = "<li class='history-empty'>No searches yet.</li>";
                return;
            }

            historyList.innerHTML = items
                .map(item => `<li>${escapeHtml(item.city)} — ${item.temp}°C, ${escapeHtml(item.weather)} <span class="history-time">${escapeHtml(item.timestamp)}</span></li>`)
                .join('');
        } catch (error) {
            // History is a nice-to-have; a network hiccup here shouldn't
            // disrupt the main search flow, so we fail silently.
        }
    }
});

// Minimal safeguard so a city/weather string from the API can never inject
// markup into the page (defense-in-depth: the backend already validates,
// but the frontend shouldn't trust any network response blindly either).
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
