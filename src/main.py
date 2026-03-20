from src.agent import run_it_agent

def main() -> None:
    print("IT Support Agent")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user_prompt = input("Enter incident description: ").strip()

        if user_prompt.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not user_prompt:
            continue

        run_it_agent(user_prompt)


if __name__ == "__main__":
    main()