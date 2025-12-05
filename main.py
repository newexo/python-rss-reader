import argparse
import requests
from colorama import Fore, Style, init

from rss import parser

init(autoreset=True)


DEFAULT_RSS_URL = "https://rbrasher.com/index.xml"


def fetch_rss(url: str) -> str:
    """
    Fetch plain RSS XML text from the given URL.
    Returning text rather than bytes simplifies parsing and testing.
    """
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch RSS feed: {exc}") from exc


def display_item(item, *, width: int = 90):
    """
    Print an RSS item to the terminal using color formatting.
    """
    print(Fore.RED + Style.BRIGHT + item.title)
    print(Fore.YELLOW + item.link)

    if item.description:
        print()
        # Let Python’s standard wrapper handle line length and spacing
        from textwrap import fill

        print(fill(item.description, width=width))

    print("\n" + "-" * width + "\n")


def build_arg_parser():
    ap = argparse.ArgumentParser(description="Simple terminal-based RSS reader.")
    ap.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_RSS_URL,
        help=f"RSS feed URL (default: {DEFAULT_RSS_URL})",
    )
    return ap


def main():
    args = build_arg_parser().parse_args()

    print(Fore.CYAN + f"Loading RSS feed from: {args.url}\n")

    xml_text = fetch_rss(args.url)
    items = parser.parse_rss(xml_text)

    if not items:
        print("No items found.")
        return

    for item in items:
        display_item(item)


if __name__ == "__main__":
    main()
