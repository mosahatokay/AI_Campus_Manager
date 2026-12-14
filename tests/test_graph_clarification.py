import pytest

from src.graph_agent import CampusGraphAgent
from src.agent_models import ScriptedModel, LocalQwenModel
from src.mock_backend import MockBackend
from src.tools import CampusTools


def test_clarification_resume():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {"ask_user": "What date do you need?"},
        {
            "tool": "find_rooms",
            "arguments": {
                "date": "2026-12-02",
                "min_capacity": 35,
                "require_projector": True
            }
        },
        {"message": "Suitable rooms found"}
    ])

    agent = CampusGraphAgent(model, tools)
    session = "clarification_test"

    result = agent.chat(
        session,
        "Find a room for 35 students with a projector"
    )

    assert result["status"] == "awaiting_clarification"
    assert result["question"] == "What date do you need?"
    assert tools.trace == []

    snapshot = agent.graph.get_state(agent.config(session))

    assert "clarification" in snapshot.next
    assert snapshot.tasks[0].interrupts
    assert snapshot.values["step"] == 1

    result = agent.chat(session, "2026-12-02")

    assert result["status"] == "ok"
    assert result["answer"] == "Suitable rooms found"

    state = agent.get_state(session)

    assert state["step"] == 3
    assert len(tools.trace) == 1
    assert tools.trace[0]["status"] == "ok"

    decisions = [
        item["decision"] for item in state["audit"]
    ]

    assert decisions.count("initialized") == 1
    assert "clarification_requested" in decisions
    assert "clarification_received" in decisions

    assert not agent.graph.get_state(
        agent.config(session)
    ).next


def test_clarification_is_not_approval():
    backend = MockBackend()
    tools = CampusTools(backend)

    model = ScriptedModel([
        {"ask_user": "What date do you need?"},
        {
            "tool": "create_reservation",
            "arguments": {
                "room_id": 12,
                "event_name": "Clarification Test",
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

    assert result["status"] == "awaiting_clarification"

    result = agent.confirm("secretary", approved=True)

    assert result["error"]["type"] == "no_pending_action"
    assert len(backend.reservations) == before

    result = agent.chat("secretary", "2026-12-02")

    assert result["status"] == "awaiting_confirmation"
    assert len(backend.reservations) == before

    result = agent.confirm("secretary", approved=True)

    assert result["status"] == "ok"
    assert len(backend.reservations) == before + 1


def test_clarification_step_limit():
    model = ScriptedModel([
        {"ask_user": "What date?"},
        {"ask_user": "What time?"}
    ])

    tools = CampusTools(MockBackend())

    agent = CampusGraphAgent(
        model, tools, max_steps=2
    )

    result = agent.chat("budget", "Find a room")

    assert result["status"] == "awaiting_clarification"

    result = agent.chat("budget", "2026-12-02")

    assert result["status"] == "error"
    assert result["error"]["type"] == "step_limit"
    assert agent.get_state("budget")["step"] == 2
    assert tools.trace == []


def test_model_clarification_parser():
    result = LocalQwenModel.parse_decision(
        '{"ask_user":"What date?"}'
    )

    assert result == {"ask_user": "What date?"}

    with pytest.raises(ValueError):
        LocalQwenModel.parse_decision(
            '{"ask_user":""}'
        )