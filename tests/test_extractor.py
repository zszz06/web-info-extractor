from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import PageInfo, WebExtractor, main, parse_html

URL = "https://example.com/"


def test_title_and_order():
    html = """
    <title> Example Page </title>
    <a href="/docs">Documentation</a>
    <a href="https://example.com/about">About</a>
    <a href="/docs">Documentation</a>
    <a href="https://example.com/docs">Same absolute URL</a>
    """
    page = parse_html(html, URL)
    assert page.title == "Example Page"
    assert page.links == [URL + "docs", URL + "about"]
    assert page.count == 2


def test_no_title():
    assert parse_html('<a href="//other.org/x">X</a>', URL) == PageInfo(
        "", ["https://other.org/x"]
    )


@pytest.mark.parametrize(
    "href",
    [
        "",
        "  ",
        "#top",
        "mailto:a@b.com",
        "javascript:void(0)",
        "ftp://a",
        "https://[bad",
        "https://bad host/",
        "https://host:abc/",
    ],
)
def test_no_valid_links(href):
    page = parse_html(f'<title>A</title><a></a><a href="{href}">x</a>', URL)
    assert page == PageInfo("A", [])
    assert page.count == 0


@pytest.fixture
def get(monkeypatch):
    response = requests.Response()
    response.status_code = 200
    response.url = URL + "new/"
    response._content = b'<title>Demo</title><a href="info">Info</a>'
    fake = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", fake)
    return fake


def test_redirect_and_timeout(get):
    page = WebExtractor(timeout=3).extract(URL)
    get.assert_called_once_with(URL, timeout=3)
    assert page.links == [URL + "new/info"]


def test_http_failure(get):
    get.return_value.status_code = 503
    with pytest.raises(requests.HTTPError, match="503"):
        WebExtractor().extract(URL)


def test_cli(get, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["web-info-extractor", URL])
    assert main() == 0
    assert capsys.readouterr().out == f"Title: Demo\nLinks: 1\n- {URL}new/info\n"


def test_timeout(get, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["web-info-extractor", URL])
    get.side_effect = requests.Timeout("timed out")
    assert main() == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "timed out" in captured.err
