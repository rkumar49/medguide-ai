import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

DB = "medical_memory.db"

conn = sqlite3.connect(DB, check_same_thread=False)
memory = SqliteSaver(conn)

threads = conn.execute(
    "SELECT thread_id, COUNT(*) FROM checkpoints GROUP BY thread_id ORDER BY thread_id"
).fetchall()

print(f"Found {len(threads)} conversation thread(s)\n")

for tid, count in threads:
    print("=" * 70)
    print(f"Thread: {tid}  ({count} checkpoints)")
    print("=" * 70)

    tup = memory.get_tuple({"configurable": {"thread_id": tid}})
    if not tup:
        print("  (no data)\n")
        continue

    values = tup.checkpoint.get("channel_values", {})
    history = values.get("history") or []
    question = values.get("question", "")
    answer = values.get("answer", "")
    route = values.get("route", "")

    if history:
        print("  Recent history sent by the UI:")
        for m in history:
            role = m.get("role", "?")
            content = (m.get("content") or "")[:200]
            print(f"    [{role}] {content}")
        print()

    if question:
        print(f"  Latest question: {question}")
    if answer:
        print(f"  Latest answer:\n    {answer}")
    if route:
        print(f"  Route taken: {route}")
    print()