"""Python translation of org.orekit.data.UnixCompressFilterTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JByte, JImplements, JOverride  # noqa: E402
from java.io import BufferedReader, ByteArrayInputStream, FileInputStream, IOException  # noqa: E402
from org.orekit.data import DataSource, UnixCompressFilter  # noqa: E402
from org.orekit.errors import OrekitException, OrekitIOException, OrekitMessages  # noqa: E402

_STREAM_OPENER = DataSource.StreamOpener


@JImplements(_STREAM_OPENER)
class _FileStreamOpener:
    def __init__(self, path):
        self._path = path

    @JOverride
    def openOnce(self):
        return FileInputStream(self._path)


@JImplements(_STREAM_OPENER)
class _ByteArrayStreamOpener:
    def __init__(self, array):
        self._array = array

    @JOverride
    def openOnce(self):
        return ByteArrayInputStream(self._array)


class UnixCompressFilterTest(unittest.TestCase):

    def test_wrong_header(self):
        with self.assertRaises(OrekitException) as ctx:
            self._try_read("wrong-header.Z", 0xFF, 0xFF)
        self.assertEqual(OrekitMessages.NOT_A_SUPPORTED_UNIX_COMPRESSED_FILE, ctx.exception.getSpecifier())
        self.assertEqual("wrong-header.Z", ctx.exception.getParts()[0])

    def test_premature_end(self):
        with self.assertRaises(IOException) as ctx:
            self._try_read("premature-end.Z", 0x1F, 0x9D, 0x90, 0x23)
        error = ctx.exception
        self.assertEqual(OrekitIOException.class_, error.getClass())
        self.assertEqual(OrekitMessages.UNEXPECTED_END_OF_FILE, error.getSpecifier())
        self.assertEqual("premature-end.Z", error.getParts()[0])

    def test_uninitialized_repetition(self):
        with self.assertRaises(IOException) as ctx:
            self._try_read("uninitialized-repetition.Z", 0x1F, 0x9D, 0x90, 0x01, 0x01, 0x00)
        error = ctx.exception
        self.assertEqual(OrekitIOException.class_, error.getClass())
        self.assertEqual(OrekitMessages.CORRUPTED_FILE, error.getSpecifier())
        self.assertEqual("uninitialized-repetition.Z", error.getParts()[0])

    def test_key_past_table(self):
        with self.assertRaises(IOException) as ctx:
            self._try_read("key-past-table-end.Z", 0x1F, 0x9D, 0x90, 0x31, 0x5C, 0xFF)
        error = ctx.exception
        self.assertEqual(OrekitIOException.class_, error.getClass())
        self.assertEqual(OrekitMessages.CORRUPTED_FILE, error.getSpecifier())
        self.assertEqual("key-past-table-end.Z", error.getParts()[0])

    def test_read_past_end(self):
        array = JArray(JByte)([0x1F, -0x63, -0x70, 0x0A, 0x00])
        filtered = UnixCompressFilter().filter(DataSource("empty-line.Z", _ByteArrayStreamOpener(array)))
        stream = filtered.getOpener().openStreamOnce()
        self.assertEqual(ord("\n"), stream.read())
        for _ in range(1000):
            self.assertEqual(-1, stream.read())

    def test_small_text(self):
        uncompressed = self._try_read("small-text.Z", 0x1F, 0x9D, 0x90, 0x4F, 0xE4, 0x94, 0x59, 0x93, 0x86, 0x0E)
        self.assertEqual(6, len(uncompressed))
        self.assertEqual(ord("O"), uncompressed[0])
        self.assertEqual(ord("r"), uncompressed[1])
        self.assertEqual(ord("e"), uncompressed[2])
        self.assertEqual(ord("k"), uncompressed[3])
        self.assertEqual(ord("i"), uncompressed[4])
        self.assertEqual(ord("t"), uncompressed[5])

    def test_repetition(self):
        uncompressed = self._try_read("repetition.Z", 0x1F, 0x9D, 0x90, 0x61, 0xC4, 0x04, 0x04)
        self.assertEqual([ord("a"), ord("b"), ord("a"), ord("b")], uncompressed)

    def test_special_case(self):
        uncompressed = self._try_read("special-case.Z", 0x1F, 0x9D, 0x90, 0x23, 0x60, 0x08, 0x04)
        self.assertEqual([ord("#"), ord("0"), ord("0"), ord("0")], uncompressed)

    def test_eop_file(self):
        name = "resources/compressed-data/eopc04_08.00.Z"
        filtered = UnixCompressFilter().filter(DataSource(name, _FileStreamOpener(name)))
        with BufferedReader(filtered.getOpener().openReaderOnce()) as br:
            lines = 0
            line = br.readLine()
            while line is not None:
                lines += 1
                line = br.readLine()
            self.assertEqual(380, lines)

    def _try_read(self, name, *bytes_):
        array = JArray(JByte)([b - 256 if b > 127 else b for b in bytes_])
        filtered = UnixCompressFilter().filter(DataSource(name, _ByteArrayStreamOpener(array)))
        stream = filtered.getOpener().openStreamOnce()
        output = []
        while True:
            should_work = stream.available() > 0
            value = stream.read()
            if value < 0:
                self.assertFalse(should_work)
                return output
            output.append(value)


if __name__ == "__main__":
    unittest.main()
