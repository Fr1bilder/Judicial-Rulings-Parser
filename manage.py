import argparse
import sys
import os

from src.settings import cfg
from src.database.connection import SessionFactory, bootstrap_db
from src.services.decision_service import RulingService


def ingest(args):
    bootstrap_db()
    session = SessionFactory()
    try:
        svc = RulingService(session)
        target = args.folder or cfg.rulings_dir
        if not os.path.isdir(target):
            print(f"Error: Folder not found: {target}")
            sys.exit(1)
        outcomes, stats = svc.ingest_folder(target)
        print(f"Total files: {stats.total_count}")
        print(f"Parsed OK: {stats.parsed_ok}")
        print(f"Stored: {stats.stored_count}")
        if stats.issues:
            print(f"Issues ({len(stats.issues)}):")
            for err in stats.issues:
                print(f"  - {err}")
        print("\nResults:")
        for o in outcomes:
            status = "OK" if o.ok else "FAIL"
            print(f"  [{status}] {o.filename}")
    finally:
        session.close()


def show(args):
    bootstrap_db()
    session = SessionFactory()
    try:
        svc = RulingService(session)
        records = svc.list_rulings(offset=0, max_results=args.limit)
        print(f"Rulings in database ({len(records)}):")
        for r in records:
            print(
                f"  [{r.id}] {r.case_ref or 'N/A'} | "
                f"{r.ruling_date or 'N/A'} | {r.magistrate or 'N/A'}"
            )
    finally:
        session.close()


def search(args):
    bootstrap_db()
    session = SessionFactory()
    try:
        svc = RulingService(session)
        results = svc.lookup_by_keyword(args.keyword)
        print(f"Found {len(results)} result(s) for '{args.keyword}':")
        for r in results:
            print(
                f"  [{r.id}] {r.case_ref or 'N/A'} | "
                f"{r.ruling_date or 'N/A'} | {r.magistrate or 'N/A'}"
            )
    finally:
        session.close()


def stats():
    bootstrap_db()
    session = SessionFactory()
    try:
        svc = RulingService(session)
        total = svc.count_rulings()
        print(f"Total rulings in database: {total}")
    finally:
        session.close()


def main():
    parser = argparse.ArgumentParser(
        description="Judicial Rulings Parser - Management CLI"
    )
    subs = parser.add_subparsers(dest="command")

    p_ingest = subs.add_parser("ingest", help="Parse .txt files into DB")
    p_ingest.add_argument(
        "-f", "--folder", default=None,
        help=f"Folder with .txt files (default: {cfg.rulings_dir})",
    )

    p_show = subs.add_parser("show", help="List stored rulings")
    p_show.add_argument(
        "-l", "--limit", type=int, default=50,
        help="Max records to display",
    )

    p_search = subs.add_parser("search", help="Search rulings by keyword")
    p_search.add_argument("keyword", help="Keyword to search in text")

    subs.add_parser("stats", help="Show DB statistics")

    args = parser.parse_args()
    if args.command == "ingest":
        ingest(args)
    elif args.command == "show":
        show(args)
    elif args.command == "search":
        search(args)
    elif args.command == "stats":
        stats()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
