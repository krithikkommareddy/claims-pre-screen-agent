import asyncio
import json
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import root_agent
from app.logging_plugin import JsonFileLoggingPlugin

# IMPORTANT: ADK infers app name "agents" from your environment
APP_NAME = "agents"
USER_ID = "demo_user"
SESSION_ID = "demo_session"


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <path_to_claim_json>")
        sys.exit(1)

    json_path = sys.argv[1]

    # 1) Load the claim JSON
    with open(json_path, "r") as f:
        claim = json.load(f)

    print("\n=== INPUT CLAIM JSON ===")
    print(json.dumps(claim, indent=2))

    # 2) Create the session service and *create a session* (async)
    session_service = InMemorySessionService()

    async def init_session() -> None:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=SESSION_ID,
        )

    # This is the piece that was missing: we must actually create the session
    asyncio.run(init_session())

    # 3) Create the Runner with our logging plugin
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
        plugins=[JsonFileLoggingPlugin()],
    )

    # 4) Build the user message: the claim JSON is the "query"
    content = types.Content(
        role="user",
        parts=[
            types.Part(
                text=(
                    "Here is a medical claim in JSON format. "
                    "Please analyze it using your tools and advise how to improve "
                    "its chances of approval:\n\n"
                    + json.dumps(claim, indent=2)
                )
            )
        ],
    )

    print("\n=== RUNNING AGENT ===")

    final_text = None

    # 5) Call the agent for this specific user+session
    for event in runner.run(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=content,
    ):
        if event.is_final_response():
            if event.content:
                final_text = "\n".join(
                    part.text
                    for part in event.content.parts
                    if getattr(part, "text", None)
                )

    print("\n=== AGENT FINAL RESPONSE ===")
    print(final_text or "No final response received.")


if __name__ == "__main__":
    main()