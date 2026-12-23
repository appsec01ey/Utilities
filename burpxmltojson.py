import argparse
import base64
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def read_message(item, field):
    node = item.find(field)
    if node is None or not node.text:
        return ""

    data = node.text
    if node.get("base64", "").lower() == "true":
        raw = base64.b64decode(data)
    else:
        raw = data.encode("utf-8", errors="replace")

    return raw.decode("utf-8", errors="replace")


def value(item, name, default=None):
    node = item.find(name)
    return node.text.strip() if node is not None and node.text else default


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_xml")
    parser.add_argument("output_jsonl")
    args = parser.parse_args()

    root = ET.parse(args.input_xml).getroot()

    with Path(args.output_jsonl).open("w", encoding="utf-8") as output:
        for index, item in enumerate(root.findall(".//item"), start=1):
            record = {
                "id": index,
                "time": value(item, "time"),
                "tool": value(item, "tool"),
                "host": value(item, "host"),
                "port": value(item, "port"),
                "protocol": value(item, "protocol"),
                "method": value(item, "method"),
                "url": value(item, "url"),
                "path": value(item, "path"),
                "status": value(item, "status"),
                "mime_type": value(item, "mimetype"),
                "response_length": value(item, "responselength"),
                "request": read_message(item, "request"),
                "response": read_message(item, "response"),
                "comment": value(item, "comment")
            }

            output.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )


if __name__ == "__main__":
    main()