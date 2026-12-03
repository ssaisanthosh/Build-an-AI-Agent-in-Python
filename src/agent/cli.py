from dotenv import load_dotenv


def main():
    # Load environment variables before importing the agent.
    load_dotenv()

    from .agent import Agent

    agent = Agent()

    print("Agent ready. Type 'quit' to exit.")

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            answer = agent.run(user_input)
            print(f"\nAgent: {answer}")
        except Exception as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    main()
