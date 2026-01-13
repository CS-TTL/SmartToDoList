import sys
from agent import SmartAgent
import json

def main():
    print("Welcome to Smart ToDo List Agent!")
    print("Type your messy request (or 'exit' to quit).")
    
    try:
        agent = SmartAgent()
    except ValueError as e:
        print(f"Error: {e}")
        print("Please ensure GEMINI_API_KEY is set in your .env file.")
        sys.exit(1)

    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue

            print("Thinking...")
            result = agent.parse_input(user_input)
            
            print(f"Agent Action: {json.dumps(result, indent=2)}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
