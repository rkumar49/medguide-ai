import sqlite3
conn = sqlite3.connect("medical_memory.db")
rows = conn.execute(
    "SELECT ts, thread_id, route, question, answer FROM chat_log ORDER BY id"
).fetchall()
print(f"{len(rows)} logged conversation(s)\n")
for ts, tid, route, q, a in rows:
    print("─" * 72)
    print(f"[{ts}]  thread={tid[:8]}  route={route}")
    print(f"  Q: {q}")
    print(f"  A: {(a or '')[:300]}{'…' if a and len(a) > 300 else ''}")
print("─" * 72)