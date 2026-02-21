<p align="center">
  <h1 align="center">🤖 AMID — AI Multi-agent IT Decision System</h1>
  <p align="center">
    An intelligent, multi-agent IT procurement and support system powered by <strong>LangGraph</strong> and <strong>Google Gemini</strong>.
    <br />
    Automates the full lifecycle of IT asset requests — from intake and justification, through evaluation and compliance, to final provisioning.
  </p>
</p>

<p align="center">
  <a href="#-architecture">Architecture</a> •
  <a href="#-features">Features</a> •
  <a href="#-getting-started">Getting Started</a> •
  <a href="#-usage">Usage</a> •
  <a href="#-project-structure">Project Structure</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-configuration">Configuration</a>
</p>

---

## 📖 Overview

**AMID** (AI Multi-agent IT Decision) replaces the traditional multi-step, multi-person IT procurement workflow with a single conversational interface. Instead of filling out forms, emailing managers, and waiting for approvals, employees simply *describe what they need* in natural language. A pipeline of specialized AI agents handles the rest:

1. **Understands** the request (hardware or software?)
2. **Challenges** the business justification (why do you need this?)
3. **Evaluates** the request against company standards (do we already have a tool for that? is the hardware tier appropriate?)
4. **Checks compliance** against security policies (is the manufacturer allowed? is the license type safe?)
5. **Provisions** the asset automatically if everything passes

All of this happens in a single chat conversation, with the agents collaborating behind the scenes via a directed state graph.

---

## 🏗 Architecture

The system is built as a **LangGraph StateGraph** — a directed acyclic graph where each node is a specialized AI agent, and edges are conditional routing functions that determine the next step based on the current agent's output.

```
┌─────────────────────────────────────────────────────────────┐
│                      USER REQUEST                           │
│            "I need an RTX 3060 for 3D rendering"            │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │   🔀 Router Agent   │
                │  (Classify request) │
                └────────┬────────────┘
                         │
              ┌──────────┴──────────┐
              │ CLARIFICATION?      │ ──── YES ──→ Ask user & END
              │ (ambiguous request) │
              └──────────┬──────────┘
                         │ NO
                         ▼
              ┌──────────────────────┐
              │ 📋 Justification     │
              │    Agent             │
              │ (Validate business   │
              │  reason)             │
              └────────┬─────────────┘
                       │
            ┌──────────┴──────────┐
            │ NEEDS MORE INFO?    │ ──── YES ──→ Ask user & END
            └──────────┬──────────┘
                       │ JUSTIFIED
                       │
          ┌────────────┴────────────┐
          │                         │
          ▼                         ▼
┌──────────────────┐     ┌──────────────────┐
│ 💻 Software Eval │     │ 🖥 Hardware Eval  │
│  (Redundancy,    │     │  (Tier checking,  │
│   tier, catalog) │     │   compatibility)  │
└────────┬─────────┘     └────────┬─────────┘
         │                        │
         └───────────┬────────────┘
                     │
          ┌──────────┴──────────┐
          │ REJECTED?           │ ──── YES ──→ Explain & END
          └──────────┬──────────┘
                     │ APPROVED
                     ▼
          ┌──────────────────────┐
          │ 🛡 Compliance Agent  │
          │  (Security policies, │
          │   vendor blacklists, │
          │   license checks)    │
          └────────┬─────────────┘
                   │
        ┌──────────┴──────────┐
        │ POLICY VIOLATION?   │ ──── YES ──→ Reject & END
        └──────────┬──────────┘
                   │ APPROVED
                   ▼
        ┌──────────────────────┐
        │ 🚀 Action Agent     │
        │  (Provision asset,   │
        │   create ticket,     │
        │   update inventory)  │
        └──────────────────────┘
```

### Key Design Decisions

| Decision | Rationale |
|---|---|
| **LangGraph over LangChain Agents** | Explicit control flow via a state graph prevents hallucinated routing; each agent has a defined role and structured output |
| **Pydantic Structured Output** | Every agent outputs via a Pydantic schema (tool call), not free-text, ensuring reliable downstream parsing |
| **Tool Loop Pattern** | Agents can call web search (Serper) multiple times before emitting their final decision, enabling research-driven evaluation |
| **Justification-first** | Business justification is demanded *before* technical evaluation, preventing wasted compute on unjustified requests |
| **Compliance from file** | Policies are loaded from `compliance_policy.md`, making them editable by non-developers without code changes |

---

## ✨ Features

- **🔀 Intelligent Request Routing** — Automatically classifies incoming requests as Software or Hardware and routes to the appropriate evaluation pipeline
- **📋 Business Justification Gate** — Challenges users to provide a real business reason before any evaluation begins; prevents frivolous requests
- **💻 Software Evaluation** — Checks against the company software catalog for redundancy (e.g., rejects Asana if Jira is the standard) and tier/role alignment
- **🖥 Hardware Evaluation** — Validates hardware requests against role-based tiers, checks compatibility with existing assets, and proactively suggests full configurations (e.g., if a user with only a MacBook requests a GPU, it suggests a full Custom PC)
- **🛡 Compliance & Security** — Enforces vendor blacklists (Huawei/ZTE), license restrictions (AGPL), and cloud storage policies; uses web search to verify manufacturers in real-time
- **🚀 Automated Provisioning** — On full approval, creates a ticket, updates user inventory, and confirms the action
- **🔍 Real-time Web Search** — Agents proactively search the web via Serper API to look up specs, verify manufacturers, and compare alternatives
- **🖥 Dual Interface** — CLI terminal chat (`main.py`) and Streamlit web UI (`app.py`) with debug panel
- **👥 Mock User Profiles** — Pre-built employee profiles (Frontend Dev, Marketing Manager, AI Researcher) with different roles, hardware, and software for testing
- **📝 Externalized Compliance Policies** — Policies are stored in Markdown, easily editable without touching code

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Google Gemini API Key** — Get one from [Google AI Studio](https://aistudio.google.com/app/apikey)
- **Serper API Key** — Get one from [serper.dev](https://serper.dev/) (for web search functionality)

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/AMID.git
   cd AMID
   ```

2. **Create and activate a virtual environment**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   Create a `.env` file in the project root:

   ```env
   GOOGLE_API_KEY="your-google-gemini-api-key"
   SERPER_API_KEY="your-serper-api-key"
   ```

---

## 💡 Usage

### CLI Chat Interface

Run the terminal-based chat for quick testing:

```bash
python main.py
```

You'll be prompted to select a mock user profile and then can interact with the multi-agent system in natural language:

```
==============================================
Multi-Agent Understanding-Based IT System
  Flow: Router -> Justification -> Eval
         -> Compliance -> Provisioning
==============================================

Select a mock user profile to test with:
 - alice (Frontend Developer)
 - bob (Marketing Manager)
 - charlie (AI Researcher)

Enter username (e.g., alice): alice

[System]: Hello! I am your AI IT Agent. What do you need today?
[You]: I need an RTX 3060 for 3D modeling
```

Each agent's response is color-coded in the terminal:

| Color | Agent |
|---|---|
| 🟡 Yellow | Router |
| 🟠 Orange | Justification |
| 🔵 Cyan | Software Eval |
| 🟣 Magenta | Hardware Eval |
| 🔴 Red | Compliance |
| 🟢 Green (Bold) | Action (Provisioning) |

### Streamlit Web UI

Launch the web-based interface with a debug panel:

```bash
streamlit run app.py
```

The web UI provides:
- **Left panel** — Full chat interface with the AI agent
- **Right panel** — Debug logs showing agent execution traces, tool calls, and a live state dump of the graph

---

## 📁 Project Structure

```
AMID/
├── main.py                  # CLI chat entry point
├── app.py                   # Streamlit web UI entry point
├── requirements.txt         # Python dependencies
├── compliance_policy.md     # Externalized compliance rules (editable)
├── .env                     # API keys (not committed)
├── .gitignore
│
├── src/                     # Core application logic
│   ├── graph.py             # LangGraph StateGraph definition & routing
│   ├── nodes.py             # All 6 agent node implementations
│   ├── state.py             # AgentState TypedDict (shared graph state)
│   ├── schemas.py           # Pydantic models for structured agent outputs
│   ├── prompts.py           # System prompts for each agent
│   └── mock_db.py           # Mock user profiles & company catalog
│
├── test_graph.py            # End-to-end graph invocation test
├── test_compliance.py       # Isolated compliance node test
└── test_eval_compliance.py  # Hardware eval → compliance pipeline test
```

---

## 🔬 How It Works

### 1. Router Agent (`router_node`)

The entry point to the graph. Receives the user's raw message and classifies it:

- **Output**: `RouterDecision` — either `ROUTE_TO_EVAL` (with category `Software`/`Hardware`) or `CLARIFICATION_NEEDED`
- **Example**: *"I want an RTX 3060"* → `ROUTE_TO_EVAL`, category: `Hardware`, item: `RTX 3060`

### 2. Justification Agent (`justification_node`)

Acts as the first business checkpoint. Demands the user explain *why* they need the requested item:

- **Accepts immediately** if the user gives a reasonable explanation (e.g., *"I need to run 3D models in Blender"*)
- **Asks one clarifying question** if the reason is vague (e.g., *"for work"*)
- **Output**: `JustificationDecision` — `JUSTIFIED` (with summary) or `NEEDS_MORE_INFO`
- Can use **web search** to validate claims

### 3. Software Evaluation Agent (`software_eval_node`)

Evaluates software requests against the company catalog:

- **Redundancy check** — Rejects tools where an equivalent standard already exists (e.g., Asana rejected because Jira is standard)
- **Tier/Role check** — Verifies the user's role qualifies for the requested software (e.g., Cursor only for AI Engineers)
- **Output**: `EvaluatorDecision` — `APPROVED_FOR_COMPLIANCE` or `REJECTED_OR_CLARIFICATION`

### 4. Hardware Evaluation Agent (`hardware_eval_node`)

Evaluates hardware requests against tier policies and compatibility:

- **Tier validation** — Checks if the user's role warrants the requested hardware tier
- **Compatibility check** — Uses web search to verify component compatibility
- **Proactive suggestions** — If a user on a MacBook requests a desktop GPU, automatically suggests a full Custom PC build
- **Output**: `EvaluatorDecision` — `APPROVED_FOR_COMPLIANCE` or `REJECTED_OR_CLARIFICATION`

### 5. Compliance Agent (`compliance_node`)

The security gatekeeper. Enforces company-wide policies:

| Policy | Rule |
|---|---|
| **AGPL License** | Strictly forbidden (viral licensing) |
| **Cloud Storage** | Dropbox banned; only OneDrive/Box allowed |
| **Hardware Vendors** | Huawei and ZTE strictly forbidden |

- Loads policies dynamically from `compliance_policy.md`
- Uses **Serper web search** to verify manufacturers before ruling
- **Output**: `ComplianceDecision` — `APPROVED_FOR_EXECUTION` or `REJECTED_POLICY_VIOLATION`

### 6. Action Agent (`action_node`)

The final provisioning step. Executes the approved request:

- Creates a virtual IT ticket
- Updates the user's asset inventory in the mock database
- Confirms the provisioning to the user

---

## ⚙ Configuration

### Compliance Policies

Edit `compliance_policy.md` to update compliance rules without changing code. The compliance agent reads this file at runtime:

```markdown
## 1. Software & Licensing
- **AGPL License:** Strictly forbidden
- **Cloud Storage:** Only Box and OneDrive

## 2. Hardware
- **Restricted Manufacturers:** Huawei, ZTE
```

### Company Catalog

Modify the `COMPANY_CATALOG` variable in `src/mock_db.py` to update the approved software and hardware tiers:

```python
COMPANY_CATALOG = """
[SOFTWARE]
- Productivity: Google Workspace (Standard for all users)
- IDE: IntelliJ (Backend Devs), VS Code (Frontend/General)
...

[HARDWARE]
- Tier 1 (Standard): MacBook Air M3 16GB / Lenovo ThinkPad T14
- Tier 2 (Power User): MacBook Pro M3 Pro 36GB / Dell Precision
- Tier 3 (Extreme): MacBook Pro M3 Max 64GB / Custom PC RTX 4090
...
"""
```

### Mock Users

Add or modify user profiles in `src/mock_db.py`:

```python
MOCK_USERS = {
    "alice": {
        "role": "Frontend Developer",
        "current_hardware": ["MacBook Air M2 8GB RAM"],
        "current_software": ["VS Code", "Google Workspace", "Figma"]
    },
    # Add more users here...
}
```

### LLM Configuration

The system uses **Google Gemini 2.5 Flash** by default. To change the model, edit `src/nodes.py`:

```python
_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",  # Change model here
    temperature=0,              # Adjust creativity
)
```

---

## 🧪 Testing

The project includes focused test scripts for validating individual nodes and the full graph pipeline:

```bash
# Test the full graph pipeline (Router → Justification → Eval → Compliance → Action)
python test_graph.py

# Test the compliance node in isolation
python test_compliance.py

# Test the hardware eval → compliance pipeline
python test_eval_compliance.py
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `langchain` | Core framework for LLM chains and message types |
| `langchain-google-genai` | Google Gemini LLM integration |
| `langchain-community` | Community integrations (Serper search wrapper) |
| `langgraph` | State graph orchestration for multi-agent workflows |
| `google-search-results` | Serper API client for web search |
| `pydantic` | Structured output schemas for agent decisions |
| `python-dotenv` | Environment variable management from `.env` files |
| `streamlit` | Web UI framework (used by `app.py`) |

---

## 🗺 Roadmap

Potential future enhancements:

- [ ] **Persistent database** — Replace mock DB with a real database (PostgreSQL/SQLite)
- [ ] **Authentication** — Integrate with SSO/LDAP for real user profiles
- [ ] **Approval workflows** — Add human-in-the-loop for Tier 3 requests requiring VP approval
- [ ] **Audit trail** — Log all agent decisions for compliance auditing
- [ ] **Notifications** — Slack/Email integration for provisioning status updates
- [ ] **Multi-turn memory** — Persistent conversation state across sessions

---

## 📄 License

This project is for internal/educational use.

---

<p align="center">
  Built with ❤️ using <a href="https://python.langchain.com/">LangChain</a>, <a href="https://langchain-ai.github.io/langgraph/">LangGraph</a>, and <a href="https://ai.google.dev/">Google Gemini</a>
</p>
