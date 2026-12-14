import json
from pathlib import Path

from .graph_agent import CampusGraphAgent
from .agent_models import ScriptedModel
from .mock_backend import MockBackend
from .tools import CampusTools


OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "docs" / "traces"
)

OUTPUT.mkdir(parents=True, exist_ok=True)


def run_scenario(name, actions, question, fail_next=0):
    backend = MockBackend()
    backend.fail_next = fail_next

    tools = CampusTools(backend)
    model = ScriptedModel(actions)
    agent = CampusGraphAgent(model, tools)

    result = agent.chat(name, question)
    state = agent.get_state(name)

    trace = {
        "scenario": name,
        "user_request": question,
        "result": result,
        "steps": state["step"],
        "status": state["status"],
        "graph_audit": state["audit"],
        "tool_trace": tools.trace,
        "memory": state.get("memory", [])
    }

    path = OUTPUT / f"milestone2_{name}.json"

    path.write_text(
        json.dumps(trace, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Saved: {path.name}")


def main():
    run_scenario(
        "success",
        [
            {
                "tool": "find_rooms",
                "arguments": {
                    "date": "2026-12-02",
                    "min_capacity": 35,
                    "min_computers": 20,
                    "require_projector": True
                }
            },
            {"message": "Suitable rooms found"}
        ],
        "Find a room for 35 students on 2026-12-02 with 20 computers and a projector"
    )

    run_scenario(
        "missing_information",
        [
            {"message": "What date do you need?"}
        ],
        "Find a room"
    )

    run_scenario(
        "transient_failure",
        [
            {
                "tool": "get_availability",
                "arguments": {
                    "room_id": 4,
                    "date": "2026-12-02"
                }
            },
            {"message": "Availability checked"}
        ],
        "Check room 4 on 2026-12-02",
        fail_next=1
    )


if __name__ == "__main__":
    main()
