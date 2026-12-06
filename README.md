# Darija Translator: LLM-powered RESTful Web Service

Mini Project 2 (Pr. El Habib Nfaoui)

A RESTful web service that translates text (for example English) into **Moroccan Arabic (Darija)** using Google Gemini. The service is written in Java with the Jakarta RESTful Web Services API (Jersey), secured with HTTP Basic authentication, and consumed by a Chrome extension and three client applications (Python, PHP, React Native).

- GitHub: `TODO: add repository link`
- Demo video (5 min): `TODO: add video link`
- Technical post (optional): `TODO: add link or remove this line`

---

## Features

- `TranslatorResource` REST endpoint with a `translate()` business method, backed by the Gemini API
- JSON in, JSON out, with clear error responses (400, 401, 502)
- HTTP Basic authentication implemented as a JAX-RS `ContainerRequestFilter` with a `SecurityContext`
- Embedded container (Grizzly), so no application server is needed
- Chrome extension (Manifest V3) with a side panel and a right-click menu
- Python client (command line and a tkinter GUI with login screen)
- PHP client (web page with login screen)
- React Native mobile client (Expo) with login screen

---

## Architecture

```
┌────────────────────┐
│ Chrome extension   │──┐
│ (side panel)       │  │
├────────────────────┤  │
│ Python client      │  │   HTTP + JSON               ┌──────────────────────────┐        HTTPS         ┌──────────────┐
│ (CLI + tkinter)    │  ├── Basic auth ─────────────▶ │ Java REST service        │ ───────────────────▶ │ Google Gemini│
├────────────────────┤  │   POST /api/translate       │ Jersey + Grizzly         │   generateContent    │ API          │
│ PHP client         │  │                             │ BasicAuthFilter          │                      └──────────────┘
├────────────────────┤  │                             │ TranslatorResource       │
│ React Native app   │──┘                             │ GeminiClient             │
└────────────────────┘                                └──────────────────────────┘
```

Request flow:

1. A client sends `POST /api/translate` with an `Authorization: Basic ...` header and a JSON body.
2. `BasicAuthFilter` validates the credentials and either rejects the request (401) or sets the security context.
3. `TranslatorResource.translate()` validates the input and calls `GeminiClient`.
4. `GeminiClient` sends a translation prompt to the Gemini API and returns the text.
5. The resource answers with `{"translation": "..."}`.

UML diagrams (class, deployment, sequence) are in the docs/architecture.md(docs) folder. 

---

## Tech stack

| Part | Technology |
|---|---|
| REST service | Java 17+, Maven, Jakarta RESTful Web Services (Jersey 3.1.9), Grizzly embedded HTTP server |
| JSON | Jackson |
| LLM | Google Gemini API (`generateContent`) |
| Authentication | HTTP Basic, JAX-RS `ContainerRequestFilter` |
| Chrome extension | Manifest V3, `chrome.sidePanel`, `chrome.contextMenus` |
| Python client | Python 3, `requests`, `tkinter` |
| PHP client | PHP 8 (no extensions required) |
| Mobile client | React Native with Expo |

---

## Project structure

```
.
├── pom.xml
├── src/main/java/com/darija/
│   ├── Main.java                  # starts the embedded server
│   ├── TranslatorResource.java    # REST endpoint
│   ├── GeminiClient.java          # calls the Gemini API
│   ├── BasicAuthFilter.java       # Basic authentication
│   ├── TranslationRequest.java    # request DTO
│   └── TranslationResponse.java   # response DTO
├── extension/                     # Chrome extension (Manifest V3)
├── clients/
│   ├── python/                    # translate_client.py, translate_gui.py
│   ├── php/                       # index.php
│   └── mobile/                    # React Native (Expo) app
└── docs/                          # UML diagrams and screenshots
```

---

## Getting started

### Prerequisites

- JDK 17 or newer and Maven (IntelliJ IDEA bundles Maven)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/)
- Optional, depending on the client you want to run: Python 3, PHP 8, Node.js with the Expo Go app, Google Chrome 116+

### Configuration

The server reads all secrets from **environment variables**. Nothing is stored in the source code.

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Your Gemini API key |
| `API_USER` | Username accepted by the service |
| `API_PASSWORD` | Password accepted by the service |

The server refuses to start if one of them is missing.

The Gemini model name is a constant (`MODEL`) in `GeminiClient.java`. Model names change over time, so check the current list in Google AI Studio if you get a 404.

### Run the service

1. Open the project in IntelliJ IDEA and let Maven import the dependencies.
2. Create a run configuration for `com.darija.Main` and set the three environment variables above.
3. Run `Main`. The service listens on `http://localhost:8080/api/translate`.

### Try it

Create a `body.json` file:

```json
{"text": "Hello, how are you today?"}
```

Then call the service (PowerShell, `curl.exe`):

```powershell
curl.exe -s -u "USER:PASSWORD" -X POST http://localhost:8080/api/translate -H "Content-Type: application/json" -d "@body.json"
```

Expected answer:

```json
{"translation":"أهلاً، كيف داير اليوم؟"}
```

---

## API reference

Base URL: `http://localhost:8080/api`. All endpoints require Basic authentication.

### `POST /translate`

Request body (`application/json`):

```json
{"text": "Text to translate"}
```

Responses:

| Status | Body | Meaning |
|---|---|---|
| 200 | `{"translation": "..."}` | Translation succeeded |
| 400 | `{"error": "text is required"}` | Missing or empty text |
| 400 | `{"error": "text too long (max 2000 chars)"}` | Input over the limit |
| 401 | `{"error": "authentication required"}` | Missing or wrong credentials, with a `WWW-Authenticate` header |
| 502 | `{"error": "translation service unavailable"}` | The Gemini call failed |

### `GET /translate`

Returns `ok` as plain text. Clients use it to verify credentials at login.

---

## Clients

### Chrome extension

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select the `extension/` folder.
3. Click the extension icon to open the side panel, open **Settings**, enter your username and password, and click **Save** (once).
4. On any web page, select text, right-click and choose **Translate to Darija**. The side panel opens with the text filled in and shows the translation.

### Python client

```powershell
pip install requests

# Command line
$env:API_USER="USER"; $env:API_PASSWORD="PASSWORD"
python clients\python\translate_client.py "Hello, how are you today?"

# GUI with login screen
python clients\python\translate_gui.py
```

### PHP client

```powershell
cd clients\php
php -S localhost:8000
```

Open `http://localhost:8000`, log in and translate. The PHP client uses PHP streams and does not need the curl extension.

### Mobile client (React Native / Expo)

1. In `Main.java`, set `BASE_URI` to `http://0.0.0.0:8080/api/` so the phone can reach the server, and allow Java through Windows Firewall on private networks.
2. Install the Expo Go app on your phone. The phone and the PC must be on the same Wi-Fi.
3. Run:

```powershell
cd clients\mobile
npm install
npx expo start
```

4. Scan the QR code, log in and translate. The app takes the server address from the Expo dev server, so nothing has to be edited when the network changes (restart Expo on a new network).

---

## Security notes and limitations

- **Basic authentication over plain HTTP is not encrypted.** The credentials are only base64-encoded. This is acceptable on localhost for a course project, but a real deployment must use HTTPS. Do not expose the service on a public or shared network as is.
- **Jakarta Authentication.** Jakarta Authentication is a container SPI for Jakarta EE servers. The embedded Grizzly server is not such a container, so authentication is implemented with a JAX-RS `ContainerRequestFilter` and a `SecurityContext`, which is the usual equivalent for this setup.
- The credentials and the Gemini key come from environment variables and must never be committed. `.gitignore` excludes build output and IDE files, which may contain local settings.
- The Chrome extension stores the credentials in `chrome.storage.local`, unencrypted. The PHP client keeps them in a server-side session. The Python and React Native clients keep them in memory only.
- Translation quality depends on the Gemini model. The prompt asks for Moroccan Arabic written in Arabic script, and results should be reviewed for important texts.
- Input is limited to 2000 characters per request.

---

## Deliverables checklist

- [x] Maven project: REST service (`TranslatorResource.translate()`)
- [x] Basic authentication
- [x] Chrome extension (Manifest V3, side panel, context menu)
- [x] Python, PHP and React Native clients
- [ ] UML: class diagram, deployment diagram, optional sequence diagram (`docs/`)
- [ ] Demo video (5 minutes)
- [ ] GitHub repository link
- [ ] Optional technical post

---

## Author

`TODO: your name`, 2026