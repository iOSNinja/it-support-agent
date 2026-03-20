import json
from openai import OpenAI

from src.config import OPENAI_API_KEY, MODEL_NAME
from src.prompts import SYSTEM_PROMPT
from src.tools.registry import tools_schema, AVAILABLE_FUNCTIONS

# THE AGENT EXECUTION LOOP

try:
    client = OpenAI(api_key=OPENAI_API_KEY)
except Exception as e:
    print(f"Error initializing OpenAI client: {e}")
    print("Please ensure your OPENAI_API_KEY is set in your environment variables.")

def run_it_agent(user_issue: str):
    print(f"\n--- New Incident: {user_issue} ---")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_issue}
    ]

    while True:
        print("\n[AI Thinking...]")
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=tools_schema,
            tool_choice="auto"
        )

        response_msg = response.choices[0].message
        # print(f"[AI response_msg]: {response_msg}")
        messages.append(response_msg)

        if response_msg.tool_calls:
            # print(f"[AI Tools Activated]: {response_msg.tool_calls}")
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                print(f"[AI Calling Tool]: {func_name}")
                # Retrieve the actual python function based on name
                function_to_call = AVAILABLE_FUNCTIONS.get(func_name)

                if function_to_call:
                    print(f"[AI Tool Arguments]: {func_args}")
                    # Execute the function
                    try:
                      tool_output = function_to_call(**func_args)
                    except Exception as e:
                      print(f"Error while executing {func_name}: {e}")
                      continue

                    # The API needs to know which tool_call_id this output belongs to.
                    # Create the dictionary that represents the "tool" message.

                    print(f"[AI Tool Result]: {tool_output}")

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": tool_output
                    })

                    # print(f"[AI Tool messages]: {messages}")

        else:
            print(f"\n[FINAL RESPONSE]: {response_msg.content}")
            break
