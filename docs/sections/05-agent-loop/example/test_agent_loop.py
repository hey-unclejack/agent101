import unittest
from unittest.mock import Mock

from agent_loop import agent_loop, pantry_tool, run_pantry_example


class AgentLoopTests(unittest.TestCase):
    def test_generic_loop_returns_tool_result_to_model(self):
        seen_contexts = []

        def ask_model(messages):
            seen_contexts.append(list(messages))
            if len(seen_contexts) == 1:
                return {
                    "type": "tool_call",
                    "name": "lookup_temperature",
                    "arguments": {"city": "Taipei"},
                }
            observation = messages[-1]["content"]
            self.assertEqual(observation, "Taipei: 24 C")
            return {"type": "final", "content": f"It is {observation}."}

        answer = agent_loop(
            [{"role": "user", "content": "What is the temperature?"}],
            ask_model,
            lambda name, args: f"{args['city']}: 24 C" if name == "lookup_temperature" else "?",
        )

        self.assertEqual(answer, "It is Taipei: 24 C.")
        self.assertEqual(len(seen_contexts), 2)

    def test_local_pantry_example_uses_the_same_loop(self):
        self.assertIn("Add milk", run_pantry_example())

    def test_loop_stops_when_model_never_finishes(self):
        ask_model = Mock(
            return_value={"type": "tool_call", "name": "check_pantry", "arguments": {}}
        )
        execute_tool = Mock(return_value="Still checking")

        with self.assertRaisesRegex(RuntimeError, "Stopped before a final answer"):
            agent_loop([], ask_model, execute_tool, max_turns=2)

        self.assertEqual(ask_model.call_count, 2)
        self.assertEqual(execute_tool.call_count, 2)

    def test_pantry_adapter_rejects_unknown_tool(self):
        with self.assertRaisesRegex(ValueError, "Unknown tool"):
            pantry_tool("delete_everything", {})


if __name__ == "__main__":
    unittest.main()
