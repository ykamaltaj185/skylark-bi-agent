from agent.agent import ask_agent


question = input(
    "\nAsk your business question: "
)


print("\n")
print("=" * 60)
print("BUSINESS INTELLIGENCE AGENT")
print("=" * 60)


answer = ask_agent(
    question
)


print("\nANSWER:\n")
print(answer)