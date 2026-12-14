from src.agent_graph import build_graph
from src.agent_models import ScriptedModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


def run_graph(graph, text, thread_id):
    message = {"role": "user", "content": text}

    return graph.invoke(
        {
            "session_id": thread_id,
            "messages": [message],
            "compact_dialogue": [message]
        },
        config={
            "configurable": {"thread_id": thread_id}
        }
    )


def test_graph_final_answer():
    model = ScriptedModel([
        {"message": "CampusAI is ready"}
    ])

    graph = build_graph(model, None)
    result = run_graph(graph, "Hello", "test_1")

    assert result["status"] == "completed"
    assert result["step"] == 1
    assert result["result"]["answer"] == "CampusAI is ready"
    assert len(result["messages"]) == 2


def test_graph_read_tool():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {
            "tool": "find_rooms",
            "arguments": {
                "date": "2026-12-02",
                "min_capacity": 35,
                "min_computers": 20,
                "require_projector": True,
                "start_time": "12:00",
                "end_time": "14:00"
            }
        },
        {"message": "Suitable rooms found"}
    ])

    graph = build_graph(model, tools)

    result = run_graph(
        graph, "Find a room for 35 students", "test_read"
    )

    assert result["status"] == "completed"
    assert result["step"] == 2
    assert result["result"]["answer"] == "Suitable rooms found"
    assert tools.trace[0]["tool"] == "find_rooms"
    assert result["memory"][0]["status"] == "ok"
    assert any(
        msg["role"] == "tool"
        for msg in model.contexts[1]
    )


def test_graph_missing_information():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {"message": "What date do you need the room?"}
    ])

    graph = build_graph(model, tools)
    result = run_graph(graph, "Find a room", "test_missing")

    assert result["status"] == "completed"
    assert result["result"]["answer"] == (
        "What date do you need the room?"
    )
    assert result["step"] == 1
    assert tools.trace == []


def test_graph_transient_failure():
    backend = MockBackend()
    backend.fail_next = 1

    tools = CampusTools(backend)

    model = ScriptedModel([
        {
            "tool": "get_availability",
            "arguments": {
                "room_id": 4,
                "date": "2026-12-02"
            }
        },
        {"message": "Availability checked"}
    ])

    graph = build_graph(model, tools)

    result = run_graph(
        graph, "Check room 4", "test_retry"
    )

    assert result["status"] == "completed"
    assert result["step"] == 2
    assert result["memory"][0]["status"] == "ok"
    assert tools.trace[0]["attempts"] == 2
    assert result["result"]["answer"] == "Availability checked"