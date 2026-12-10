#!/usr/bin/env python3
"""Unit tests for the compiler caches of `compilePattern`.

No Pixelblaze required: a small page with a v4 style compiler block stands in for the webUI. The home directory
is a temporary one, so the file cache of the person who runs the tests is not touched.

    python3 -m pytest pixelblaze/test_compile.py
"""

import gzip

import pytest

from pixelblaze.pixelblaze import Pixelblaze

SOURCE = "export function render(index) {}"


class Device(Pixelblaze):
    """Serves a page whose compiler returns the length of the source and `mark`, and counts the downloads."""

    def __init__(self, version, mark=1):  # no connection
        self.latestVersion = version
        self.mark = mark
        self.downloads = 0

    def compiler(self):
        # The real compilers have characters that not every encoding has.
        return "/* ￿ */ window.compile = function (src) { return { program: { bytes: [src.length, %s] } }; };" % self.mark

    def getFile(self, fileName):
        assert fileName == "/index.html.gz"
        self.downloads += 1
        return gzip.compress(f'<html><script>var other = 1;</script><script id="compiler">{self.compiler()}</script></html>'.encode())


@pytest.fixture(autouse=True)
def home(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    return tmp_path


def cacheFiles(home):
    return list(home.rglob("*.js"))


# --- the compiler in memory

def test_an_object_downloads_the_compiler_once():
    pb = Device("4.0")
    assert pb.compilePattern(SOURCE) == bytes([len(SOURCE), 1])
    assert pb.compilePattern("") == bytes([0, 1])
    assert pb.downloads == 1


def test_a_new_firmware_version_downloads_the_compiler_again():
    pb = Device("4.0")
    pb.compilePattern(SOURCE)
    pb.latestVersion, pb.mark = "4.1", 2
    assert pb.compilePattern(SOURCE) == bytes([len(SOURCE), 2])
    assert pb.downloads == 2


def test_a_compiler_that_does_not_load_is_not_kept(home):
    pb = Device("4.0", mark="] syntax error")
    with pytest.raises(Exception):
        pb.compilePattern(SOURCE, allow_cache=True)
    assert pb.latestCompiler == (None, None)
    assert cacheFiles(home) == []


# --- the file cache

def test_without_the_file_cache_each_object_downloads_and_no_file_is_written(home):
    for _ in range(2):
        pb = Device("4.0")
        pb.compilePattern(SOURCE)
        assert pb.downloads == 1
    assert cacheFiles(home) == []


def test_the_file_cache_serves_another_object(home):
    Device("4.0").compilePattern(SOURCE, allow_cache=True)
    pb = Device("4.0", mark=2)
    assert pb.compilePattern(SOURCE, allow_cache=True) == bytes([len(SOURCE), 1])  # the compiler of the first object
    assert pb.compilePattern(SOURCE) == bytes([len(SOURCE), 1])  # and it is now in memory
    assert pb.downloads == 0
    assert [file.name for file in cacheFiles(home)] == ["4.0.compiler.js"]


def test_the_file_cache_is_not_read_unless_it_is_allowed(home):
    Device("4.0").compilePattern(SOURCE, allow_cache=True)
    assert len(cacheFiles(home)) == 1
    pb = Device("4.0", mark=2)
    assert pb.compilePattern(SOURCE) == bytes([len(SOURCE), 2])
    assert pb.downloads == 1


def test_the_file_is_written_when_the_compiler_is_already_in_memory(home):
    pb = Device("4.0")
    pb.compilePattern(SOURCE)
    assert cacheFiles(home) == []
    pb.compilePattern(SOURCE, allow_cache=True)
    assert len(cacheFiles(home)) == 1
    assert pb.downloads == 1


def test_the_file_cache_holds_the_compiler_and_nothing_of_this_library(home):
    pb = Device("4.0")
    pb.compilePattern(SOURCE, allow_cache=True)
    assert cacheFiles(home)[0].read_text(encoding="utf-8").strip() == pb.compiler()


def test_an_empty_cache_file_is_downloaded_again_and_replaced(home):
    Device("4.0").compilePattern(SOURCE, allow_cache=True)
    cacheFiles(home)[0].write_text("")
    pb = Device("4.0", mark=2)
    assert pb.compilePattern(SOURCE, allow_cache=True) == bytes([len(SOURCE), 2])
    assert pb.downloads == 1
    assert cacheFiles(home)[0].read_text(encoding="utf-8").strip() == pb.compiler()


@pytest.mark.parametrize("version", ["4.0/../../outside", "4.0\\..\\outside", "4.0 x"])
def test_a_version_that_is_not_safe_as_a_file_name_gets_no_cache_file(home, version):
    pb = Device(version)
    assert pb.compilePattern(SOURCE, allow_cache=True) == bytes([len(SOURCE), 1])
    assert cacheFiles(home) == []
