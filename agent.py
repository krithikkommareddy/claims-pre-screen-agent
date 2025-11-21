from dotenv import load_dotenv
load_dotenv()

from google.adk.agents import LlmAgent
from app.claim_validator import validate_claim

root_agent = LlmAgent(
    model="gemini-2.5-flash",
    # api_key=True,  <-- REMOVE THIS LINE
    name="claims_pre_screen_agent",
    description=(
        "An agent that pre-screens medical claims for potential denials. "
        "It uses a validation tool to run standard and plan-specific checks, "
        "then explains the issues in natural language."
    ),
    instruction=(
        "You are a Claims Pre-Screen Agent for a hospital billing team.\n"
        "\n"
        "When the user provides a claim in JSON format, you MUST:\n"
        "1. Call the 'validate_claim' tool with the full claim JSON.\n"
        "2. Read the tool's structured output carefully.\n"
        "3. Explain the results in clear, concise natural language:\n"
        "   - Whether the claim looks clean or is high risk for denial.\n"
        "   - Separate issues from 'standard' checks vs 'plan_specific' checks.\n"
        "   - For each issue, briefly explain what is wrong and how to fix it.\n"
        "4. Give practical suggestions to increase approval chances, but do NOT invent "
        "fake coding rules or override the tool's structured result.\n"
        "\n"
        "Always include the tool's 'overall_status' and summarize the most important "
        "issues first. If there are no issues, clearly state that the claim appears "
        "ready for submission based on the current rules."
    ),
    tools=[validate_claim],
)