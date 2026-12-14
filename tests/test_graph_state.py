from src.agent_graph import build_graph
from src.agent_models import ScriptedModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


def run_graph(graph, text, thread_id, max_steps=6):
    message = {"role": "user", "content": text}

    return graph.invoke(
        {
            "session_id": thread_id,
            "messages": [message],
            "compact_dialogue": [message],
            "max_steps": max_steps
        },
        config={
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 64
        }
    )


def test_graph_step_limit():
    tools = CampusTools(MockBackend())

    action = {
        "tool": "get_availability",
        "arguments": {
            "room_id": 4,
            "date": "2026-12-02"
        }
    }

    model = ScriptedModel([action] * 10)
    graph = build_graph(model, tools)

    result = run_graph(
        graph, "Check availability", "limit", 6
    )

    assert result["status"] == "step_limit"
    assert result["step"] == 6
    assert len(tools.trace) == 6


def test_graph_session_isolation():
    model = ScriptedModel([
        {"message": "Answer A"},
        {"message": "Answer B"}
    ])

    graph = build_graph(model, None)

    run_graph(graph, "Private message A", "session_A")

    result = run_graph(
        graph, "Message B", "session_B"
    )

    assert len(result["messages"]) == 2

    assert "Private message A" not in str(
        model.contexts[1]
    )


def test_graph_memory_persistence():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {
            "tool": "get_availability",
            "arguments": {
                "room_id": 4,
                "date": "2026-12-02"
            }
        },
        {"message": "Availability checked"},
        {"message": "Follow-up answer"}
    ])

    graph = build_graph(model, tools)

    first = run_graph(
        graph, "Check room 4", "memory_test"
    )

    second = run_graph(
        graph, "What about that room?", "memory_test"
    )

    assert len(first["memory"]) == 1
    assert second["memory"] == first["memory"]
    assert len(second["messages"]) == 6
    assert second["step"] == 1
    assert second["result"]["answer"] == "Follow-up answer"