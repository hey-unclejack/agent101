from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from call_model import MODEL, PROMPT, ask_model


class AskModelTests(TestCase):
    def test_sends_prompt_to_model_and_returns_generated_text(self):
        responses = Mock()
        responses.create.return_value = SimpleNamespace(
            output_text="No problem, thanks for letting me know."
        )
        client = SimpleNamespace(responses=responses)

        reply = ask_model(PROMPT, client)

        self.assertEqual(reply, "No problem, thanks for letting me know.")
        responses.create.assert_called_once_with(model=MODEL, input=PROMPT)


if __name__ == "__main__":
    import unittest

    unittest.main()
