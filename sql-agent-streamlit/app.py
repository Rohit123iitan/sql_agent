import streamlit as st
import json
from sqlalchemy import create_engine
from agent.graph import build_graph
from db.setup import create_demo_db
from db.utils import get_schema

graph = build_graph()

def init_session():
    defaults = {
        "messages": [],
        "agent_trace": [],
        "db_engine": None,
        "query_count": 0,
        "retry_count": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

st.set_page_config(page_title="SQL Agent", layout="wide")

st.markdown("""
<style>
code {font-family: monospace;}
.trace-item {border-left: 3px solid #534AB7; padding-left: 8px;}
</style>
""", unsafe_allow_html=True)

left, right = st.columns([1, 3])

# ---------- LEFT PANEL ----------
with left:

    st.subheader("Database")

    db_option = st.selectbox("Connection", ["Demo SQLite DB", "Custom"])

    if db_option == "Custom":
        conn_str = st.text_input("Connection string")
        if conn_str:
            st.session_state.db_engine = create_engine(conn_str)
    else:
        if st.button("Create Demo DB"):
            st.session_state.db_engine = create_demo_db()
            st.success("Demo DB ready")

    if st.session_state.db_engine:
        schema = get_schema(st.session_state.db_engine)

        st.subheader("Tables")
        for t in schema:
            st.markdown(f"- **{t}**")

    st.subheader("Agent Trace")
    trace_placeholder = st.empty()

    html = ""
    for t in st.session_state.agent_trace:
        color = {
            "pending": "gray",
            "running": "purple",
            "done": "green",
            "error": "red"
        }.get(t["status"], "gray")

        html += f"<div class='trace-item'><span style='color:{color}'>●</span> {t['node']}</div>"

    trace_placeholder.markdown(html, unsafe_allow_html=True)

    st.metric("Queries", st.session_state.query_count)
    st.metric("Retries", st.session_state.retry_count)

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

    st.download_button(
        "Export JSON",
        json.dumps(st.session_state.messages),
        file_name="chat.json"
    )

# ---------- RIGHT PANEL ----------
with right:

    tab1, tab2 = st.tabs(["Chat", "Database Setup"])

    with tab1:

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                if msg["role"] == "assistant":
                    st.write(msg["content"])

                    with st.expander("SQL"):
                        st.code(msg["sql"], language="sql")

                    with st.expander("Data", expanded=True):
                        st.dataframe(msg["data"])
                else:
                    st.write(msg["content"])

    with tab2:

        if st.button("Create & Seed DB"):
            st.session_state.db_engine = create_demo_db()
            st.success("Database ready")

        if st.session_state.db_engine:
            schema = get_schema(st.session_state.db_engine)

            for table, cols in schema.items():
                with st.expander(table):
                    st.table(cols)

# Chat input at the very top level (outside columns)
query = st.chat_input("Ask a question...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})

    with st.spinner("Agent thinking..."):
        try:
            result = graph.invoke({
                "user_query": query,
                "engine": st.session_state.db_engine,
                "retries": 0
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": result["final_response"],
                "sql": result["generated_sql"],
                "data": result["execution_result"]
            })

            st.session_state.query_count += 1
            st.session_state.retry_count += result.get("retries", 0)

        except Exception:
            st.error("Failed after retries")

    st.rerun()