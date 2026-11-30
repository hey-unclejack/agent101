import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from agent_loop import (
    MAX_MODEL_REQUESTS,
    ModelTurn,
    ToolCall,
    agent_loop,
    execute_job_tool,
    run_agent,
)


def response(response_id, output, output_text=""):
    return SimpleNamespace(id=response_id, output=output, output_text=output_text)


def function_call(
    call_id="call-1",
    name="search_saved_jobs",
    arguments='{"keyword": "Customer Support Associate"}',
):
    return SimpleNamespace(
        type="function_call",
        call_id=call_id,
        name=name,
        arguments=arguments,
    )


class AgentLoopTests(unittest.TestCase):
    def test_real_adapter_shape_returns_tool_result_to_follow_up_request(self):
        client = SimpleNamespace(
            responses=SimpleNamespace(
                create=Mock(
                    side_effect=[
                        response("response-1", [function_call()]),
                        response(
                            "response-2",
                            [],
                            "The Customer Support Associate opening is at Northstar Books in Taipei.",
                        ),
                    ]
                )
            )
        )

        answer = run_agent(client)

        self.assertEqual(
            answer,
            "The Customer Support Associate opening is at Northstar Books in Taipei.",
        )
        self.assertEqual(client.responses.create.call_count, 2)
        second_request = client.responses.create.call_args_list[1]
        self.assertEqual(second_request.kwargs["previous_response_id"], "response-1")
        self.assertEqual(
            second_request.kwargs["input"],
            [
                {
                    "type": "function_call_output",
                    "call_id": "call-1",
                        "output": '[{"title": "Customer Support Associate", "company": "Northstar Books", "location": "Taipei"}]',
                }
            ],
        )
        self.assertFalse(second_request.kwargs["parallel_tool_calls"])

    def test_final_response_returns_without_running_a_tool(self):
        ask_model = Mock(
            return_value=ModelTurn(state="response-1", text="No lookup needed.", tool_calls=[])
        )
        execute_tool = Mock()

        answer = agent_loop("Say hello.", ask_model, execute_tool)

        self.assertEqual(answer, "No lookup needed.")
        execute_tool.assert_not_called()

    def test_unknown_tool_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown tool"):
            execute_job_tool("delete_saved_jobs", {"keyword": "support"})

    def test_saved_job_search_returns_only_matching_public_fields(self):
        result = execute_job_tool(
            "search_saved_jobs", {"keyword": "Customer Support Associate"}
        )

        self.assertEqual(result, '[{"title": "Customer Support Associate", "company": "Northstar Books", "location": "Taipei"}]')

    def test_job_search_requires_a_keyword(self):
        with self.assertRaisesRegex(ValueError, "keyword"):
            execute_job_tool("search_saved_jobs", {})

    def test_request_limit_stops_before_unmatched_tool_execution(self):
        calls = []

        def ask_model(_task, state, _results):
            calls.append(state)
            return ModelTurn(
                state=f"response-{len(calls)}",
                text="",
                tool_calls=[ToolCall(
                    "call-1",
                    "search_saved_jobs",
                    {"keyword": "support"},
                )],
            )

        execute_tool = Mock(return_value="[]")

        with self.assertRaisesRegex(RuntimeError, "Stopped before"):
            agent_loop("Find a saved job.", ask_model, execute_tool, max_requests=2)

        self.assertEqual(len(calls), 2)
        execute_tool.assert_called_once()

    def test_request_limit_default_is_bounded(self):
        self.assertEqual(MAX_MODEL_REQUESTS, 3)
        self.assertGreater(MAX_MODEL_REQUESTS, 0)


if __name__ == "__main__":
    unittest.main()
