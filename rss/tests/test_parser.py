from .. import parser


class TestBasicParser:
    """
    Tests for parsing the simplest RSS sample (sample_basic.xml).
    These verify foundational parser behavior without CDATA,
    namespaces, or HTML entities.
    """

    def test_item_count(self, xml_basic):
        """The feed should contain exactly two items."""
        items = parser.parse_rss(xml_basic)
        assert len(items) == 2

    def test_first_item(self, xml_basic):
        """Verify fields of the first <item> element."""
        items = parser.parse_rss(xml_basic)
        item = items[0]

        assert item.title == "First Post"
        assert item.link == "https://example.com/first"
        assert item.description == ("This is the first entry in the example feed.")

    def test_second_item(self, xml_basic):
        """Verify fields of the second <item> element."""
        items = parser.parse_rss(xml_basic)
        item = items[1]

        assert item.title == "Second Post"
        assert item.link == "https://example.com/second"
        assert item.description == ("Another entry, testing multi-item parsing.")


class TestCdataParser:
    """
    Tests for parsing the CDATA/HTML-containing sample RSS feed
    (sample_with_cdata.xml).
    These tests focus on CDATA stripping, unescaping of HTML
    entities, and whitespace cleanup.
    """

    def test_item_count(self, xml_cdata):
        """The CDATA sample feed should contain exactly two items."""
        items = parser.parse_rss(xml_cdata)
        assert len(items) == 2

    def test_first_item_title(self, xml_cdata):
        items = parser.parse_rss(xml_cdata)
        item = items[0]

        # CDATA should be removed
        assert item.title == "Post 1 with CDATA"

    def test_first_item_description(self, xml_cdata):
        """
        The first item uses CDATA-wrapped <content:encoded> HTML.
        The parser should extract the full HTML content, unescape entities,
        remove CDATA markers, and preserve markup.
        """
        items = parser.parse_rss(xml_cdata)
        item = items[0]

        description = item.description

        # CDATA removed
        assert "<![CDATA[" not in description
        assert "]]>" not in description

        # Should begin with full HTML content (not the summary)
        assert description.startswith("<p>This is the full HTML content of Post 1.</p>")

        # Should contain bold markup from the full content
        assert "<b>bold</b>" in description

        # Should unescape &nbsp;
        assert "\u00a0" in description
        assert "&nbsp;" not in description

    def test_second_item_entities(self, xml_cdata):
        """
        The second item uses escaped HTML in <description> but full HTML in
        <content:encoded>. The parser should prefer <content:encoded>.
        HTML entities inside CDATA should be unescaped.
        """
        items = parser.parse_rss(xml_cdata)
        item = items[1]

        desc = item.description

        # Must begin with full HTML content, not the escaped summary
        assert desc.startswith("<p>This is the full HTML content of Post 2.</p>")

        # &nbsp; unescaped to U+00A0
        assert "\u00a0" in desc
        assert "&nbsp;" not in desc

        # HTML should be preserved
        assert "<i>italic text</i>" in desc

        # No CDATA markers
        assert "<![CDATA[" not in desc
        assert "]]>" not in desc


class TestRealFeedParser:
    """
    Regression tests for the real rbrasher.com RSS feed.
    These tests verify:
      - the feed parses without error,
      - expected item count,
      - correct extraction of titles, links, and descriptions,
      - CDATA removal and HTML unescaping,
      - correct precedence of <content:encoded> over <description>.
    """

    def test_parse_success_and_count(self, xml_rbrasher):
        """The feed should parse successfully and contain multiple items."""
        items = parser.parse_rss(xml_rbrasher)

        # Real feed has many items; ensure it's at least plausible.
        assert len(items) >= 5  # conservative lower bound

        # Optional: ensure order is preserved
        first = items[0]
        assert first.title == "Inducted"

    def test_first_item_content_encoded_precedence(self, xml_rbrasher):
        """
        In the real feed, <content:encoded> contains the full HTML.
        This should be preferred over the shorter <description>.
        """
        items = parser.parse_rss(xml_rbrasher)
        item = items[0]  # "Inducted"

        desc = item.description

        # Must NOT contain CDATA markers
        assert "<![CDATA[" not in desc
        assert "]]>" not in desc

        # Must contain HTML from content:encoded
        assert "<p>" in desc
        assert "<img" in desc  # first post includes an image

        # The shorter <description> version begins with <p><img> wrapped in escapes
        # Ensure unescaping occurred.
        assert "&lt;" not in desc

    def test_random_middle_item(self, xml_rbrasher):
        """
        Select a representative item from the middle of the feed and validate
        that parsing extracts main fields correctly.
        """
        items = parser.parse_rss(xml_rbrasher)

        # Example: The item "Who is R. Brasher" appears in the feed.
        titles = [item.title for item in items]
        assert "Who is R. Brasher" in titles

        index = titles.index("Who is R. Brasher")
        item = items[index]

        assert item.link == "/blog/who-is-rbrasher/"
        assert item.description.startswith("<h3")

    def test_last_item_hello_world(self, xml_rbrasher):
        """
        Verify correct parsing of the final item in the feed ("Hello, World!").
        """
        items = parser.parse_rss(xml_rbrasher)
        last = items[-1]

        assert last.title == "Hello, World!"
        assert last.link == "/coding/hello-world/"

        desc = last.description

        # CDATA removed, HTML preserved
        assert desc.startswith("<h3")
        assert "<pre" in desc  # code block in the HTML
        assert "&lt;" not in desc  # HTML entities must be unescaped
