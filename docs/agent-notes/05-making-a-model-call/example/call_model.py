"""Send one text request to a hosted model and print its reply."""

# --8<-- [start:complete-program]
MODEL = "gpt-5.4-mini-2026-03-17"
PROMPT = (
    "Summarize this fictional job posting in three plain-language bullets. "
    "Role: Customer Support Associate. Company: Northstar Books. "
    "Location: Taipei. Work: answer customer questions and update account "
    "records. Requirements: clear writing and one year of customer service "
    "experience. Application deadline: 2027-12-15."
)


def ask_model(prompt, client):
    """Send one prompt and return the generated text."""
    # --8<-- [start:model-request]
    response = client.responses.create(
        model=MODEL,
        input=prompt,
    )
    # --8<-- [end:model-request]

    # --8<-- [start:read-output]
    return response.output_text
    # --8<-- [end:read-output]


# --8<-- [start:run-example]
def main():
    from openai import OpenAI

    client = OpenAI()
    reply = ask_model(PROMPT, client)
    print(reply)


if __name__ == "__main__":
    main()
# --8<-- [end:run-example]
# --8<-- [end:complete-program]
