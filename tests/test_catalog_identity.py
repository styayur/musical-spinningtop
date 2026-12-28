import unittest

from scripts.validate_catalog import check_titles


class SourceIdentityTest(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(id=f"en:{pid}", pageid=pid, year=year, wiki=f"{title} (musical)",
                 wiki_url=f"https://en.wikipedia.org/wiki/{title}_%28musical%29")
            for pid, year, title in [(48935709, 2014, "Grim"), (85059926, 2026, "GRIM")]
        ]
        self.articles = {r["id"]: {"intro_source": r["wiki_url"].replace("%28", "(").replace("%29", ")")}
                         for r in self.rows}

    def test_distinct_works_in_either_order(self):
        for rows in (self.rows, self.rows[::-1]):
            check_titles(rows, self.articles)

    def test_unconfirmed_collision(self):
        first, second = self.rows
        for key in ("id", "pageid", "wiki", "year", "wiki_url"):
            with self.subTest(key=key), self.assertRaises(SystemExit):
                check_titles([first, {**second, key: first[key]}], self.articles)
        with self.assertRaises(SystemExit):
            check_titles(self.rows, {})
        with self.assertRaises(SystemExit):
            check_titles(self.rows, dict.fromkeys(self.articles, self.articles[first["id"]]))

