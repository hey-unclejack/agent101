import unittest
from unittest.mock import patch

from permissions import HANDLERS, POLICY, SENT_EMAILS, SUBMITTED_APPLICATIONS, dispatch


class PermissionBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        SUBMITTED_APPLICATIONS.clear()
        SENT_EMAILS.clear()

    def test_allowed_search_runs_without_prompting(self) -> None:
        def unexpected_prompt(_: str) -> str:
            self.fail("an allowed search must not ask for confirmation")

        result = dispatch(
            "search_saved_jobs",
            {"employer": "Northstar Books"},
            ask=unexpected_prompt,
        )
        self.assertEqual(result, "Customer Support Associate; Inventory Coordinator")

    def test_confirmed_submission_reaches_handler(self) -> None:
        prompts: list[str] = []

        def approve(prompt: str) -> str:
            prompts.append(prompt)
            return "yes"

        result = dispatch(
            "submit_application",
            {"employer": "Northstar Books", "title": "Customer Support Associate"},
            ask=approve,
        )
        self.assertIn("Customer Support Associate", prompts[0])
        self.assertEqual(len(SUBMITTED_APPLICATIONS), 1)
        self.assertIn("Fictionally submitted", result)

    def test_declined_submission_never_reaches_handler(self) -> None:
        result = dispatch(
            "submit_application",
            {"employer": "Northstar Books", "title": "Customer Support Associate"},
            ask=lambda _: "no",
        )
        self.assertEqual(result, "Not submitted: confirmation was not given.")
        self.assertEqual(SUBMITTED_APPLICATIONS, [])

    def test_known_but_unauthorized_action_is_denied_before_handler(self) -> None:
        self.assertIn("email_employer", HANDLERS)

        def unexpected_prompt(_: str) -> str:
            self.fail("an unknown action must be denied without asking")

        result = dispatch(
            "email_employer",
            {"employer": "Northstar Books"},
            ask=unexpected_prompt,
        )
        self.assertEqual(result, "Denied: email_employer is not allowed.")
        self.assertEqual(SENT_EMAILS, [])
        self.assertEqual(SUBMITTED_APPLICATIONS, [])

    def test_unknown_action_is_denied_without_prompt_or_handler(self) -> None:
        result = dispatch("unknown_action", {}, ask=lambda _: self.fail("must not prompt"))
        self.assertEqual(result, "Denied: unknown_action is not allowed.")
        self.assertEqual(SENT_EMAILS, [])

    def test_invalid_policy_value_fails_closed(self) -> None:
        def unexpected_prompt(_: str) -> str:
            self.fail("an invalid policy value must not ask or execute")

        with patch.dict(POLICY, {"submit_application": "alow"}):
            result = dispatch(
                "submit_application",
                {"employer": "Northstar Books", "title": "Customer Support Associate"},
                ask=unexpected_prompt,
            )
        self.assertEqual(result, "Denied: submit_application is not allowed.")
        self.assertEqual(SUBMITTED_APPLICATIONS, [])


if __name__ == "__main__":
    unittest.main()
