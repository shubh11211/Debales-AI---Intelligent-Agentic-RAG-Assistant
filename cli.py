"""
cli.py – Simple command-line interface for the Debales AI agent.
Usage:  python cli.py
"""

from dotenv import load_dotenv
load_dotenv()

from agent import chat

BANNER = """
╔══════════════════════════════════════════════════╗
║         🤖  Debales AI Assistant  🤖             ║
║  Powered by LangGraph · RAG · SerpAPI            ║
║  Type  'exit' or 'quit' to stop.                 ║
╚══════════════════════════════════════════════════╝
"""

def main():
    print(BANNER)
    while True:
        try:
            query = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye! 👋")
            break

        if not query:
            continue
        if query.lower() in ("exit", "quit", "bye"):
            print("Goodbye! 👋")
            break

        print("\nAssistant: ", end="", flush=True)
        try:
            answer = chat(query)
            print(answer)
        except Exception as exc:
            print(f"[ERROR] {exc}")
        print()


if __name__ == "__main__":
    main()
