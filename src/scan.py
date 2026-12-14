"""Batch scanning tool (digital-forensics scenario): scans a file or folder, feeds each
line/file to the auto breaker, and produces a format + solution report.

Usage:
    python scan.py <path> [-o report.json] [--csv report.csv]
      <path> a file: scans each line as a separate input.
      <path> a folder: scans each file's content as a single input.
"""
import argparse
import csv
import json
import os
import sys

import breaker


def scan_one(label: str, data: str) -> dict:
    data = data.strip()
    if not data:
        return {"source": label, "status": "empty"}
    try:
        r = breaker.auto_break(data, aes_attack=True)
    except ValueError as e:
        return {"source": label, "status": "unrecognized", "note": str(e)}
    row = {"source": label, "layer": r.get("layer"),
           "type": r.get("name") or r.get("type_name") or r.get("type")}
    if r.get("layer") == "modern":
        s = r.get("attack", {})
        row["decodable"] = s.get("found", False)
        row["key"] = s.get("password", "")
        row["plaintext"] = s.get("plaintext", "") if s.get("found") else ""
    elif r.get("layer") == "format":
        row["decodable"] = r.get("decodable", False)
        row["key"] = ""
        row["plaintext"] = r.get("plaintext", "") if r.get("decodable") else ""
    else:
        row["decodable"] = True
        row["key"] = str(r.get("key", ""))
        row["plaintext"] = r.get("segmented") or r.get("plaintext", "")
    return row


def inputs(path: str):
    if os.path.isdir(path):
        for name in sorted(os.listdir(path)):
            full = os.path.join(path, name)
            if os.path.isfile(full):
                with open(full, encoding="utf-8", errors="replace") as f:
                    yield name, f.read()
    elif os.path.isfile(path):
        with open(path, encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, 1):
                if line.strip():
                    yield f"line {i}", line
    else:
        sys.exit(f"Not found: {path}")


def main():
    ap = argparse.ArgumentParser(description="Batch cipher/format scanning tool")
    ap.add_argument("path", help="file or folder to scan")
    ap.add_argument("-o", "--json", help="JSON report file")
    ap.add_argument("--csv", help="CSV report file")
    a = ap.parse_args()

    results = [scan_one(name, data) for name, data in inputs(a.path)]

    head = f"{'SOURCE':<14} {'LAYER':<8} {'TYPE':<22} PLAINTEXT"
    print(head); print("-" * len(head))
    for s in results:
        if s.get("status") == "empty":
            continue
        txt = (s.get("plaintext", "") or "").replace("\n", " ")[:46]
        print(f"{s['source']:<14} {s.get('layer', '-'):<8} {str(s.get('type', '-')):<22} {txt}")

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\nJSON report: {a.json}")
    if a.csv:
        fields = ["source", "layer", "type", "decodable", "key", "plaintext"]
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader(); w.writerows(results)
        print(f"CSV report: {a.csv}")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)) or ".")
    main()
