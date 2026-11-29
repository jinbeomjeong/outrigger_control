"""Print the part of a decision_log line after a marker (to read the newest sentences only)."""
import sys

path, line_no, marker = sys.argv[1], int(sys.argv[2]), sys.argv[3]
with open(path, encoding="utf-8") as fh:
    for i, line in enumerate(fh, 1):
        if i == line_no:
            pos = line.find(marker)
            print(f"len {len(line)} marker_at {pos}")
            if pos >= 0:
                sys.stdout.reconfigure(encoding="utf-8")
                print(line[pos:])
            break
