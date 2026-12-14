from copy import deepcopy
from langgraph.types import Command

from .agent_graph import build_graph
from .tools import err


class CampusGraphAgent:

    def __init__(
        self, model, campus_tools,
        context_mode="full", max_steps=6
    ):
        if context_mode not in {"full", "compact"}:
            raise ValueError("Invalid context mode")

        if type(max_steps) is not int or max_steps < 1:
            raise ValueError("Invalid step limit")

        self.max_steps = max_steps
        self.graph = build_graph(
            model, campus_tools, context_mode
        )

    def config(self, session_id):
        if not isinstance(session_id, str) or not session_id.strip():
            raise ValueError("Invalid session ID")

        return {
            "configurable": {"thread_id": session_id},
            "recursion_limit": self.max_steps * 6 + 16
        }

    def pending(self, session_id):
        snapshot = self.graph.get_state(
            self.config(session_id)
        )

        if "approval" not in snapshot.next:
            return None

        action = snapshot.values["action"]

        return deepcopy({
            "tool": action["tool"],
            "arguments": action["arguments"]
        })

    def clarification(self, session_id):
        snapshot = self.graph.get_state(
            self.config(session_id)
        )

        if "clarification" not in snapshot.next:
            return None

        return snapshot.values.get(
            "clarification_question"
        )

    def response(self, session_id, state):
        proposal = self.pending(session_id)

        if proposal is not None:
            return {
                "status": "awaiting_confirmation",
                "proposal": proposal
            }

        question = self.clarification(session_id)

        if question is not None:
            return {
                "status": "awaiting_clarification",
                "question": question
            }

        return state["result"]

    def chat(self, session_id, user_text):
        config = self.config(session_id)
        proposal = self.pending(session_id)

        if proposal is not None:
            return {
                "status": "awaiting_confirmation",
                "proposal": proposal
            }

        if not isinstance(user_text, str) or not user_text.strip():
            return err("invalid_input", "Empty message")

        if self.clarification(session_id) is not None:
            state = self.graph.invoke(
                Command(resume=user_text),
                config=config
            )

            return self.response(session_id, state)

        message = {
            "role": "user",
            "content": user_text
        }

        state = self.graph.invoke(
            {
                "session_id": session_id,
                "messages": [message],
                "compact_dialogue": [message],
                "max_steps": self.max_steps
            },
            config=config
        )

        return self.response(session_id, state)

    def confirm(self, session_id, *, approved):
        if type(approved) is not bool:
            raise ValueError("Explicit boolean required")

        if self.pending(session_id) is None:
            return err(
                "no_pending_action",
                "No action awaiting approval"
            )

        state = self.graph.invoke(
            Command(resume=approved),
            config=self.config(session_id)
        )

        return state["result"]

    def get_state(self, session_id):
        return deepcopy(
            self.graph.get_state(
                self.config(session_id)
            ).values
        )