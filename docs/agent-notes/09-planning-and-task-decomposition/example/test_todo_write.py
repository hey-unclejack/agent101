import unittest

from todo_write import TodoManager, dispatch_tool, make_handlers


class TodoManagerTests(unittest.TestCase):
    def test_update_replaces_and_renders_current_plan(self):
        manager = TodoManager()
        first = manager.update([
            {"content": "Read the saved posting", "status": "pending"},
            {"content": "Draft a note", "status": "pending"},
        ])
        second = manager.update([
            {"content": "Read the saved posting", "status": "completed"},
            {"content": "Draft a note", "status": "in_progress"},
        ])

        self.assertIn("[ ] Read the saved posting", first)
        self.assertIn("[x] Read the saved posting", second)
        self.assertIn("[>] Draft a note", second)
        self.assertEqual(len(manager.items), 2)

    def test_invalid_update_does_not_replace_valid_state(self):
        manager = TodoManager()
        manager.update([{"content": "Read the saved posting", "status": "pending"}])
        before = manager.render()

        with self.assertRaises(ValueError):
            manager.update([{"content": "Draft a note", "status": "finished"}])

        self.assertEqual(manager.render(), before)

    def test_only_one_task_can_be_active_in_this_sequential_example(self):
        manager = TodoManager()

        with self.assertRaisesRegex(ValueError, "one active task"):
            manager.update([
                {"content": "Compare the listing", "status": "in_progress"},
                {"content": "Draft a note", "status": "in_progress"},
            ])

    def test_planning_and_action_tools_have_separate_handlers(self):
        manager = TodoManager()
        handlers = make_handlers(manager)

        plan = dispatch_tool(
            "todo_write",
            {"items": [{"content": "Read the posting", "status": "pending"}]},
            handlers,
        )
        job = dispatch_tool(
            "search_saved_job", {"title": "Customer Support Associate"}, handlers
        )

        self.assertIn("Read the posting", plan)
        self.assertEqual(job["location"], "Taipei")
        self.assertEqual(manager.items[0]["status"], "pending")


if __name__ == "__main__":
    unittest.main()
