import argparse
import sys

from src.settings import cfg
from src.database.connection import SessionFactory, bootstrap_db
from src.services.decision_service import RulingService
from src.scraping.scraper import LegalSiteScraper


def scrape_article(url: str):
    scraper = LegalSiteScraper(driver_path=cfg.driver_path)
    try:
        data = scraper.scrape_page(url)
        print(f"Title: {data.body_text[:100] if data.body_text else 'N/A'}...")
        print(f"Case ref: {data.case_ref}")
        print(f"Date: {data.ruling_date}")
        print(f"Magistrate: {data.magistrate}")
        print(f"Location: {data.location}")

        bootstrap_db()
        session = SessionFactory()
        try:
            svc = RulingService(session)
            rec = svc.add_ruling(data)
            print(f"Saved to DB with id={rec.id}")
        finally:
            session.close()
    finally:
        scraper.shutdown()


def scrape_list(url: str):
    scraper = LegalSiteScraper(driver_path=cfg.driver_path)
    try:
        links = scraper.list_links(url)
        print(f"Found {len(links)} links:")
        for link in links[:20]:
            print(f"  - {link['label']}: {link['url']}")
    finally:
        scraper.shutdown()


def main():
    parser = argparse.ArgumentParser(
        description="CLI scraper for sudact.ru (alternative version)"
    )
    subs = parser.add_subparsers(dest="command")

    ap = subs.add_parser("article", help="Scrape one article")
    ap.add_argument("url", help="Article URL")

    lp = subs.add_parser("links", help="List links from a page")
    lp.add_argument("url", help="Page URL")

    args = parser.parse_args()
    if args.command == "article":
        scrape_article(args.url)
    elif args.command == "links":
        scrape_list(args.url)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
