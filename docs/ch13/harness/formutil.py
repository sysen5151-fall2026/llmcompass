import re
from html.parser import HTMLParser


class Form(HTMLParser):
    """Collects what a browser would submit for the review form with every default left as shown."""
    def __init__(self):
        super().__init__(); self.fields, self.sel = {}, None
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "input" and a.get("name"):
            if a.get("type") == "checkbox":
                if "checked" in a: self.fields[a["name"]] = "on"
            else:
                self.fields[a["name"]] = a.get("value", "")
        elif tag == "select":
            self.sel = a.get("name"); self.first = True
        elif tag == "option" and self.sel:
            if self.first or "selected" in a:
                self.fields[self.sel] = a.get("value"); self.first = False
    def handle_endtag(self, tag):
        if tag == "select": self.sel = None


def defaults(page: str) -> dict:
    p = Form(); p.feed(page); return p.fields


def text_of(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<style.*?</style>", "", page)))


