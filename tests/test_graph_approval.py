import pytest

from langgraph.types import Command
from src.agent_graph import build_graph
from src.agent_models import ScriptedModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


@pytest.mark.parametrize("approved", [True, False])
def test_graph_human_approval(approved):
    backend = MockBackend()
    tools = CampusTools(backend)

    model = ScriptedModel([
        {
            "tool": "create_reservation",
            "arguments": {
                "room_id": 12,
                "event_name": "Test Exam",
                "event_type": "Exam",
                "date": "2026-12-02",
                "start_time": "12:00",
                "end_time": "14:00",
                "student_count": 35,
                "min_computers": 20,
                "require_projector": True
            }
        }
    ])

    graph = build_graph(model, tools)

    config = {
        "configurable": {
            "thread_id": "approval_test"
        }
    }

    message = {
        "role": "user",
        "content": "Book a room"
    }

    before = len(backend.reservations)

    result = graph.invoke(
        {
            "session_id": "approval_test",
            "messages": [message],
            "compact_dialogue": [message]
        },
        config=config
    )

    assert "__interrupt__" in result
    assert len(backend.reservations) == before
    assert tools.trace == []

    result = graph.invoke(
        Command(resume=approved),
        config=config
    )

    if approved:
        assert result["result"]["status"] == "ok"
        assert len(backend.reservations) == before + 1
        assert len(tools.trace) == 1
    else:
        assert result["result"]["status"] == "cancelled"
        assert len(backend.reservations) == before
        assert tools.trace == []

    assert not graph.get_state(config).next