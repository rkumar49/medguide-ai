import sys, sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

conn = sqlite3.connect("medical_memory.db", check_same_thread=False)

if len(sys.argv) > 1:
    tid = sys.argv[1]
else:
    row = conn.execute(
        "SELECT thread_id FROM chat_log ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if not row:
        print("No conversations logged yet. Ask a question in the UI first.")
        sys.exit(1)
    tid = row[0]
    print("(no ID given — using most recent thread from chat_log)")

print(f"Tracing thread: {tid}\n")

memory = SqliteSaver(conn)
cps = sorted(
    memory.list({"configurable": {"thread_id": tid}}),
    key=lambda c: c.config["configurable"]["checkpoint_id"],
)
if not cps:
    print("No checkpoints found for that thread ID.")
    sys.exit(0)

for cp in cps:
    v = cp.checkpoint.get("channel_values", {})
    cid = cp.config["configurable"]["checkpoint_id"][:13]
    print(f"── checkpoint {cid} ──")
    for k in ("question", "route", "image_description"):
        if v.get(k):
            print(f"  {k}: {v[k]}")
    if v.get("kb"):
        print(f"  kb: {len(v['kb'])} hits, top score {v['kb'][0]['score']}")
    if v.get("web"):
        print(f"  web: {len(v['web'])} results")
    if v.get("answer"):
        print(f"  answer: {v['answer'][:200]}...")
    print()