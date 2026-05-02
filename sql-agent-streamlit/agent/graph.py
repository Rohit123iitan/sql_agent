from langgraph.graph import StateGraph
from agent.state import AgentState
from agent.nodes import (
    query_parser,
    schema_discovery,
    table_selector,
    sql_generator,
    executor,
    response_formatter,
)

def build_graph():

    builder = StateGraph(AgentState)

    builder.add_node("query_parser", query_parser)
    builder.add_node("schema_discovery", schema_discovery)
    builder.add_node("table_selector", table_selector)
    builder.add_node("sql_generator", sql_generator)
    builder.add_node("executor", executor)
    builder.add_node("response_formatter", response_formatter)

    builder.set_entry_point("query_parser")

    builder.add_edge("query_parser", "schema_discovery")
    builder.add_edge("schema_discovery", "table_selector")
    builder.add_edge("table_selector", "sql_generator")
    builder.add_edge("sql_generator", "executor")
    builder.add_edge("executor", "response_formatter")

    return builder.compile()