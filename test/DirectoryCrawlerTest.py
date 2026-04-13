"""Python translation of org.orekit.data.DirectoryCrawlerTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JImplements, JOverride  # noqa: E402
from java.io import File, IOException  # noqa: E402
from java.text import ParseException  # noqa: E402
from java.util.regex import Pattern  # noqa: E402
from org.orekit.data import DataContext, DataLoader, DirectoryCrawler  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402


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


@JImplements(DataLoader)
class _IOExceptionLoader:
    @JOverride
    def stillAcceptsData(self):
        return True

    @JOverride
    def loadData(self, input, name):
        if name.endswith("UTC-TAI.history"):
            raise IOException("dummy error")


@JImplements(DataLoader)
class _ParseExceptionLoader:
    @JOverride
    def stillAcceptsData(self):
        return True

    @JOverride
    def loadData(self, input, name):
        if name.endswith("UTC-TAI.history"):
            raise ParseException("dummy error", 0)


class DirectoryCrawlerTest(unittest.TestCase):

    def test_no_directory(self):
        with self.assertRaises(OrekitException):
            existing = File("resources/regular-data")
            missing = File(existing.getParentFile(), "inexistant-directory")
            DirectoryCrawler(missing).feed(
                Pattern.compile(".*"),
                _CountingLoader(),
                DataContext.getDefault().getDataProvidersManager(),
            )

    def test_not_a_directory(self):
        with self.assertRaises(OrekitException):
            DirectoryCrawler(File("resources/regular-data/UTC-TAI.history")).feed(
                Pattern.compile(".*"),
                _CountingLoader(),
                DataContext.getDefault().getDataProvidersManager(),
            )

    def test_nominal(self):
        crawler = _CountingLoader()
        DirectoryCrawler(File("resources/regular-data")).feed(
            Pattern.compile(".*"),
            crawler,
            DataContext.getDefault().getDataProvidersManager(),
        )
        self.assertGreater(crawler.count, 0)

    def test_compressed(self):
        crawler = _CountingLoader()
        DirectoryCrawler(File("resources/compressed-data")).feed(
            Pattern.compile(".*"),
            crawler,
            DataContext.getDefault().getDataProvidersManager(),
        )
        self.assertGreater(crawler.count, 0)

    def test_multi_zip_classpath(self):
        crawler = _CountingLoader()
        DirectoryCrawler(File("resources/zipped-data")).feed(
            Pattern.compile(".*\\.txt$"),
            crawler,
            DataContext.getDefault().getDataProvidersManager(),
        )
        self.assertEqual(7, crawler.count)

    def test_io_exception(self):
        with self.assertRaises(OrekitException) as ctx:
            DirectoryCrawler(File("resources/regular-data")).feed(
                Pattern.compile(".*"),
                _IOExceptionLoader(),
                DataContext.getDefault().getDataProvidersManager(),
            )
        self.assertIsNotNone(ctx.exception.getCause())
        self.assertEqual(IOException.class_, ctx.exception.getCause().getClass())
        self.assertEqual("dummy error", ctx.exception.getMessage())

    def test_parse_exception(self):
        with self.assertRaises(OrekitException) as ctx:
            DirectoryCrawler(File("resources/regular-data")).feed(
                Pattern.compile(".*"),
                _ParseExceptionLoader(),
                DataContext.getDefault().getDataProvidersManager(),
            )
        self.assertIsNotNone(ctx.exception.getCause())
        self.assertEqual(ParseException.class_, ctx.exception.getCause().getClass())
        self.assertEqual("dummy error", ctx.exception.getMessage())


if __name__ == "__main__":
    unittest.main()
