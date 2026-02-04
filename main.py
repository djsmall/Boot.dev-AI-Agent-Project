import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import call_function, available_functions
from config import MAX_ITERS

def main():
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    for _ in range(MAX_ITERS):
        response = client.models.generate_content(
            model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
            )
        )
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        if not response.usage_metadata:
            raise RuntimeError("Gemini API response appears to be malformed")
        if args.verbose:
            print("User prompt:", args.user_prompt)
            print("Prompt tokens:", response.usage_metadata.prompt_token_count)
            print("Response tokens:", response.usage_metadata.candidates_token_count)
        
        function_results = []
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("Error: parts list does not exist")
                if not function_call_result.parts[0].function_response :
                    raise Exception("Error: parts[0] not FunctionResponse object")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("Error: function_response.response field does not contain function result")
                else:
                    function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
            continue
        else:
            print("Response:")
            print(response.text)
            sys.exit(0)

    print("Error: Max iterations run with no final response.")
    sys.exit(1)


if __name__ == "__main__":
    main()
