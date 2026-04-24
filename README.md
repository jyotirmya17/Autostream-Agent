# AutoStream Agent 🎬🤖

![Python](https://img.shields.io/badge/Python-3.11-blue)
![LangChain](https://img.shields.io/badge/LangChain-Enabled-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red)

A production-grade Conversational AI Agent designed for **AutoStream**, a SaaS platform that automates video editing for content creators. This project implements a sophisticated **Social-to-Lead** agentic workflow, built to seamlessly handle customer inquiries via Retrieval-Augmented Generation (RAG) and gracefully capture high-intent leads during natural conversation. It features a world-class, utilitarian "dark mode" interface designed via Stitch.

## 🏗️ Architecture Explanation

The AutoStream Agent is built using an advanced state machine architecture to ensure deterministic control over conversational flows.

### Why LangGraph?
We chose **LangGraph** over standard LLM chains (like `ConversationChain`) or autonomous agent loops (like AutoGen) because customer-facing sales workflows require strict, predictable lifecycles—especially during lead collection. While AutoGen excels at multi-agent unconstrained problem solving, LangGraph's cyclical graph structure provides the exact framework needed to deterministically route a user based on intent (Greeting, Inquiry, High Intent) while maintaining a strict conversational boundary.

### How State is Managed
State is globally managed via an `AgentState` TypedDict, which acts as the memory backbone for the graph. Every node in the graph reads from and writes to this state. This allows the system to:
1. **Explicitly track missing data:** The state holds a `lead_data` dictionary and a `lead_collection_step` flag. When a user enters the "High Intent" flow, the graph continuously loops through the `collect_lead_info` node, checking the state. If `name` is missing, it asks for name; if `email` is missing, it asks for email. 
2. **Context Persistence:** Because the state accumulates the `messages` array, the LLM retains full conversational context even when pivoting from answering a technical RAG question to capturing a lead.
3. **Checkpointer:** Using LangGraph's native MemorySaver checkpointing keyed to a `thread_id`, the state is persisted between discrete user inputs, meaning the agent never loses its place in the state machine across the session.

---

## 🚀 How to Run Locally

You can launch the entire project easily using the provided bash script or via manual commands.

### Option 1: Quick Start (Recommended)
We have provided a unified `run.sh` script that automatically handles virtual environment creation, dependency installation, and app execution.
```bash
./run.sh
```

### Option 2: Manual Setup

**1. Clone the repository:**
```bash
git clone https://github.com/jyotirmya17/Autostream-Agent.git
cd Autostream-Agent
```

**2. Set up a virtual environment:**
*Mac/Linux:*
```bash
python3 -m venv venv
source venv/bin/activate
```
*Windows:*
```bash
python -m venv venv
.\venv\Scripts\activate
```

**3. Install dependencies:**
```bash
pip install -r requirements.txt
```

**4. Environment Variables:**
Copy the example environment file and add your Groq API Key.
```bash
cp .env.example .env
```
Open `.env` and set:
```env
GROQ_API_KEY=your_api_key_here
```

**5. Run the Streamlit frontend:**
```bash
streamlit run frontend/streamlit_app.py
```
*Note: On the first run, the app will automatically ingest `knowledge_base/autostream_kb.md` and generate the local FAISS vector index in the `knowledge_base/` folder.*

---

## 💬 WhatsApp Webhook Integration

**Question: Explain how you would integrate this agent with WhatsApp using Webhooks.**

Integrating this LangGraph agent with WhatsApp is highly feasible due to the decoupled nature of the LangGraph backend and the Streamlit frontend. I would use the **Twilio API for WhatsApp** paired with a lightweight web framework like **FastAPI**.

**The Integration Workflow:**
1. **The Webhook Endpoint:** Create a FastAPI server with a `POST /webhook` endpoint. Configure the Twilio WhatsApp Sandbox to point to this URL.
2. **Ingestion & Identification:** When a user sends a WhatsApp message, Twilio sends a JSON payload to the webhook. We extract the `Body` (the text message) and the `From` (the user's phone number).
3. **Stateful Routing:** We use the user's phone number (`From`) as the LangGraph `thread_id`. We invoke the graph:
   ```python
   config = {"configurable": {"thread_id": from_number}}
   state_update = graph.invoke({"messages": [HumanMessage(content=body)]}, config=config)
   ```
   Because LangGraph's checkpointer saves the state to the `thread_id`, the agent instantly remembers the user's lead status and conversation history across distinct WhatsApp API calls.
4. **Response Delivery:** We extract the last AI message from `state_update["messages"]` and use the Twilio REST Client to send a `POST` request back to Twilio, delivering the agent's text directly to the user's WhatsApp app. 

This architecture allows the agent to scale horizontally and maintain thousands of concurrent, stateful WhatsApp conversations simultaneously.

---

## 📦 Deliverables Checklist
- [x] **Agent logic** (`app/agent/`)
- [x] **RAG pipeline** (`app/rag/`)
- [x] **Intent detection** (Integrated in `app/agent/nodes.py`)
- [x] **Tool execution** (Lead capture mechanism)
- [x] **requirements.txt**
- [x] **README.md** (with Architecture & WhatsApp integration specs)
