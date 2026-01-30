<h1>Author: Kamil Uchwat</h1>

<h1>Computer Use Agent - Scaling Concurrent Sessions</h1>
This repository contains a robust, maintainable backend system designed to manage multiple Anthropic Computer Use agent tasks as isolated chat sessions. The architecture replaces the experimental Streamlit layer with a high-performance FastAPI backend, a persistent SQLite database, and a real-time WebSocket communication layer.

<h2>Architecture Overview</h2>
The project follows a Layered Architecture (Controller-Service-Business Logic) to ensure separation of concerns and scalability.

Project Structure
<ul style="line-height: 1.6; font-family: Arial, sans-serif;">
  <li>
    <code>/api/service/session_service.py</code>: 
    <strong>The Orchestrator</strong> - manages the business flow between the database and the agent execution.
  </li>
  <li>
    <code>/api/service/db_service.py</code>: 
    <strong>Intermediate layer.</strong> for data persistence logic.
  </li>
  <li>
    <code>/api/business_logic/agent_executor.py</code>: 
    <strong>The Agent Core.</strong> Encapsulates the Claude sampling_loop and manages tool-call callbacks.
  </li>
  <li>
    <code>/api/business_logic/db.py</code>: 
    <strong>Persistence Layer.</strong> Handles raw SQLite operations for sessions and message history.
  </li>
  <li>
    <code>/api/business_logic/manager.py</code>: 
    <strong>Connection Manager.</strong> Tracks active WebSockets and handles real-time broadcasts.
  </li>
  <li>
    <code>/api/controller.py</code>:
    <strong>The Entry Point.</strong> Handles RESTful HTTP requests and manages the WebSocket lifecycle for real-time agent communication.
  </li>
</ul>

<h2>Key Features</h2>
1. Dynamic Concurrency & Non-Blocking Execution
The system is designed to handle unlimited simultaneous sessions.

Worker Spawning: Each incoming user request triggers a new AgentExecutor instance via asyncio.create_task, ensuring the backend remains non-blocking.

Browser Isolation: To prevent "Firefox is already running" errors on a shared display, every session dynamically generates a unique browser profile path (e.g., /tmp/fx_{session_id}) and uses the --no-remote flag.

2. Real-Time Streaming
Utilizing WebSockets, the system streams model thoughts, tool executions, and results in real-time to the frontend.

3. Persistent Task History
All interactions are stored in SQLite. Users can refresh their browser or switch between sessions without losing progress.

<h2>Getting Started</h2>
Prerequisites
Docker and Docker Compose

Anthropic API Key

Installation & Launch
Clone the repository.

Environment Setup: Create a .env file or export your key:

```Bash
export ANTHROPIC_API_KEY='your-api-key-here'
```
Run with Docker Compose:
```Bash
docker-compose up --build
```
Access the Frontend: Open frontend_test.html in your browser (served via Live Server or directly).

<h2>API Endpoints</h2>
<table style="width:100%; border-collapse: collapse; margin-top: 20px; font-family: Arial, sans-serif;">
  <thead>
    <tr style="background-color: #333; color: white; text-align: left;">
      <th style="padding: 12px; border: 1px solid #444;">Method</th>
      <th style="padding: 12px; border: 1px solid #444;">Endpoint</th>
      <th style="padding: 12px; border: 1px solid #444;">Description</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; color: #00a67d;">POST</td>
      <td style="padding: 10px; border: 1px solid #ddd;"><code>/sessions</code></td>
      <td style="padding: 10px; border: 1px solid #ddd;">Creates a new unique agent session.</td>
    </tr>
    <tr style="background-color: #f9f9f9;">
      <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; color: #0e639c;">GET</td>
      <td style="padding: 10px; border: 1px solid #ddd;"><code>/sessions</code></td>
      <td style="padding: 10px; border: 1px solid #ddd;">Retrieves a list of all historical sessions from the database.</td>
    </tr>
    <tr>
      <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; color: #0e639c;">GET</td>
      <td style="padding: 10px; border: 1px solid #ddd;"><code>/sessions/{id}</code></td>
      <td style="padding: 10px; border: 1px solid #ddd;">Fetches metadata and the full chat history for a specific session.</td>
    </tr>
    <tr style="background-color: #f9f9f9;">
      <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; color: #d97706;">WS</td>
      <td style="padding: 10px; border: 1px solid #ddd;"><code>/ws/{id}</code></td>
      <td style="padding: 10px; border: 1px solid #ddd;">Real-time WebSocket connection for streaming updates and sending commands.</td>
    </tr>
    <tr>
      <td style="padding: 10px; border: 1px solid #ddd; font-weight: bold; color: #00a67d;">POST</td>
      <td style="padding: 10px; border: 1px solid #ddd;"><code>/sessions/{id}/messages</code></td>
      <td style="padding: 10px; border: 1px solid #ddd;">REST endpoint to send user queries to an active session.</td>
    </tr>
  </tbody>
</table>

<h2>Usage Case Demonstrations (Demo Guide): https://drive.google.com/drive/folders/14qOsrq9pjFenJWeqgJ2Oxlk4auhrFCsu?usp=sharing</h2>
<h2>Sequende diagram</h2>

    participant User as User / Frontend
    participant API as Controller (FastAPI)
    participant Svc as Session Service
    participant Agent as AgentExecutor (Claude)
    participant DB as SQLite Database
    User->>API: POST /sessions
    API-->>User: session_id
    User->>API: Connect WebSocket (/ws/{id})
    API->>DB: Fetch History
    DB-->>User: History Data (via WS)
    User->>API: Send Message (e.g., "Search Weather")
    API->>Svc: Process Message
    Svc->>DB: Save User Message
    Svc->>Agent: Spawn Task (asyncio.create_task)
    Agent->>Agent: Generate isolated Browser Profile
    Agent-->>User: Real-time Update (Thinking...)
    Agent->>Agent: Execute Browser Tools
    Agent-->>User: Real-time Update (Tool Results)
    Agent->>DB: Save Assistant Response
    Agent-->>User: Final Result

 
<img width="731" height="481" alt="diagram drawio" src="https://github.com/user-attachments/assets/31b90fdb-e3a9-4558-aa64-3c8a33e537aa" />

