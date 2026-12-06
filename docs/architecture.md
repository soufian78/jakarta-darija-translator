# Technical architecture (UML)

The diagrams are written in [Mermaid](https://mermaid.js.org/), which GitHub renders directly in Markdown.

## 1. Class diagram

```mermaid
classDiagram
    class Main {
        +String BASE_URI$
        +main(String[] args)$
    }

    class ContainerRequestFilter {
        <<interface>>
        +filter(ContainerRequestContext ctx)
    }

    class BasicAuthFilter {
        -String REALM$
        -String validUser
        -String validPass
        +filter(ContainerRequestContext ctx)
        -safeEquals(String a, String b) boolean$
        -deny(ContainerRequestContext ctx)$
    }

    class TranslatorResource {
        <<Path: translate>>
        -GeminiClient GEMINI$
        -int MAX_CHARS$
        +ping() String
        +translate(TranslationRequest req) Response
        -error(Status status, String message) Response
    }

    class GeminiClient {
        -String MODEL$
        -String URL$
        -HttpClient http
        -ObjectMapper mapper
        -String apiKey
        +translate(String text) String
    }

    class TranslationRequest {
        <<record>>
        +String text
    }

    class TranslationResponse {
        <<record>>
        +String translation
    }

    Main ..> TranslatorResource : registers (package scan)
    Main ..> BasicAuthFilter : registers (package scan)
    BasicAuthFilter ..|> ContainerRequestFilter
    TranslatorResource --> GeminiClient : uses
    TranslatorResource ..> TranslationRequest : consumes
    TranslatorResource ..> TranslationResponse : produces
```

## 2. Deployment diagram

```mermaid
flowchart LR
    subgraph Phone["Node: mobile device"]
        RN["React Native app<br/>(Expo Go)"]
    end

    subgraph Browser["Node: PC, Google Chrome"]
        EXT["Chrome extension<br/>(Manifest V3, side panel)"]
    end

    subgraph Clients["Node: PC, client applications"]
        PY["Python client<br/>(CLI and tkinter GUI)"]
        PHP["PHP client<br/>(php -S, port 8000)"]
    end

    subgraph Server["Node: server machine (JVM)"]
        SVC["Java REST service, port 8080<br/>Jersey + Grizzly<br/>BasicAuthFilter, TranslatorResource, GeminiClient"]
    end

    subgraph Cloud["Node: Google Cloud"]
        GEM["Gemini API<br/>generateContent"]
    end

    RN -->|"HTTP + JSON, Basic auth (Wi-Fi)"| SVC
    EXT -->|"HTTP + JSON, Basic auth"| SVC
    PY -->|"HTTP + JSON, Basic auth"| SVC
    PHP -->|"HTTP + JSON, Basic auth"| SVC
    SVC -->|"HTTPS + API key"| GEM
```

## 3. Sequence diagram (translate request)

```mermaid
sequenceDiagram
    actor U as User
    participant C as Client (extension, Python, PHP, mobile)
    participant F as BasicAuthFilter
    participant R as TranslatorResource
    participant G as GeminiClient
    participant A as Gemini API

    U->>C: select or type text
    C->>F: POST /api/translate (Basic auth, JSON text)
    alt invalid or missing credentials
        F-->>C: 401 authentication required
    else valid credentials
        F->>R: translate(request)
        alt text empty or too long
            R-->>C: 400 error message
        else text accepted
            R->>G: translate(text)
            G->>A: POST generateContent (API key, prompt)
            A-->>G: generated Darija text
            alt Gemini call succeeded
                G-->>R: translation
                R-->>C: 200 JSON translation
            else Gemini call failed
                G-->>R: exception
                R-->>C: 502 translation service unavailable
            end
        end
    end
    C-->>U: show translation
```