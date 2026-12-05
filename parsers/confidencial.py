"""
This parses El Confidencial authors, and adds date
"""

import re

import arrow
from bs4 import BeautifulSoup

from base import BaseFeed


class Feed(BaseFeed):
    def __init__(self, name="confidencial", url=None):
        super().__init__(name=name)
        self.url = url

    def update(self):
        # Find missing feeds in ori and add them back (with new date)
        ori_titles = set([e["title"] for e in self.feed["entries"]])

        response = self.session.get(self.url, verify=True)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Article blocks have several layouts (opening, bigPhoto, smallPhoto...),
        # all sharing the "<layout>__titleLink" / "<layout>__leadin" class suffixes
        articles = soup.find_all(name="article")
        if not articles:
            raise Exception(f"{self.name}: ⚠️ No articles found, maybe you should update the parser.")
        for article in articles:
            e = article.find(
                name="a", attrs={"class": re.compile(r"__titleLink$")}, href=True
            )
            title_tag = article.find(attrs={"class": re.compile(r"__title$")})
            if not e or not title_tag:
                continue
            title = title_tag.text.strip()
            date = re.search(r"\d{4}-\d{2}-\d{2}", e["href"])
            if title and date and title not in ori_titles:
                desc = article.find(attrs={"class": re.compile(r"__leadin$")})
                self.feed["entries"].append(
                    {
                        "title": title,
                        "link": e["href"],
                        "published": arrow.get(date.group()).strftime(
                            "%a, %d %b %Y %H:%M:%S+00:00"
                        ),
                        "description": desc.text.strip() if desc else "",
                    }
                )


class BarnesFeed(Feed):
    def __init__(self):
        super().__init__(
            name="hector-g-barnes-confidencial",
            url="https://www.elconfidencial.com/autores/hector-g-barnes-120/",
        )
