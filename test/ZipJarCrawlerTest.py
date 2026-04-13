"""Python translation of org.orekit.data.ZipJarCrawlerTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JImplements, JOverride  # noqa: E402
from java.io import File  # noqa: E402
from java.util.regex import Pattern  # noqa: E402
from org.orekit.data import DataContext, DataLoader, ZipJarCrawler  # noqa: E402


@JImplements(DataLoader)
class _CountingLoader:
    def __init__(self):
        self.count = 0

    @JOverride
    def stillAcceptsData(self):
        return True

    @JOverride
    def loadData(self, input, name):
        self.count += 1
        assert "!/" in name


class ZipJarCrawlerTest(unittest.TestCase):

    def test_multi_zip_classpath(self):
        crawler = _CountingLoader()
        ZipJarCrawler(File("resources/zipped-data/multizip.zip")).feed(
            Pattern.compile(".*\\.txt$"),
            crawler,
            DataContext.getDefault().getDataProvidersManager(),
        )
        self.assertEqual(6, crawler.count)

    def test_multi_zip(self):
        crawler = _CountingLoader()
        ZipJarCrawler(File("resources/zipped-data/multizip.zip")).feed(
            Pattern.compile(".*\\.txt$"),
            crawler,
            DataContext.getDefault().getDataProvidersManager(),
        )
        self.assertEqual(6, crawler.count)


if __name__ == '__main__':
    unittest.main()
