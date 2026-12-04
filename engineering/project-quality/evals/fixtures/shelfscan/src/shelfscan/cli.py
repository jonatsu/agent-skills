import argparse
import csv
import sqlite3
import sys
from pathlib import Path

import requests

from shelfscan.isbn import normalize

DB = Path.home() / ".shelfscan.db"


def connect():
    db = sqlite3.connect(DB)
    db.execute("create table if not exists books (isbn text primary key, title text, authors text, year text)")
    return db


def lookup(isbn):
    r = requests.get(f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}", timeout=10)
    items = r.json().get("items")
    if not items:
        return None
    info = items[0]["volumeInfo"]
    return info.get("title", "?"), ", ".join(info.get("authors", [])), info.get("publishedDate", "")[:4]


def main(argv=None):
    p = argparse.ArgumentParser(prog="shelf")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("isbn")
    sub.add_parser("list")
    e = sub.add_parser("export")
    e.add_argument("--format", default="csv")
    args = p.parse_args(argv)

    db = connect()
    if args.cmd == "add":
        try:
            isbn = normalize(args.isbn)
        except ValueError as err:
            print(err)
            return 0
        found = lookup(isbn)
        if found is None:
            print("no record found")
            return 0
        db.execute("insert or replace into books values (?, ?, ?, ?)", (isbn, *found))
        db.commit()
        print(f"added {found[0]}")
    elif args.cmd == "list":
        for row in db.execute("select title, authors, year from books order by title"):
            print(" | ".join(row))
    elif args.cmd == "export":
        if args.format == "csv":
            w = csv.writer(sys.stdout)
            w.writerow(["isbn", "title", "authors", "year"])
            w.writerows(db.execute("select * from books"))
        else:
            print(f"unknown format {args.format}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
