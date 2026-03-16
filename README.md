# DIRISA Backend

This project turns the `wiki_scrapper.ipynb` workflow into a FastAPI backend that an Angular frontend can call over HTTP.

## Purpose

The backend is responsible for:

- scraping or ingesting DIRISA knowledge content
- storing the current knowledge base on the server
- retrieving relevant context for a user question
- calling an LLM backend for answer generation
- returning frontend-friendly JSON responses

## What The Frontend Developer Should Know

The Angular app should treat this service as a standard REST API.

- Base local URL: `http://127.0.0.1:8000`
- Interactive API docs: `http://127.0.0.1:8000/docs`
- Alternative OpenAPI schema: `http://127.0.0.1:8000/openapi.json`
- Response format: JSON only
- Authentication: not implemented yet
- Streaming responses: not implemented yet
- WebSockets: not implemented yet
- Pagination: not needed yet

The current backend supports three main use cases:

- health checking
- triggering wiki ingestion
- sending chat questions and receiving grounded answers

## Current API Contract

### `GET /health`

Used by the frontend to confirm the backend is reachable.

Response:

```json
{
  "status": "ok"
}
```

### `POST /api/ingestion/wiki`

Triggers wiki ingestion on the backend. This is usually an admin or setup action rather than a normal end-user action.

Request body:

```json
{
  "start_url": "https://service.dirisa.ac.za/wiki#/"
}
```

Notes:

- `start_url` is optional
- if omitted, the backend uses its configured default wiki URL

Response body:

```json
{
  "message": "Wiki ingestion completed.",
  "documents": 12,
  "chunks": 58
}
```

Frontend meaning:

- `documents`: number of source documents currently ingested
- `chunks`: number of retrieval chunks generated from those documents

### `POST /api/chat`

Main chat endpoint for Angular.

Request body:

```json
{
  "question": "How do I request DIRISA storage?",
  "top_k": 3
}
```

Field notes:

- `question`: required user message
- `top_k`: optional number of retrieved context chunks to use, default `3`

Response body:

```json
{
  "answer": "Use the online application form for DIRISA storage requests.",
  "sources": [
    "DIRISA Storage Guide"
  ],
  "context": "DIRISA storage requests are submitted through the online application form."
}
```

Frontend meaning:

- `answer`: final text to display in the chat UI
- `sources`: titles of backend knowledge entries used for retrieval
- `context`: raw retrieved text used to ground the answer

Recommended Angular behavior:

- render `answer` as the main assistant response
- optionally show `sources` in a "References" or "Used sources" section
- keep `context` hidden behind a debug or developer view unless product wants transparency

## Suggested Angular Integration

Recommended service methods:

- `getHealth()`
- `ingestWiki(startUrl?: string)`
- `sendChat(question: string, topK = 3)`

Example Angular request shapes:

```ts
GET    /health
POST   /api/ingestion/wiki
POST   /api/chat
```

Example TypeScript interfaces:

```ts
export interface HealthResponse {
  status: string;
}

export interface IngestWikiRequest {
  start_url?: string;
}

export interface IngestWikiResponse {
  message: string;
  documents: number;
  chunks: number;
}

export interface ChatRequest {
  question: string;
  top_k?: number;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
  context: string;
}
```

## Run FastAPI Locally

Use this option when you want to run the backend directly from your local Python environment.

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -e .[dev]
```

### 3. Install and run Ollama locally

If you want the chat endpoint to use a local LLM, install Ollama first.

Install Ollama on Windows PowerShell:

```powershell
irm https://ollama.com/install.ps1 | iex
```

Important:

- use PowerShell on Windows for Ollama installation
- do not use the Linux/macOS `install.sh` script from Git Bash on Windows
- if Git Bash shows `This script is intended to run on Linux and macOS only`, switch to PowerShell

Verify the install:

```powershell
ollama --version
```

Pull the default model used by this backend:

```powershell
ollama pull llama3
```

You can also test the model directly:

```powershell
ollama run llama3
```

The backend expects Ollama to be available on:

```text
http://localhost:11434
```

### 4. Start FastAPI on localhost

If you want to be explicit about the Ollama configuration in your current shell:

```powershell
$env:DIRISA_OLLAMA_BASE_URL="http://localhost:11434"
$env:DIRISA_OLLAMA_MODEL="llama3"
```

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 5. Access the backend locally

Backend base URL:

```text
http://127.0.0.1:8000
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

OpenAPI schema:

```text
http://127.0.0.1:8000/openapi.json
```

Quick health check:

```text
http://127.0.0.1:8000/health
```

For the Angular app, this is the local backend URL to configure:

```text
http://127.0.0.1:8000
```

## Run With Docker Locally

Use this option when you want the backend to run inside a local container instead of your host Python environment.

### 1. Build the Docker image

```bash
docker build -t dirisa-backend .
```

### 2. Start the container locally

```bash
docker run --rm -p 8000:8000 dirisa-backend
```

This maps the container port `8000` to your machine on `localhost:8000`.

The container is configured for the common local Windows setup where:

- FastAPI runs inside Docker
- Ollama runs on your host machine
- the container reaches Ollama through `http://host.docker.internal:11434`

### 3. Access the backend locally

Backend base URL:

```text
http://127.0.0.1:8000
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

### 4. Optional Docker command with environment variables

If you want to override backend settings locally:

```bash
docker run --rm -p 8000:8000 ^
  -e DIRISA_OLLAMA_BASE_URL=http://host.docker.internal:11434 ^
  -e DIRISA_OLLAMA_MODEL=llama3 ^
  dirisa-backend
```

On Windows Docker Desktop, `host.docker.internal` is useful when the container needs to talk to Ollama or another service running on your host machine.

### 5. Docker + local Ollama setup

If FastAPI is running in Docker but Ollama is running on your machine, use this sequence:

1. Start Ollama on the host:

```powershell
ollama run llama3
```

2. Start the backend container:

```powershell
docker run --rm -p 8000:8000 `
  -e DIRISA_OLLAMA_BASE_URL=http://host.docker.internal:11434 `
  -e DIRISA_OLLAMA_MODEL=llama3 `
  dirisa-backend
```

This lets the container call the Ollama server running on your localhost.

### 6. Persist backend data locally

If you want the knowledge base file to survive container restarts, mount the `data` directory:

```powershell
docker run --rm -p 8000:8000 `
  -v ${PWD}/data:/app/data `
  dirisa-backend
```

## Test With Swagger

Once the backend is running, open:

```text
http://127.0.0.1:8000/docs
```

Recommended quick checks:

### Test `GET /health`

- Click `GET /health`
- Click `Try it out`
- Click `Execute`
- Confirm the response body is:

```json
{
  "status": "ok"
}
```

### Test `POST /api/ingestion/wiki`

- Click `POST /api/ingestion/wiki`
- Click `Try it out`
- Use either:

```json
{}
```

or:

```json
{
  "start_url": "https://service.dirisa.ac.za/wiki#/"
}
```

- Click `Execute`

Important:

- Swagger may prefill `"start_url": "string"`
- that is only a placeholder
- replace it with a real URL or send `{}` to use the backend default

### Test `POST /api/chat`

- Click `POST /api/chat`
- Click `Try it out`
- Use:

```json
{
  "question": "How do I request DIRISA storage?",
  "top_k": 3
}
```

- Click `Execute`

Expected behavior:

- `200` means the request succeeded
- `422` means the JSON body is invalid
- `503` usually means the backend could not reach Ollama
- `500` means an unexpected backend failure happened

## Troubleshooting

### `GET /` returns `404`

This is normal. There is no homepage route yet.

Use one of these instead:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

### `/api/chat` returns `503 Service Unavailable`

This means FastAPI is running, but the backend could not reach Ollama.

Checklist:

- make sure Ollama is installed
- make sure Ollama is running
- make sure the model exists locally
- make sure the backend is pointing at the correct Ollama URL

Useful commands:

```powershell
ollama --version
ollama pull llama3
ollama run llama3
```

### `uvicorn` says port `8000` is already in use

Either stop the process using that port or run FastAPI on another port:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

To inspect the process using port `8000`:

```powershell
netstat -ano | findstr :8000
Get-Process -Id <PID>
```

### Docker says `Access is denied`

On Windows, this usually means Docker Desktop is not running or the terminal does not have permission to talk to the Docker daemon.

Check:

- Docker Desktop is started
- your current shell has permission to access Docker
- if needed, reopen the terminal with elevated privileges

If Docker cannot talk to the daemon, `docker build` and `docker run` will fail before the app even starts.

## Local Development Notes

- Running with `--reload` is best for active backend development.
- Running with Docker is useful when you want a clean, repeatable environment.
- The Angular frontend should still target `http://127.0.0.1:8000` in both cases unless you change the mapped port.

## Environment And Configuration

The backend uses settings from `app/core/config.py`.

Important defaults:

- app name: `DIRISA Backend`
- default wiki URL: `https://service.dirisa.ac.za/wiki#/`
- knowledge base file: `data/knowledge_base.json`
- Ollama base URL: `http://localhost:11434`
- Ollama model: `llama3`
- chunk size: `500`
- chunk overlap: `100`
- retrieval limit: `3`

Environment variable prefix:

```text
DIRISA_
```

Examples:

```bash
DIRISA_OLLAMA_BASE_URL=http://localhost:11434
DIRISA_OLLAMA_MODEL=llama3
DIRISA_WIKI_START_URL=https://service.dirisa.ac.za/wiki#/
```

## Important Backend Behavior

The frontend developer should be aware of these current implementation details:

- The knowledge base is file-backed, not database-backed yet.
- Chat answers are synchronous request/response calls, not streamed token-by-token.
- The default scraper is currently a basic HTML scraper abstraction, not the full Selenium notebook pipeline yet.
- The architecture is already split so Selenium scraping, PDF extraction, and embedding retrieval can be plugged in later without changing the API contract.
- There is no user/session chat persistence yet.
- There is no authentication or authorization layer yet.

## CORS

If the Angular app runs on a different origin from the API, CORS must be enabled in FastAPI.

At the moment, CORS middleware is not configured yet.

That means:

- same-origin deployment will work without changes
- separate local frontend/backend ports will need backend CORS configuration before browser requests succeed

## Error Expectations

The frontend should expect standard HTTP behavior:

- `200` for successful requests
- `422` for invalid request payloads
- `500` for backend failures such as ingestion or LLM connectivity issues

Examples of frontend-safe handling:

- show a generic retry message for `500`
- surface validation issues during development for `422`
- disable chat submit until `question` is non-empty

## Project Structure

- `app/main.py`: FastAPI app entrypoint
- `app/api/routes`: route handlers
- `app/schemas`: request and response models
- `app/services`: application logic for chat, ingestion, chunking, and retrieval
- `app/services/providers`: backend integrations such as wiki scraping and LLM access
- `app/repositories`: file-backed persistence
- `app/core/config.py`: environment-backed settings
- `tests`: API and service tests

## Optional Dependency Groups

- `.[scraping]` for Selenium-based scraping
- `.[pdf]` for PDF extraction
- `.[ml]` for embedding-based retrieval
- `.[ollama]` for the Ollama Python client

## Testing

Run the test suite with:

```bash
pytest
```

Current status:

- backend scaffold implemented
- API tests passing
- service tests passing

## Frontend Handoff Summary

If you are building the Angular side, you can proceed with these assumptions:

- send chat requests to `POST /api/chat`
- use `answer` as the main response text
- use `sources` for optional citation UI
- treat `context` as backend debug/support data
- use `GET /health` for availability checks
- use `POST /api/ingestion/wiki` only for admin/setup workflows
- plan for CORS enablement if frontend and backend run on different origins
