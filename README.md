<h1>Claude Computer Use - FastAPI Backend & Session Manager</h1>
This project is a re-implementation of the Anthropic Computer Use Demo, replacing the original Streamlit interface with a robust FastAPI backend and a lightweight HTML/JS frontend.

<h2>Key Features</h2>
FastAPI Backend: Replaced the experimental Streamlit UI with a production-ready asynchronous API.

Real-time Progress Streaming: Implemented via WebSockets to provide live feedback on agent thoughts and tool executions.

Session Persistence: Utilizing localStorage on the frontend and a database on the backend to maintain chat history across page refreshes.

VNC Integration: Integrated noVNC for real-time visual monitoring of the agent's actions within the Docker container.

Concurrent Session Support: Designed to handle multiple simultaneous requests by isolating agent instances and message queues per session_id.

<h2>Technical Fixes (Upstream Bug Fixes)</h2>
During development, several critical issues in the base anthropic-quickstarts repository were identified and resolved to ensure compatibility with the current stable API:

Tool Versioning: Fixed a mismatch where the EditTool20241022 was incorrectly attempting to use unreleased API types (e.g., text_editor_20250429). It has been re-aligned to the stable str_replace_editor specification.

Role Mapping: Corrected an issue where the API rejected messages with a "tool" role. The backend now properly filters/maps these roles to comply with Anthropic's strict user/assistant message structure.

Beta Header Compliance: Ensured that all requests to the claude-3-5-sonnet-20241022 model include the required computer-use-2024-10-22 beta headers.

<h2>Architecture & Isolation</h2>
The system provides a clear separation of concerns:

Logic Isolation: Each session has its own AI agent instance and database-backed history, ensuring no data leakage between users.

Environment Sharing: In this demo configuration, sessions share the primary virtual display (Xvfb :0) provided by the Docker stack.

Note for Production: Full environment isolation would be achieved by spawning dedicated worker containers per session.

<h2>Setup & Installation</h2>
1. Prerequisites
Docker and Docker Compose

Anthropic API Key (Tier 1 access recommended for Claude 3.5 Sonnet)

2. Configuration
Create a .env file in the root directory:

Fragment kodu
ANTHROPIC_API_KEY=your_api_key_here
3. Running the Project
Bash
docker-compose up --build
The services will be available at:

Frontend: /your-local-path/frontend_test.html

Backend API: http://localhost:8080/docs

noVNC: http://localhost:6080/

<h2>Demo Instructions</h2>
Open the Test Console (Frontend).

Observe the Session ID generated and stored in your browser.

Enter a command like: Open Firefox and search for Claude AI.

Watch the VNC window as the agent takes control of the mouse and keyboard.

Refresh the page: Notice the chat history is persisted and the session resumes automatically.
