import argparse
import requests
import xml.etree.ElementTree as ET
from colorama import Fore, Style, init
from html import unescape
import textwrap

init(autoreset=True)

DEFAULT_RSS_URL = "https://rbrasher.com/index.xml"


def fetch_rss(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.content
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch RSS feed: {exc}")


def parse_rss(xml_bytes):
    try:
        root = ET.fromstring(xml_bytes)
        return root.findall(".//item")
    except ET.ParseError as exc:
        raise RuntimeError(f"Failed to parse RSS XML: {exc}")


def extract(element, tag):
    node = element.find(tag)
    if node is not None and node.text:
        return unescape(node.text.strip())
    return ""


def format_description(text, width=90):
    clean = text.replace("<![CDATA[", "").replace("]]>", "")
    clean = unescape(clean)
    return textwrap.fill(clean, width=width)


def display_item(title, link, description):
    print(Fore.RED + Style.BRIGHT + title)
    print(Fore.YELLOW + link)
    if description:
        print()
        print(format_description(description))
    print("\n" + "-" * 90 + "\n")


def build_arg_parser():
    parser = argparse.ArgumentParser(
        description="Simple terminal-based RSS reader."
    )
    parser.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_RSS_URL,
        help=f"RSS feed URL (default: {DEFAULT_RSS_URL})"
    )
    return parser


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    print(Fore.CYAN + f"Loading RSS feed from: {args.url}\n")

    xml_data = fetch_rss(args.url)
    items = parse_rss(xml_data)

    if not items:
        print("No items found.")
        return

    for item in items:
        title = extract(item, "title")
        link = extract(item, "link")
        description = extract(item, "description")
        display_item(title, link, description)


if __name__ == "__main__":
    main()
