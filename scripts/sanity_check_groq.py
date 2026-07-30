import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file for Waypoint
load_dotenv()

def main():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("Error: GROQ_API_KEY is missing or empty in .env file.")
        print("Please set GROQ_API_KEY in your .env file before running this sanity check.")
        sys.exit(1)

    try:
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model_name="llama-3.3-70b-versatile",
            api_key=api_key
        )

        prompt = "Say hello in exactly five words."
        response = llm.invoke(prompt)

        print("Raw response from Groq:")
        print(response.content)

    except Exception as e:
        print(f"Error during Groq API call: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
