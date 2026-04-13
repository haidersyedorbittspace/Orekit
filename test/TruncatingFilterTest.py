"""Python translation of org.orekit.data.TruncatingFilterTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JImplements, JOverride  # noqa: E402
from java.io import BufferedReader, FileInputStream  # noqa: E402
from org.orekit.data import DataSource, TruncatingFilter  # noqa: E402

_STREAM_OPENER = DataSource.StreamOpener


@JImplements(_STREAM_OPENER)
class _FileStreamOpener:
    def __init__(self, path):
        self._path = path

    @JOverride
    def openOnce(self):
        return FileInputStream(self._path)


class TruncatingFilterTest(unittest.TestCase):

    def test_no_truncation(self):
        self._do_test_truncate("resources/regular-data/UTC-TAI.history", 10000, 50)

    def test_remove_all_lines(self):
        self._do_test_truncate("resources/regular-data/UTC-TAI.history", 0, 0)

    def test_after_n_lines(self):
        for n in range(1, 35):
            self._do_test_truncate("resources/regular-data/UTC-TAI.history", n, n)

    def _do_test_truncate(self, name, nb_lines, expected):
        raw = DataSource(name, _FileStreamOpener(name))
        filtered = TruncatingFilter(nb_lines).filter(raw)
        with BufferedReader(filtered.getOpener().openReaderOnce()) as br:
            lines = 0
            line = br.readLine()
            while line is not None:
                lines += 1
                line = br.readLine()
            self.assertEqual(expected, lines)


if __name__ == "__main__":
    unittest.main()
