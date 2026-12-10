from answers import Assistant

bot = Assistant()
print("Type a question (q to quit). Try 'scan the room' first.")
while True:
    q = input("> ").strip()
    if q.lower() == "q":
        break
    reply, action = bot.handle(q)
    print(f"Robot: {reply}   [{bot.last_intent}]")
    if action == "scan":
        n = int(input("  (simulated scan) people counted: "))
        print("Robot:", bot.update(n))
