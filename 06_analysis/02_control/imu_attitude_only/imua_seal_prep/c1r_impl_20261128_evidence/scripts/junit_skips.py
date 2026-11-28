"""List skipped test cases of a junit xml grouped by file, with the skip messages."""
import collections
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
by_file = collections.Counter()
msgs = collections.Counter()
total = collections.Counter()
for tc in root.iter("testcase"):
    cls = tc.get("classname", "")
    total["all"] += 1
    sk = tc.find("skipped")
    if sk is not None:
        by_file[cls.rsplit(".", 1)[0] if cls.count(".") > 2 else cls] += 1
        msgs[(sk.get("message") or "")[:140]] += 1
    if tc.find("failure") is not None or tc.find("error") is not None:
        total["fail"] += 1
print(dict(total))
for k, v in sorted(by_file.items()):
    print(v, k)
for k, v in msgs.most_common():
    print(v, k)
