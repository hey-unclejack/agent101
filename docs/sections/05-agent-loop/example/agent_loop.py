"""A local simulation of an application-executed Agent Loop."""

# --8<-- [start:complete-example]
# --8<-- [start:agent-loop]
def agent_loop(messages, ask_model, execute_tool, max_turns=3):
    """Run the application-side handoff until a final answer or turn limit."""
    for _ in range(max_turns):
        response = ask_model(messages)

        # --8<-- [start:loop-final]
        if response.get("type") == "final":
            return response["content"]
        # --8<-- [end:loop-final]

        # --8<-- [start:loop-dispatch]
        if response.get("type") != "tool_call":
            raise ValueError("Response must be 'final' or 'tool_call'.")

        tool_name = response["name"]
        tool_arguments = response.get("arguments", {})
        tool_result = execute_tool(tool_name, tool_arguments)
        # --8<-- [end:loop-dispatch]

        # --8<-- [start:loop-feedback]
        messages.append({"role": "assistant", "content": response})
        messages.append(
            {"role": "tool", "name": tool_name, "content": tool_result}
        )
    # --8<-- [end:loop-feedback]
    raise RuntimeError("Stopped before a final answer.")
# --8<-- [end:agent-loop]


# The local operation and scripted model are adapters for this example only.
PANTRY = {"milk": 0}


def check_pantry(arguments):
    """Read the example inventory; this function has no external effects."""
    item = arguments.get("item", "milk")
    quantity = PANTRY.get(item)
    if quantity is None:
        return f"No pantry entry for {item}."
    return f"{item.title()}: {quantity} cartons left."


def scripted_model(messages):
    """Return predictable responses instead of calling a live language model."""
    if messages[-1]["role"] == "tool":
        result = messages[-1]["content"]
        return {"type": "final", "content": f"{result} Add milk to the shopping list."}
    return {
        "type": "tool_call",
        "name": "check_pantry",
        "arguments": {"item": "milk"},
    }


def pantry_tool(name, arguments):
    """Connect the loop's generic executor seam to this example's one tool."""
    if name != "check_pantry":
        raise ValueError(f"Unknown tool: {name}")
    return check_pantry(arguments)


def run_pantry_example() -> str:
    messages = [
        {"role": "user", "content": "Should I buy milk?"}
    ]
    return agent_loop(messages, scripted_model, pantry_tool)


if __name__ == "__main__":
    print("Question: Should I buy milk?")
    print(run_pantry_example())
# --8<-- [end:complete-example]
