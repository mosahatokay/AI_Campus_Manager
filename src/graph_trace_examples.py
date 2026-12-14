import json
from pathlib import Path

from langgraph.types import Command

from .graph_agent import CampusGraphAgent
from .agent_models import ScriptedModel
from .mock_backend import MockBackend
from .tools import CampusTools


OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "docs" / "traces"
)

OUTPUT.mkdir(parents=True, exist_ok=True)


def save_trace(name, data):
    path = OUTPUT / f"milestone2_{name}.json"

    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Saved: {path.name}")


def stream_updates(graph, payload, config):
    updates = []

    for event in graph.stream(
        payload,
        config=config,
        stream_mode="updates"
    ):
        for node, changes in event.items():

            if node == "__interrupt__":
                changes = [
                    item.value for item in changes
                ]

            updates.append({
                "node": node,
                "changes": changes
            })

    return updates


def run_scenario(
    name, actions, question,
    fail_next=0, max_steps=6,
    clarification=None
):
    backend = MockBackend()
    backend.fail_next = fail_next

    tools = CampusTools(backend)
    model = ScriptedModel(actions)

    agent = CampusGraphAgent(
        model, tools, max_steps=max_steps
    )

    graph = agent.graph
    config = agent.config(name)

    message = {
        "role": "user",
        "content": question
    }

    updates = stream_updates(
        graph,
        {
            "session_id": name,
            "messages": [message],
            "compact_dialogue": [message],
            "max_steps": max_steps
        },
        config
    )

    checkpoint = None

    if clarification is not None:
        snapshot = graph.get_state(config)

        assert "clarification" in snapshot.next
        assert tools.trace == []

        checkpoint = {
            "thread_id": name,
            "next_nodes": list(snapshot.next),
            "step_before_resume": snapshot.values["step"],
            "status_before_resume": snapshot.values["status"],
            "question": snapshot.values[
                "clarification_question"
            ],
            "human_input": clarification
        }

        updates.extend(
            stream_updates(
                graph,
                Command(resume=clarification),
                config
            )
        )

    state = agent.get_state(name)

    save_trace(name, {
        "scenario": name,
        "thread_id": name,
        "user_request": question,
        "checkpoint": checkpoint,
        "result": state["result"],
        "steps": state["step"],
        "max_steps": max_steps,
        "status": state["status"],
        "graph_updates": updates,
        "graph_audit": state["audit"],
        "tool_trace": tools.trace,
        "memory": state.get("memory", [])
    })


def main():
    find_action = {
        "tool": "find_rooms",
        "arguments": {
            "date": "2026-12-02",
            "min_capacity": 35,
            "min_computers": 20,
            "require_projector": True
        }
    }

    availability_action = {
        "tool": "get_availability",
        "arguments": {
            "room_id": 4,
            "date": "2026-12-02"
        }
    }

    run_scenario(
        "success",
        [
            find_action,
            {"message": "Suitable rooms found"}
        ],
        "Find a room for 35 students on "
        "2026-12-02 with 20 computers and a projector"
    )

    run_scenario(
        "missing_information",
        [
            {"ask_user": "What date do you need?"},
            find_action,
            {"message": "Suitable rooms found"}
        ],
        "Find a room for 35 students "
        "with 20 computers and a projector",
        clarification="2026-12-02"
    )

    run_scenario(
        "transient_failure",
        [
            availability_action,
            {"message": "Availability checked"}
        ],
        "Check room 4 on 2026-12-02",
        fail_next=1
    )

    run_scenario(
        "step_limit",
        [availability_action] * 6,
        "Check room 4 on 2026-12-02",
        max_steps=6
    )



def demonstrate_checkpoint():
    tools = CampusTools(MockBackend())

    model = ScriptedModel([
        {"ask_user": "What date do you need?"},
        {"message": "Session B answer"},
        {
            "tool": "get_availability",
            "arguments": {
                "room_id": 4,
                "date": "2026-12-02"
            }
        },
        {"message": "Room 4 availability checked"}
    ])

    agent = CampusGraphAgent(model, tools)

    first = agent.chat(
        "session_A", "Check availability of room 4"
    )

    assert first["status"] == "awaiting_clarification"

    before = agent.graph.get_state(
        agent.config("session_A")
    )

    second = agent.chat(
        "session_B", "Independent session B"
    )

    assert second["status"] == "ok"

    after = agent.graph.get_state(
        agent.config("session_A")
    )

    assert before.values == after.values
    assert before.next == after.next
    assert "clarification" in after.next

    resumed = agent.chat(
        "session_A", "2026-12-02"
    )

    assert resumed["status"] == "ok"

    state_a = agent.get_state("session_A")
    state_b = agent.get_state("session_B")

    assert "Independent session B" not in str(
        state_a["messages"]
    )

    assert "Check availability of room 4" not in str(
        state_b["messages"]
    )

    assert state_a["step"] == 3
    assert state_b["step"] == 1

    save_trace("checkpoint_isolation", {
        "session_A_paused": first,
        "session_A_next_nodes": list(before.next),
        "session_B_result": second,
        "session_A_unchanged": before.values == after.values,
        "session_A_resumed": resumed,
        "session_A_state": state_a,
        "session_B_state": state_b,
        "session_isolation_verified": True,
        "tool_trace": tools.trace
    })


if __name__ == "__main__":
    main()
    demonstrate_checkpoint()