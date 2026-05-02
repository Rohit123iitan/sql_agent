from db.utils import get_schema, run_sql
from typing import Dict

def update_trace(state, node, status):
    if "agent_trace" not in state:
        state["agent_trace"] = []
    state["agent_trace"].append({"node": node, "status": status})


def query_parser(state: Dict):
    update_trace(state, "Query Parser", "running")
    state["parsed_query"] = state["user_query"]
    update_trace(state, "Query Parser", "done")
    return state


def schema_discovery(state: Dict):
    update_trace(state, "Schema Discovery", "running")
    state["schema"] = get_schema(state["engine"])
    update_trace(state, "Schema Discovery", "done")
    return state


def table_selector(state: Dict):
    update_trace(state, "Table Selector", "running")
    state["selected_tables"] = list(state["schema"].keys())
    update_trace(state, "Table Selector", "done")
    return state


def sql_generator(state: Dict):
    update_trace(state, "SQL Generator", "running")

    query = state["parsed_query"].lower()

    if "customers" in query:
        state["generated_sql"] = "SELECT * FROM customers LIMIT 5;"
    elif "orders" in query:
        state["generated_sql"] = "SELECT * FROM orders LIMIT 5;"
    else:
        state["generated_sql"] = "SELECT * FROM products LIMIT 5;"

    update_trace(state, "SQL Generator", "done")
    return state


def executor(state: Dict):
    update_trace(state, "Executor", "running")

    retries = state.get("retries", 0)

    try:
        df = run_sql(state["engine"], state["generated_sql"])
        state["execution_result"] = df
        update_trace(state, "Executor", "done")
    except Exception as e:
        state["error"] = str(e)
        retries += 1
        state["retries"] = retries
        update_trace(state, "Executor", "error")

        if retries < 3:
            return executor(state)
        else:
            raise e

    return state


def response_formatter(state: Dict):
    update_trace(state, "Response Formatter", "running")

    df = state["execution_result"]
    state["final_response"] = f"Returned {len(df)} rows."

    update_trace(state, "Response Formatter", "done")
    return state