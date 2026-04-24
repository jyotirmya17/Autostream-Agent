"""Streamlit UI for AutoStream Conversational Agent."""

import streamlit as st
import time
from langchain_core.messages import HumanMessage
import os
import sys

# Ensure app is in path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from app.agent.graph import graph

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="AutoStream Terminal",
    page_icon="⬛",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    /* Utilitarian Absolute Dark Theme */
    :root {
        --background: #05080f;
        --surface: #0e131e;
        --surface-high: #121a27;
        --border: #1e293b;
        --text-primary: #ffffff;
        --text-secondary: #9fabc6;
        --accent: #c6c6c7;
    }
    
    .stApp {
        background-color: var(--background);
        color: var(--text-primary);
        font-family: 'Inter', sans-serif;
    }
    
    /* Remove rounding and add borders to inputs and containers */
    div[data-testid="stChatInput"] {
        border-radius: 0px !important;
        border: 1px solid var(--border) !important;
        background-color: var(--surface) !important;
    }

    /* Style markdown text */
    .stMarkdown {
        color: var(--text-primary);
    }
    
    /* Stark Bubble style for messages */
    .stChatMessage {
        background-color: transparent !important;
        border: none !important;
        padding: 0.5rem 0;
    }
    
    .stChatMessage[data-testid="stChatMessage"] .stMarkdown {
        background-color: var(--surface);
        color: var(--text-primary);
        border-radius: 0px;
        padding: 12px 16px;
        border: 1px solid var(--border);
        font-size: 0.875rem;
    }
    
    /* Distinct style for Agent (assistant) vs User */
    .stChatMessage[data-testid="stChatMessage"]:nth-child(even) .stMarkdown {
        background-color: var(--surface-high);
        border-left: 2px solid var(--accent);
    }

    /* Lead Card */
    .lead-card {
        background-color: var(--surface);
        border-left: 2px solid #10B981;
        padding: 1rem;
        margin: 1rem 0;
        border-top: 1px solid var(--border);
        border-right: 1px solid var(--border);
        border-bottom: 1px solid var(--border);
    }
    
    .intent-badge {
        font-size: 0.625rem;
        padding: 2px 6px;
        background: var(--surface-high);
        border: 1px solid var(--border);
        color: var(--text-secondary);
        margin-bottom: 8px;
        display: inline-block;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* RAG Source Card */
    .rag-card {
        background-color: var(--surface);
        border: 1px solid var(--border);
        padding: 12px;
        margin-bottom: 8px;
    }
    .rag-card-title {
        font-size: 0.75rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .rag-card-snippet {
        font-size: 0.6875rem;
        color: var(--text-secondary);
    }
    
    hr {
        border-color: var(--border);
    }
    
    /* Override top bar */
    header[data-testid="stHeader"] {
        background-color: var(--background) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(int(time.time()))
if "messages" not in st.session_state:
    st.session_state.messages = []
if "lead_captured" not in st.session_state:
    st.session_state.lead_captured = False
if "lead_data" not in st.session_state:
    st.session_state.lead_data = {}
if "latest_docs" not in st.session_state:
    st.session_state.latest_docs = []

# --- LEFT SIDEBAR (Collapsible natively by Streamlit) ---
with st.sidebar:
    st.markdown("<div style='font-size:0.6875rem; font-weight:700; letter-spacing:0.05em; color:#c6c6c7; margin-bottom:1rem;'>AUTOSTREAM_TERMINAL</div>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown("<div style='font-size:0.625rem; color:#9fabc6; text-transform:uppercase;'>SESSION_INFO</div>", unsafe_allow_html=True)
    st.code(f"ID: {st.session_state.thread_id}\nMSGS: {len(st.session_state.messages)}", language="text")
    
    st.divider()
    
    step = "NONE"
    if "latest_state" in st.session_state:
        state = st.session_state.latest_state
        step_val = state.get("lead_collection_step")
        step = str(step_val).upper() if step_val else "NONE"
        
    st.markdown("<div style='font-size:0.625rem; color:#9fabc6; text-transform:uppercase;'>CAPTURE_STATUS</div>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:0.75rem; color:#ffffff; margin-top:4px;'>STEP: [{step}]</div>", unsafe_allow_html=True)
    
    if st.session_state.lead_captured:
        st.markdown("<div style='color:#10B981; font-size:0.75rem; margin-top:8px;'>[SUCCESS] LEAD ACQUIRED</div>", unsafe_allow_html=True)
        st.json(st.session_state.lead_data)
    else:
        st.markdown("<div style='color:#ee7d77; font-size:0.75rem; margin-top:8px;'>[PENDING] AWAITING DATA</div>", unsafe_allow_html=True)

# --- MAIN LAYOUT (Side-by-side) ---
col1, col2 = st.columns([7, 3], gap="large")

with col1:
    st.markdown("<div style='font-size:0.6875rem; font-weight:700; letter-spacing:0.05em; color:#9fabc6; margin-bottom:1rem;'>CONVERSATION_STREAM</div>", unsafe_allow_html=True)
    
    # Display past messages
    for msg in st.session_state.messages:
        role = msg["role"]
        with st.chat_message(role):
            if role == "assistant" and "intent" in msg:
                intent = str(msg["intent"]).upper()
                st.markdown(f'<div class="intent-badge">[{intent}]</div>', unsafe_allow_html=True)
            st.markdown(msg["content"])
            
    # Success banner if just captured
    if st.session_state.lead_captured:
        st.markdown(f"""
        <div class="lead-card">
            <div style="font-size:0.6875rem; color:#10B981; margin-bottom:8px;">[SYSTEM_NOTIFICATION]</div>
            <p style="margin:0; font-size:0.875rem;">NAME: {st.session_state.lead_data.get('name')}<br>
            EMAIL: {st.session_state.lead_data.get('email')}<br>
            PLATFORM: {st.session_state.lead_data.get('platform')}</p>
        </div>
        """, unsafe_allow_html=True)

    # Handle new input
    if prompt := st.chat_input("QUERY AGENT..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                config = {"configurable": {"thread_id": st.session_state.thread_id}}
                state_update = graph.invoke({"messages": [HumanMessage(content=prompt)]}, config=config)
                st.session_state.latest_state = state_update
                
                messages = state_update.get("messages", [])
                last_ai_message = messages[-1].content if messages else "Error."
                
                intent = state_update.get("intent", "UNKNOWN")
                docs = state_update.get("context_docs", [])
                st.session_state.latest_docs = docs
                
                st.session_state.lead_data = state_update.get("lead_data", {})
                st.session_state.lead_captured = state_update.get("lead_captured", False)
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": last_ai_message,
                    "intent": intent,
                    "docs": docs
                })
                # Rerun to update the entire UI properly (right column and sidebar)
                st.rerun()

with col2:
    st.markdown("<div style='font-size:0.6875rem; font-weight:700; letter-spacing:0.05em; color:#9fabc6; margin-bottom:1rem;'>KNOWLEDGE_RETRIEVAL</div>", unsafe_allow_html=True)
    
    docs = st.session_state.get("latest_docs", [])
    if not docs:
        st.markdown("<div style='font-size:0.75rem; color:#3c485f;'>[NO_SOURCES_ACTIVE]</div>", unsafe_allow_html=True)
    else:
        for i, doc in enumerate(docs):
            snippet = doc[:150] + "..." if len(doc) > 150 else doc
            st.markdown(f"""
            <div class="rag-card">
                <div class="rag-card-title">SOURCE_CHUNK_{i+1}</div>
                <div class="rag-card-snippet">{snippet}</div>
            </div>
            """, unsafe_allow_html=True)
