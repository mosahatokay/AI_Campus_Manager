from src.graph_agent import CampusGraphAgent
from src.agent_models import ScriptedModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


def test_invalid_arguments_recovery():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {
            "tool": "get_availability",
            "arguments": {
                "room_id": 4
            }
        },
        {
            "tool": "get_availability",
            "arguments": {
                "room_id": 4,
                "date": "2026-12-02"
            }
        },
        {"message": "Availability checked"}
    ])

    agent = CampusGraphAgent(model, tools)

    result = agent.chat(
        "recovery", "Check room 4 on 2026-12-02"
    )

    assert result["status"] == "ok"
    assert len(tools.trace) == 2
    assert tools.trace[0]["status"] == "error"
    assert tools.trace[1]["status"] == "ok"


def test_invalid_write_recovery():
    backend = MockBackend()
    tools = CampusTools(backend)

    model = ScriptedModel([
        {
            "tool": "create_reservation",
            "arguments": {
                "room_id": 12
            }
        },
        {"message": "Please provide booking details"}
    ])

    agent = CampusGraphAgent(model, tools)

    before = len(backend.reservations)

    result = agent.chat("invalid_write", "Book room 12")

    assert result["status"] == "ok"
    assert agent.pending("invalid_write") is None
    assert len(backend.reservations) == before