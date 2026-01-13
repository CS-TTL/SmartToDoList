import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import json

load_dotenv()

# Tool Definitions
def add_to_todo(item: str, priority: str = 'medium', tags: list[str] = []) -> dict:
    """Adds an item to the todo list.

    Args:
        item: The task description.
        priority: The priority level (low, medium, high).
        tags: A list of tags associated with the task.
    """
    return {"action": "add_to_todo", "item": item, "priority": priority, "tags": tags}

def schedule_event(event_title: str, start_time: str, duration_minutes: int = 60, location: str = '') -> dict:
    """Schedules a calendar event.

    Args:
        event_title: The title of the event.
        start_time: The start time of the event (ISO 8601 format preferred, or clear natural language).
        duration_minutes: Duration of the event in minutes.
        location: The location of the event.
    """
    return {"action": "schedule_event", "event_title": event_title, "start_time": start_time, "duration_minutes": duration_minutes, "location": location}

class SmartAgent:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.output_tools = [add_to_todo, schedule_event]

    def parse_input(self, text: str):
        """
        Parses natural language input into a structured function call.
        """
        prompt = f"""
        You are a smart assistant that manages a user's todo list and calendar.
        Analyze the following user input and determine if it's a task or a calendar event.
        Extract the relevant details and call the appropriate tool.
        If the input is ambiguous or missing details, infer reasonable defaults or use the context.
        Current time context may be needed for relative dates, but for now, pass the relative string if unsure.

        User Input: "{text}"
        """

        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash-lite',
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=self.output_tools,
                    tool_config=types.ToolConfig(
                         function_calling_config=types.FunctionCallingConfig(
                              mode='ANY'
                         )
                    )
                )
            )

            # Check if a function call was generated
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        fc = part.function_call
                        # In a real app, you would execute the function here.
                        # For this demo, we return the structure.
                        return {
                            "tool_name": fc.name,
                            "arguments": fc.args
                        }
                    if part.text:
                         return {"error": "Model returned text instead of function call", "text": part.text}
            
            return {"error": "No structured command found."}

        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    # Test
    agent = SmartAgent()
    print(agent.parse_input("Remind me to buy milk tomorrow"))
