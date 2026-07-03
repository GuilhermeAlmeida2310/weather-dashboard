// Central place to point the frontend at whichever backend is running.
// For local dev with `uvicorn` on its default port, this just works.
// For production, change this to your deployed API URL.
const API_BASE_URL = window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
    ? "http://localhost:8000"
    : "https://your-deployed-api-url.com";
