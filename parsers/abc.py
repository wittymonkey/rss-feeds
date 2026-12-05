"""
ABC parser
"""

from datetime import datetime

from bs4 import BeautifulSoup

from base import BaseFeed


class Feed(BaseFeed):
    def __init__(self, name="abc", url=None):
        super().__init__(name=name)
        self.url = url

    def update(self):
        # Find missing feeds in ori and add them back (with new date)
        ori_titles = set([e["title"] for e in self.feed["entries"]])

        response = self.antibot_session.get(self.url, verify=True)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        articles = soup.find_all(name="article", attrs={"class": "v-a"})
        if not articles:
            raise Exception(f"{self.name}: ⚠️ No articles found, maybe you should update the parser.")
        for article in articles:
            e = article.find(name="h2", attrs={"class": "v-a-t"})
            date = article.find("time")
            if not e or not e.find("a") or not date or not date.get("datetime"):
                # Ignore non-article blocks (e.g. ads) with no title or date
                continue
            title = e.text.strip()
            link = e.find("a").get("href")
            link = self.bypass_paywall(link)
            desc = article.find(name="p", attrs={"class": "v-a-s-t"})
            desc = desc.text.strip() if desc else ""
            formatted_date = datetime.strptime(date["datetime"][:10], "%Y-%m-%d").strftime(
                "%a, %d %b %Y %H:%M:%S+00:00"
            )
            if title and title not in ori_titles and link:
                self.feed["entries"].append(
                    {
                        "title": title,
                        "link": link,
                        "published": formatted_date,
                        "description": desc,
                    }
                )


class SotoFeed(Feed):
    def __init__(self):
        super().__init__(
            name="soto-ivars-abc",
            url="https://www.abc.es/autor/juan-soto-ivars-7455/",
        )
