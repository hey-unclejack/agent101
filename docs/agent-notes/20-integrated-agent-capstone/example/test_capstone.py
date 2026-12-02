import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from capstone import (
    INSTRUCTIONS,
    MODEL,
    TOOLS,
    ModelTurn,
    ToolCall,
    ToolResult,
    agent_loop,
    make_search_executor,
    offer_shortlist,
    run_agent,
    save_selected_job,
    search_jobs,
)


class CapstoneTests(unittest.TestCase):
    def test_search_filters_and_keeps_unknown_schedule(self):
        results = search_jobs("Taipei", "part-time")

        self.assertEqual([job["id"] for job in results], ["NS-101", "HW-207"])
        self.assertIsNone(results[1]["schedule"])

    def test_executor_rejects_unknown_tools_and_extra_arguments(self):
        execute = make_search_executor(set())

        with self.assertRaisesRegex(ValueError, "Unknown tool"):
            execute("delete_job", {})
        with self.assertRaisesRegex(ValueError, "requires"):
            execute("search_jobs", {"location": "Taipei", "job_type": "part-time", "all": True})

    def test_invalid_id_does_not_ask_for_approval_or_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shortlist.json"
            ask = Mock(return_value="y")

            result = save_selected_job("MADE-UP", {"NS-101"}, path, ask)

            self.assertIn("Not saved", result)
            ask.assert_not_called()
            self.assertFalse(path.exists())

    def test_declined_approval_does_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shortlist.json"
            result = offer_shortlist({"NS-101"}, path, lambda _: "no")

            self.assertIn("Not saved", result)
            self.assertFalse(path.exists())

    def test_approval_saves_only_the_selected_known_id(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shortlist.json"
            answers = iter(["NS-101", "y"])
            result = offer_shortlist({"NS-101", "HW-207"}, path, lambda _: next(answers))

            self.assertIn("Saved NS-101", result)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), ["NS-101"])

    def test_agent_loop_returns_tool_result_to_the_next_model_turn(self):
        seen = []
        turns = iter([
            ModelTurn("response-1", "", [ToolCall("call-1", "search_jobs", {"location": "Taipei", "job_type": "part-time"})]),
            ModelTurn("response-2", "Two part-time listings were found.", []),
        ])

        def ask_model(task, state, results):
            seen.append((state, results))
            return next(turns)

        answer = agent_loop("find work", ask_model, lambda _name, _args: "two records")

        self.assertEqual(answer, "Two part-time listings were found.")
        self.assertEqual(seen[0], (None, []))
        self.assertEqual(seen[1][0], "response-1")
        self.assertEqual(seen[1][1], [ToolResult("call-1", "two records")])

    def test_openai_adapter_requires_a_first_search_and_sends_matching_records(self):
        tool_call = SimpleNamespace(
            type="function_call",
            call_id="call-1",
            name="search_jobs",
            arguments='{"location": "Taipei", "job_type": "part-time"}',
        )
        client = Mock()
        client.responses.create.side_effect = [
            SimpleNamespace(id="response-1", output=[tool_call], output_text=""),
            SimpleNamespace(id="response-2", output=[], output_text="Two listings."),
        ]
        task = "Find part-time jobs in Taipei"
        visible_ids = set()

        answer = run_agent(client, task, make_search_executor(visible_ids))

        self.assertEqual(answer, "Two listings.")
        self.assertEqual(visible_ids, {"NS-101", "HW-207"})
        self.assertEqual(client.responses.create.call_count, 2)
        first, second = [request.kwargs for request in client.responses.create.call_args_list]
        common = {
            "model": MODEL,
            "instructions": INSTRUCTIONS,
            "tools": TOOLS,
            "parallel_tool_calls": False,
        }
        self.assertEqual(first, {**common, "input": task, "tool_choice": "required"})
        self.assertEqual(
            second,
            {
                **common,
                "previous_response_id": "response-1",
                "input": [{
                    "type": "function_call_output",
                    "call_id": "call-1",
                    "output": json.dumps([
                        {
                            "id": "NS-101",
                            "title": "Customer Support Associate",
                            "company": "Northstar Books",
                            "location": "Taipei",
                            "job_type": "part-time",
                            "schedule": "daytime",
                        },
                        {
                            "id": "HW-207",
                            "title": "Store Assistant",
                            "company": "Harbor Works",
                            "location": "Taipei",
                            "job_type": "part-time",
                            "schedule": None,
                        },
                    ]),
                }],
            },
        )

    def test_request_limit_stops_before_an_extra_tool_execution(self):
        turn = ModelTurn("response-1", "", [ToolCall("call-1", "search_jobs", {})])
        executed = []

        with self.assertRaisesRegex(RuntimeError, "request limit"):
            agent_loop("find work", lambda *_: turn, lambda *args: executed.append(args), max_requests=1)

        self.assertEqual(executed, [])

    def test_no_search_results_means_no_save_prompt(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shortlist.json"
            ask = Mock()

            result = offer_shortlist(set(), path, ask)

            self.assertIn("No search results", result)
            ask.assert_not_called()
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
