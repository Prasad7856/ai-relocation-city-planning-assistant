# 🤖 AI Relocation & City Planning Assistant

An AI-powered relocation assistant that turns a natural-language relocation request into a structured, personalised city recommendation.

Relocating to a new city usually involves researching several things independently — cost of living, housing, commute, lifestyle, weather, and local information. This project brings those research steps into a single conversational workflow.

The core idea is simple: **the user describes what they are looking for, and the system decides what information is actually needed, gathers it through specialised agents and external tools, and produces a consolidated relocation plan.**

The project was built to explore how multi-agent AI systems can be designed as complete software workflows rather than simply connecting an LLM to a prompt.

---

## 🧭 Overview

The application uses a **supervisor-driven multi-agent architecture** built with LangGraph and LangChain.

When a user submits a relocation query:

1. The request is received by the FastAPI backend.
2. A supervisor agent analyses the user's requirements.
3. The supervisor determines which specialist agents are actually required.
4. Selected agents research their assigned areas using relevant tools.
5. Results are maintained through shared workflow state.
6. A relocation planner consolidates the available research into a final recommendation.
7. A human-in-the-loop approval step allows the user to review the recommendation before the workflow is finalised.

The main design goal is to avoid unnecessary agent execution while keeping the workflow modular and extensible.

---

## ✨ Key Features

### 🎯 Supervisor-Based Agent Routing

A supervisor agent analyses the user's request and determines which specialist agents are relevant.

Instead of executing every agent for every query, the workflow dynamically routes the request based on what the user actually needs.

### 🤝 Multi-Agent Research

The system separates different responsibilities into specialised agents:

* **City Research Agent** — researches city-level information.
* **Housing Agent** — analyses housing and neighbourhood considerations.
* **Cost Agent** — researches cost-of-living information.
* **Commute Agent** — evaluates commute-related requirements.
* **Lifestyle Agent** — researches lifestyle and local preferences.
* **Weather Agent** — retrieves current weather and forecast information.
* **Relocation Planner Agent** — consolidates the available research into the final recommendation.

### 🧠 Shared Workflow State

The agents contribute to a shared workflow state rather than operating as isolated LLM calls.

This allows downstream agents to consume relevant research and enables the final planner to generate a recommendation based on the accumulated results.

### 🔌 MCP-Based External Tools

The application uses an MCP client-server architecture to separate agent reasoning from external tool access.

* **Tavily MCP** provides web search capabilities for research agents.
* **Weather MCP** provides current weather and forecast information.

This keeps external data access modular and allows tools to be integrated independently of the agent logic.

### 👤 Human-in-the-Loop Approval

The generated recommendation is not immediately treated as final.

A human approval step allows the user to review the recommendation before the workflow is completed.

### 📋 Structured Final Recommendation

The final output is consolidated into a structured relocation plan containing information such as:

* Target city
* Overall assessment
* Recommended areas
* Monthly budget considerations
* Commute considerations
* Lifestyle assessment
* Weather information
* Key risks
* Final recommendation

---

## 🏗️ Architecture

The application follows a workflow-oriented architecture where the frontend, API layer, agent orchestration, specialist agents, and external tools have clearly separated responsibilities.

<img width="1536" height="1024" alt="Relocation architecture" src="https://github.com/user-attachments/assets/a0025c69-5733-415e-bb86-769831d0e1ff" />

### 🔄 Project Flow

The complete workflow can be understood as the following sequence:

```text
User
  │
  ▼
React.js Frontend
  │
  │ Natural-language relocation query
  ▼
FastAPI Backend
  │
  ▼
LangGraph Workflow
  │
  ▼
Supervisor Agent
  │
  │ Determines required agents
  │
  ├──────────────► City Research Agent
  │
  ├──────────────► Housing Agent
  │
  ├──────────────► Cost Agent
  │
  ├──────────────► Commute Agent
  │
  ├──────────────► Lifestyle Agent
  │
  └──────────────► Weather Agent
                         │
                         ▼
                  MCP Tool Layer
                  │           │
                  ▼           ▼
             Tavily MCP   Weather MCP
                  │           │
                  ▼           ▼
              External    Weather Data
              Research
                  │
                  └───────┬───────┘
                          ▼
                 Shared Workflow State
                          │
                          ▼
              Relocation Planner Agent
                          │
                          ▼
                 Final Recommendation
                          │
                          ▼
                 Human Approval Step
                          │
                    ┌─────┴─────┐
                    │           │
                 Approved    Feedback
                    │           │
                    └─────┬─────┘
                          ▼
                   Final Response
                          │
                          ▼
                   React.js UI
```

### 🔍 How the Workflow Works

**1. User Request**

The user describes their relocation requirements using natural language.

For example:

> "I want to move to Pune with a moderate budget, good connectivity, and a neighbourhood suitable for an active lifestyle."

**2. Supervisor Routing**

The supervisor interprets the request and determines which areas require research.

The important design decision here is that **not every agent needs to execute for every query**.

**3. Specialist Agents**

The selected agents independently handle their assigned responsibilities.

Research-heavy agents can use Tavily MCP for external information, while the weather agent uses the Weather MCP for current and forecast data.

**4. Shared State**

The outputs from the selected agents are stored in the LangGraph workflow state.

This gives the downstream planner a structured view of the available research.

**5. Relocation Planning**

The relocation planner consumes the accumulated research and produces a consolidated relocation recommendation.

**6. Human Approval**

Before the workflow is considered complete, the recommendation can be reviewed and approved by the user.

This creates an explicit human control point rather than allowing the AI workflow to make an uncontrolled final decision.

---

## 🧩 Why LangGraph?

A simple sequence of LLM calls could have been used for a basic prototype, but this application required conditional routing, shared state, multiple specialised agents, and human approval.

LangGraph fits this problem well because the application is fundamentally a **stateful AI workflow** rather than a single prompt-response interaction.

It provides the structure required to manage:

* Conditional agent routing
* Shared workflow state
* Sequential execution
* Agent coordination
* Human-in-the-loop interruption
* Controlled workflow completion

---

## 💡 What Made This Project Technically Interesting?

The challenging part was not simply generating a relocation recommendation with an LLM.

The more interesting engineering problem was designing the **workflow around the LLM**.

### 🎯 Agent Routing

The supervisor needs to determine which agents are relevant to the user's request.

For example, a query focused primarily on housing and commute does not necessarily require weather or lifestyle research.

This turns the problem into an orchestration and routing problem rather than a simple generation task.

### 🧠 State Management

Multiple agents contribute information to the same workflow.

Maintaining structured state allows the final planner to consume the accumulated research in a predictable way.

### 🔌 Tool Integration

External research and weather data are separated from the agent logic through MCP.

This creates a cleaner boundary between reasoning and tool execution and makes the system easier to extend.

### 👤 Human Control

The human approval step introduces an explicit control boundary between AI-generated recommendations and the final response.

This is particularly relevant for AI applications where recommendations can influence real-world decisions.

### 🧱 Modular Agent Design

Each agent has a defined responsibility instead of simply adding agents for the sake of having a multi-agent architecture.

This makes the system easier to reason about, debug, and extend.

---

## 🛠️ Tech Stack

### 🤖 AI & Agent Orchestration

* **Python**
* **LangGraph**
* **LangChain**
* **LLMs**
* **Multi-Agent Architecture**

### 🔌 Tool Integration

* **Model Context Protocol (MCP)**
* **Tavily MCP**
* **Weather MCP**

### ⚙️ Backend

* **FastAPI**
* **Pydantic**
* **Uvicorn**

### 🎨 Frontend

* **React.js**
* **JavaScript**
* **CSS**
* **Axios**

---

## 📸 Screenshots & Demo

### 🏠 Application Home Page

The application provides a simple interface where users can describe their relocation requirements using natural language.

<img width="1920" height="1080" alt="Home page" src="https://github.com/user-attachments/assets/f01130ed-29d6-41f1-85b7-3c2a947847f8" />

### ⚡ Agent Execution

Shows the selected agents and their execution progress based on the user's query.

<img width="1920" height="1080" alt="Agent execution" src="https://github.com/user-attachments/assets/fc0cf5e3-0872-4d04-95b1-14410bd4652d" />

### 👤 Human-in-the-Loop Approval

The generated recommendation is presented for user review and approval before the workflow is finalised.

<img width="1920" height="1080" alt="Human in loop" src="https://github.com/user-attachments/assets/09cd560c-62a5-4677-ac58-305f0eb43a87" />

### 📋 Final Recommendation

The final response consolidates the research performed by the selected agents into a structured relocation plan.

<img width="1920" height="1080" alt="Final recommendation" src="https://github.com/user-attachments/assets/5396c5ee-b838-4f10-9a1a-8d3d0c3fe17d" />

### 🕘 Conversation History

Users can access previous relocation conversations and review past recommendations from the history page.

<img width="1920" height="1080" alt="Conversation history" src="https://github.com/user-attachments/assets/626aa49c-3b45-4fb5-b971-2cc3305a19c5" />

---

## 🚀 Installation & Setup

### 📋 Prerequisites

Make sure the following are installed:

* Python 3.11+
* Node.js 18+
* npm
* Git

You will also need API credentials for the LLM and external services used by the application.

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Prasad7856/AI-Relocation-City-Planning-Assistant.git

cd AI-Relocation-City-Planning-Assistant
```

### 2️⃣ Backend Setup

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3️⃣ Environment Variables

Create a `.env` file in the project root and configure the required credentials.

Example:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
GROQ_MODEL=your_model_name
```

Use the exact environment variables expected by your current project configuration.

### 4️⃣ Start the Backend

From the backend/project directory:

```bash
uvicorn main:app --reload
```

### 5️⃣ Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local frontend URL displayed by Vite.

---

## 🔮 Future Improvements

There are several areas where this project could be taken further.

### 📊 Better Agent Evaluation

Introduce automated evaluation for:

* Agent selection accuracy
* Retrieval quality
* Recommendation consistency
* Final response quality

### 🌐 More Reliable Data Sources

Combine web research with structured datasets and verified APIs for areas such as housing prices, transportation, and cost of living.

### 🧑‍💻 Persistent User Preferences

Allow users to maintain relocation preferences across multiple conversations and refine recommendations over time.

### 📈 Observability

Add tracing and monitoring for:

* Agent execution
* LLM calls
* Tool usage
* Latency
* Failures
* Token consumption

### 🔎 Explainable Recommendations

Introduce a more explicit scoring mechanism so users can understand why a particular city or neighbourhood was recommended.

### ☁️ Production Readiness

For a production deployment, the system could be extended with authentication, rate limiting, caching, monitoring, stronger validation, and scalable infrastructure.

---

## 🎓 Engineering Takeaways

This project reinforced an important lesson for me: **building an AI application is less about adding more LLM calls and more about designing the system around them.**

The LLM provides reasoning capabilities, but the surrounding architecture determines how that reasoning is routed, constrained, augmented with external information, maintained through workflow state, and ultimately exposed to the user.

This project gave me practical experience with:

* **Stateful AI workflows**
* **Multi-agent orchestration**
* **Conditional agent routing**
* **LangGraph**
* **LangChain**
* **MCP-based tool integration**
* **Human-in-the-loop workflows**
* **Structured LLM outputs**
* **FastAPI-based AI backends**
* **React-based AI interfaces**

---

## 🔗 Contact

If you're working on AI agents, LangGraph, MCP, or production-oriented AI systems, I'd be happy to connect and discuss the ideas behind this project.

**Prasad Chavan**

* **LinkedIn:** https://www.linkedin.com/in/mynameisprasad/
* **GitHub:** [github.com/Prasad7856](https://github.com/Prasad7856)

---

## 📄 License

This project is intended for learning, experimentation, and demonstration purposes.
