import pytest

from src.graph_agent import CampusGraphAgent
from src.agent_models import ScriptedModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


@pytest.mark.parametrize("approved", [True, False])
def test_safe_confirmation(approved):
    backend = MockBackend()
    tools = CampusTools(backend)

    model = ScriptedModel([
        {
            "tool": "create_reservation",
            "arguments": {
                "room_id": 12,
                "event_name": "Safety Test",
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

    agent = CampusGraphAgent(model, tools)

    before = len(backend.reservations)

    result = agent.chat("secretary", "Book a room")

    assert result["status"] == "awaiting_confirmation"
    assert len(backend.reservations) == before

    result = agent.chat("secretary", "Yes")

    assert result["status"] == "awaiting_confirmation"
    assert len(backend.reservations) == before

    with pytest.raises(ValueError):
        agent.confirm("secretary", approved="yes")

    assert len(backend.reservations) == before

    result = agent.confirm(
        "secretary", approved=approved
    )

    if approved:
        assert result["status"] == "ok"
        assert len(backend.reservations) == before + 1
    else:
        assert result["status"] == "cancelled"
        assert len(backend.reservations) == before

    count = len(backend.reservations)

    result = agent.confirm("secretary", approved=True)

    assert result["error"]["type"] == "no_pending_action"
    assert len(backend.reservations) == count