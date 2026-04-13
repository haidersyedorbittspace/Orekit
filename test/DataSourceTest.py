"""Python translation of org.orekit.data.DataSourceTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JImplements, JOverride  # noqa: E402
from java.io import File, FileInputStream, InputStreamReader, BufferedReader  # noqa: E402
from java.nio.charset import StandardCharsets  # noqa: E402
from java.nio.file import Paths  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402

_STREAM_OPENER = DataSource.StreamOpener
_READER_OPENER = DataSource.ReaderOpener


@JImplements(_STREAM_OPENER)
class _StreamOpener:
    def __init__(self, factory):
        self._factory = factory

    @JOverride
    def openOnce(self):
        return self._factory()


@JImplements(_READER_OPENER)
class _ReaderOpener:
    def __init__(self, factory):
        self._factory = factory

    @JOverride
    def openOnce(self):
        return self._factory()


class DataSourceTest(unittest.TestCase):

    def test_null_stream(self):
        ds = DataSource("non-existent", _StreamOpener(lambda: None))
        self.assertEqual("non-existent", ds.getName())
        self.assertIsNone(ds.getOpener().openStreamOnce())
        self.assertIsNone(ds.getOpener().openReaderOnce())

    def test_null_reader(self):
        ds = DataSource("non-existent", _ReaderOpener(lambda: None))
        self.assertEqual("non-existent", ds.getName())
        self.assertIsNone(ds.getOpener().openStreamOnce())
        self.assertIsNone(ds.getOpener().openReaderOnce())

    def test_file_name(self):
        name_with_path = Paths.get("resources/regular-data/UTC-TAI.history")
        self.assertTrue(str(name_with_path).endswith("resources/regular-data/UTC-TAI.history"))
        ds = DataSource(str(name_with_path))
        self.assertEqual("UTC-TAI.history", ds.getName())
        self.assertTrue(ds.getOpener().rawDataIsBinary())
        with self._open_buffered_stream(ds) as br:
            self._check_history(br)

    def test_file(self):
        ds = DataSource(File("resources/regular-data/UTC-TAI.history"))
        self.assertTrue(ds.getName().endswith("UTC-TAI.history"))
        self.assertTrue(ds.getOpener().rawDataIsBinary())
        with self._open_buffered_stream(ds) as br:
            self._check_history(br)

    def test_direct_input_stream(self):
        ds = DataSource(
            "UTC-TAI.history",
            _StreamOpener(lambda: FileInputStream("resources/regular-data/UTC-TAI.history")),
        )
        self.assertEqual("UTC-TAI.history", ds.getName())
        self.assertTrue(ds.getOpener().rawDataIsBinary())
        with self._open_buffered_stream(ds) as br:
            self._check_history(br)

    def test_input_stream_to_reader(self):
        ds = DataSource(
            "UTC-TAI.history",
            _StreamOpener(lambda: FileInputStream("resources/regular-data/UTC-TAI.history")),
        )
        self.assertEqual("UTC-TAI.history", ds.getName())
        self.assertTrue(ds.getOpener().rawDataIsBinary())
        with BufferedReader(ds.getOpener().openReaderOnce()) as br:
            self._check_history(br)

    def test_direct_reader(self):
        ds = DataSource(
            "UTC-TAI.history",
            _ReaderOpener(
                lambda: InputStreamReader(
                    FileInputStream("resources/regular-data/UTC-TAI.history"),
                    StandardCharsets.UTF_8,
                )
            ),
        )
        self.assertEqual("UTC-TAI.history", ds.getName())
        self.assertFalse(ds.getOpener().rawDataIsBinary())
        with BufferedReader(ds.getOpener().openReaderOnce()) as br:
            self._check_history(br)

    def test_reader_to_input_stream(self):
        ds = DataSource(
            "UTC-TAI.history",
            _ReaderOpener(
                lambda: InputStreamReader(
                    FileInputStream("resources/regular-data/UTC-TAI.history"),
                    StandardCharsets.UTF_8,
                )
            ),
        )
        self.assertEqual("UTC-TAI.history", ds.getName())
        self.assertFalse(ds.getOpener().rawDataIsBinary())
        with self._open_buffered_stream(ds) as br:
            self._check_history(br)

    def _open_buffered_stream(self, ds):
        return BufferedReader(InputStreamReader(ds.getOpener().openStreamOnce(), StandardCharsets.UTF_8))

    def _check_history(self, br):
        self.assertEqual("", br.readLine())
        self.assertEqual(" ---------------", br.readLine())
        self.assertEqual(" UTC-TAI.history", br.readLine())
        self.assertEqual(" ---------------", br.readLine())
        self.assertEqual(" RELATIONSHIP BETWEEN TAI AND UTC", br.readLine())
        for _ in range(6, 48):
            br.readLine()
        self.assertEqual(" 2015  Jul   1 - 2017  Jan   1    36s", br.readLine())
        self.assertEqual(" 2017  Jan   1 -                  37s", br.readLine())
        self.assertEqual(" ----------------------------------------------------------------------", br.readLine())
        self.assertIsNone(br.readLine())


if __name__ == "__main__":
    unittest.main()
