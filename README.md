# LinkVoyager API

A high-performance, purely reverse-engineered API that accepts a LinkedIn profile URL and returns structured JSON data containing profile information such as name, headline, location, and experience. This solution directly queries LinkedIn's internal endpoints, completely bypassing resource-heavy browser automation.

<img width="1917" height="288" alt="image" src="https://github.com/user-attachments/assets/ca0f9509-703d-42f6-956c-98f74ce3a409" />
<img width="1886" height="923" alt="image" src="https://github.com/user-attachments/assets/c70ea67c-b931-4b2d-8daa-d6b8796c6409" />
<img width="1920" height="929" alt="image" src="https://github.com/user-attachments/assets/3256a21e-973e-49fd-8bc7-02d05076593c" />

```mermaid
graph LR
    A[Client UI / Postman] -->|POST Profile URL| B(FastAPI App)
    B -->|curl_cffi + Auth Headers| C{Voyager Endpoints}
    C -->|Rest.li Graph JSON| B
    B -->|Pydantic Normalization| A
```

## System Architecture & Approach

This solution prioritizes low latency and robust network evasion over traditional DOM scraping.

*   **Direct Endpoint Interrogation:** By targeting the internal `/voyager/api/identity/dash/profiles` endpoint, the application extracts raw data exactly as LinkedIn's own frontend receives it, avoiding brittle HTML parsing.
*   **Network-Layer Emulation:** Browser automation is slow and memory-intensive. This architecture uses a lightweight C-based HTTP client to spoof a precise Chrome TLS/JA3 footprint, safely bypassing edge-layer bot detection.
*   **Graph Normalization:** LinkedIn's backend returns a flat array of URN-linked entities. A custom parsing engine identifies `$type` classifications to reconstruct the scattered nodes into a strict, developer-friendly JSON schema.

## Core Technology Stack

The toolchain was selected to maximize throughput and ensure strict data contracts.

*   **Python & FastAPI:** Provides an asynchronous, high-performance web server capable of handling concurrent requests with minimal overhead.
*   **curl_cffi:** Manipulates the underlying TLS handshake at the transport layer, proving advanced reverse-engineering capabilities beyond standard HTTP libraries.
*   **Pydantic V2:** Enforces strict validation on the parsed data graph, ensuring the final JSON output is predictable and gracefully handles null values.
*   **Render Cloud:** Supplies the seamless, containerized HTTPS deployment required for production-ready accessibility.

## Setup & API Integration

Follow these instructions to configure the environment and run the extraction engine locally.

*   **Initialization:** Clone the repository, create a virtual environment, and execute `pip install -r requirements.txt`.
*   **Authentication Provisioning:** Open an Incognito browser window, log into LinkedIn, and extract a live `cookie`, `csrf-token`, and `user-agent` from the Network tab into your `.env` file.
*   **Execution:** Launch the local server via `uvicorn app.main:app --host 0.0.0.0 --port 8000`. Access the interactive OpenAPI documentation at `/docs` or send a POST request with the payload: `{ "url": "[https://www.linkedin.com/in/username/](https://www.linkedin.com/in/username/)" }`.

## Known Limitations

Due to the nature of reverse-engineered integrations, certain boundaries exist.

*   **Session Volatility:** LinkedIn actively monitors request velocity and IP origin. Rapid, unthrottled requests will flag the session, resulting in HTTP 302 auth-wall redirects that require manual cookie rotation.
*   **Privacy Model Constraints:** The API respects LinkedIn's internal graph visibility limits; data extraction volume depends on the authenticating account's network distance (e.g., 3rd-degree connections yield fewer details).
