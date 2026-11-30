import unittest

from tool_use import dispatch_tool


class ToolUseTests(unittest.TestCase):
    def test_search_tool_returns_matching_saved_job(self):
        result = dispatch_tool(
            "search_saved_jobs", {"keyword": "customer support"}
        )
        self.assertEqual(result, {
            "matches": [{
                "title": "Customer Support Associate",
                "company": "Northstar Books",
                "location": "Taipei",
            }],
        })

    def test_deadline_tool_returns_the_saved_deadline(self):
        result = dispatch_tool(
            "get_application_deadline",
            {"job_title": "Customer Support Associate"},
        )
        self.assertEqual(result, {
            "title": "Customer Support Associate",
            "deadline": "2027-12-15",
        })

    def test_unknown_name_does_not_run_a_handler(self):
        result = dispatch_tool("submit_application", {})
        self.assertEqual(result, {"error": "Unknown tool: submit_application"})

    def test_non_object_arguments_are_rejected(self):
        result = dispatch_tool("search_saved_jobs", "customer support")
        self.assertEqual(result, {"error": "Arguments must be an object."})

    def test_unexpected_arguments_are_rejected(self):
        result = dispatch_tool(
            "search_saved_jobs",
            {"keyword": "support", "delete_all": True},
        )
        self.assertEqual(
            result,
            {"error": "Arguments do not match the search_saved_jobs tool."},
        )

    def test_missing_job_deadline_is_reported(self):
        result = dispatch_tool(
            "get_application_deadline", {"job_title": "Unknown role"}
        )
        self.assertEqual(result, {"error": "Saved job not found."})

    def test_search_requires_a_non_empty_keyword(self):
        result = dispatch_tool("search_saved_jobs", {"keyword": "   "})
        self.assertEqual(result, {"error": "Enter a word or phrase to search for."})


if __name__ == "__main__":
    unittest.main()
