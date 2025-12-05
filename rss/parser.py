"""
parser.py

Pure logic for turning RSS XML into structured Python objects.
Designed for easy testing and extensibility.
"""

from dataclasses import dataclass
from html import unescape
import xml.etree.ElementTree as ET


@dataclass
class RSSItem:
    title: str
    link: str
    description: str


def parse_rss(xml_text: str) -> list[RSSItem]:
    """
    Parse an RSS feed XML string into a list of RSSItem objects.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise RuntimeError(f"Failed to parse RSS XML: {exc}") from exc

    items = []

    for element in root.findall(".//item"):
        title = extract_text(element, "title")
        link = extract_text(element, "link")
        description = extract_description(element)

        items.append(RSSItem(title=title, link=link, description=description))

    return items


def extract_text(element: ET.Element, tag: str) -> str:
    """
    Extracts and unescapes the text of a direct child element, if present.
    Returns an empty string if the tag is missing or empty.
    """
    node = element.find(tag)
    if node is not None and node.text:
        return unescape(node.text.strip())
    return ""


def extract_description(element: ET.Element) -> str:
    """
    RSS feeds often put description text either in:
      - <description> (escaped HTML)
      - <content:encoded> (CDATA-wrapped HTML)

    This function tries <content:encoded> first, falling back to <description>.
    """
    # Look for content:encoded (namespaced)
    encoded = element.find("{http://purl.org/rss/1.0/modules/content/}encoded")
    if encoded is not None and encoded.text:
        return clean_cdata(encoded.text)

    # Fall back to <description>
    desc = element.find("description")
    if desc is not None and desc.text:
        return clean_cdata(desc.text)

    return ""


def clean_cdata(raw: str) -> str:
    """
    Remove CDATA markers if present and unescape HTML entities.
    This function does *not* perform line wrapping—that is a UI concern.
    """
    text = raw.strip()
    text = text.replace("<![CDATA[", "").replace("]]>", "")
    return unescape(text)
