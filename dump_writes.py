import sqlite3, msgpack

conn = sqlite3.connect("medical_memory.db")

# Column names differ across langgraph-checkpoint-sqlite versions: 'blob' or 'value'
cols = [c[1] for c in conn.execute("PRAGMA table_info(writes)").fetchall()]
blob_col = "blob" if "blob" in cols else "value"

q = f"""
    SELECT thread_id, checkpoint_id, channel, type, {blob_col}
    FROM writes
    ORDER BY thread_id, checkpoint_id, idx
"""

for tid, cid, channel, typ, blob in conn.execute(q):
    if typ is None:
        print(f"[{tid[:8]}] {channel:<20} <branch/control>")
        continue
    if not blob:
        print(f"[{tid[:8]}] {channel:<20} <empty>")
        continue
    try:
        val = msgpack.unpackb(blob, raw=False, strict_map_key=False)
        if isinstance(val, str):
            text = val.replace("\n", " ")[:300]
        else:
            text = repr(val)[:400]
        print(f"[{tid[:8]}] cp={cid[:8]} {channel:<20} → {text}")
    except Exception as e:
        print(f"[{tid[:8]}] cp={cid[:8]} {channel:<20} → <decode error: {e}>")