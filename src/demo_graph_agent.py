import json

from .graph_agent import CampusGraphAgent
from .agent_models import ScriptedModel
from .mock_backend import MockBackend
from .tools import CampusTools


def display(title, data):
    print("\n=== " + title + " ===")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def main():
    backend = MockBackend()
    tools = CampusTools(backend)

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
        {"message": "Suitable rooms found"},
        {
            "tool": "create_reservation",
            "arguments": {
                "room_id": 12,
                "event_name": "LangGraph Demo Exam",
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

    agent = CampusGraphAgent(
        model, tools, context_mode="compact"
    )

    display(
        "1. Room Search",
        agent.chat("secretary", "Find a suitable room")
    )

    display(
        "2. Reservation Proposal",
        agent.chat("secretary", "Book room 12")
    )

    display(
        "3. Before Approval",
        {"reservations": len(backend.reservations)}
    )

    display(
        "4. Human Approval",
        agent.confirm("secretary", approved=True)
    )

    display(
        "5. After Approval",
        {"reservations": len(backend.reservations)}
    )

    display("6. Tool Trace", tools.trace)

    display(
        "7. LangGraph Audit",
        agent.get_state("secretary")["audit"]
    )


if __name__ == "__main__":
    main()