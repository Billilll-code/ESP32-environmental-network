"""Set the room name the dashboard shows for a node.

Usage:
    python set_room.py                 # list nodes and their rooms
    python set_room.py node1 Kitchen   # rename node1's room
    python set_room.py --remove node3  # delete a node and all its readings

Room names live in the database, not the firmware, so moving a node to another
room needs no reflashing. Past readings keep their node ID, so they move with
the new name.
"""

import argparse

import envnet_db


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("node_id", nargs="?")
    parser.add_argument("room", nargs="?")
    parser.add_argument("--remove", metavar="NODE_ID", help="delete this node and all its readings")
    parser.add_argument("--db", help="database file (default: see envnet_db.py)")
    args = parser.parse_args()

    conn = envnet_db.connect(args.db)
    if args.remove:
        for table in ("telemetry", "motion_events", "status_events", "nodes"):
            conn.execute(f"DELETE FROM {table} WHERE node_id = ?", (args.remove,))
        conn.commit()
        print(f"Removed {args.remove}")
    elif args.node_id and args.room:
        conn.execute(
            "INSERT INTO nodes (node_id, room) VALUES (?, ?) "
            "ON CONFLICT(node_id) DO UPDATE SET room = excluded.room",
            (args.node_id, args.room),
        )
        conn.commit()
    elif args.node_id:
        parser.error("give both a node ID and a room name")

    for row in conn.execute("SELECT node_id, room FROM nodes ORDER BY node_id"):
        print(f"{row['node_id']:<8} {row['room']}")
    conn.close()


if __name__ == "__main__":
    main()
