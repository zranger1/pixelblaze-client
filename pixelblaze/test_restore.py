#!/usr/bin/env python3
"""Unit tests for restoring a Pixelblaze Binary Backup with `PBB.toPixelblaze`.

No Pixelblaze required. The restore has to leave the Pixelblaze unchanged when it cannot finish, and firmware
before 3.70 is soft-bricked by a playlist that names a pattern it cannot load.

    python3 -m pytest pixelblaze/test_restore.py
"""

import json

import pytest

from pixelblaze.pixelblaze import Pixelblaze, PBB, PBP

PLAYLIST = "/l/_defaultplaylist_"
PATTERN = "p" * 17  # a pattern ID has 17 characters


class Device(Pixelblaze):
    """Records the changes a restore makes instead of making them."""

    def __init__(self, version, files=(), compiles=True):  # no connection
        self.latestVersion = version
        self.files = list(files)
        self.compiles = compiles
        self.calls = []
        self.fileCacheAllowed = []

    def getFileList(self, fileTypes=None):
        return list(self.files)

    def compilePattern(self, patternCode, allow_cache=False):
        self.fileCacheAllowed.append(allow_cache)
        if not self.compiles: raise ValueError("Compilation error: test")
        return b"compiled"

    def deleteFile(self, fileName):    self.calls.append(("delete", fileName))
    def putFile(self, fileName, data): self.calls.append(("put", fileName))
    def reboot(self):                  self.calls.append(("reboot",))


def patternFile(version):
    return PBP.fromComponents(PATTERN, name="test", previewImage=b"", byteCode=b"old", sourceCode="", version=version).binaryData


def backup(files):
    pbb = PBB("test", json.dumps({"files": {}}))
    for fileName, contents in files.items():
        pbb.putFile(fileName, contents)
    return pbb


def playlist(*patternIds):
    return json.dumps({"items": [{"id": patternId, "ms": 30000} for patternId in patternIds]}).encode()


def test_a_pattern_of_the_other_format_is_recompiled_and_moved():
    pb = Device("3.71")
    backup({f"/x/{PATTERN}": patternFile(3), f"/x/{PATTERN}.c": b"{}", "/config.json": b"{}"}).toPixelblaze(pb)
    assert ("put", f"/p/{PATTERN}") in pb.calls
    assert ("put", f"/p/{PATTERN}.c") in pb.calls
    assert pb.calls[-1] == ("reboot",)
    assert pb.fileCacheAllowed == [False]  # the compiler file cache is for the caller to allow


def test_a_pattern_that_does_not_convert_stops_the_restore_before_any_change():
    pb = Device("3.71", files=["/p/old"], compiles=False)
    with pytest.raises(ValueError, match=f"/x/{PATTERN}"):
        backup({f"/x/{PATTERN}": patternFile(3), "/config.json": b"{}"}).toPixelblaze(pb)
    assert pb.calls == []


def test_a_file_in_a_pattern_directory_with_no_pattern_id_is_not_a_pattern():
    pbb = backup({"/p/tmp": b"partial", f"/p/{PATTERN}": patternFile(2), f"/p/{PATTERN}.c": b"{}"})
    assert pbb.getFileList(PBB.fileTypes.filePattern) == [f"/p/{PATTERN}"]
    assert pbb.getFileList(PBB.fileTypes.filePatternSetting) == [f"/p/{PATTERN}.c"]
    assert pbb.getFileList(PBB.fileTypes.fileOther) == ["/p/tmp"]


def test_a_backup_with_an_unfinished_save_can_be_exploded(tmp_path):
    backup({"/p/tmp": b"partial", "/favicon.ico": b"icon"}).toFile(tmp_path / "test.pbb", explode=True)
    assert (tmp_path / "test" / "p" / "tmp").read_bytes() == b"partial"
    assert (tmp_path / "test" / "favicon.ico").read_bytes() == b"icon"


def test_pattern_settings_with_no_pattern_are_exploded_under_the_pattern_id(tmp_path):
    backup({f"/p/{PATTERN}.c": b"{}"}).toFile(tmp_path / "test.pbb", explode=True)
    assert (tmp_path / "test" / "Patterns" / f"{PATTERN}.json").read_bytes() == b"{}"


@pytest.mark.parametrize("fileName", ["/../outside.txt", "/p/../../outside.txt", "//outside.txt"])
def test_a_file_name_that_leads_out_of_the_directory_is_not_exploded(tmp_path, fileName):
    (tmp_path / "inner").mkdir()
    with pytest.raises(ValueError, match="not safe"):
        backup({fileName: b"data"}).toFile(tmp_path / "inner" / "test.pbb", explode=True)
    assert not (tmp_path / "outside.txt").exists() and not (tmp_path / "inner" / "outside.txt").exists()


def test_an_unfinished_save_in_the_backup_is_not_converted():
    pb = Device("4.0", compiles=False)
    backup({"/p/tmp": b"partial"}).toPixelblaze(pb)
    assert ("put", "/p/tmp") in pb.calls


@pytest.mark.parametrize("version", ["2.29", "3.69"])
def test_before_3_70_a_playlist_entry_with_no_pattern_stops_the_restore(version):
    pb = Device(version, files=["/p/old"])
    with pytest.raises(ValueError, match="gone"):
        backup({f"/p/{PATTERN}": patternFile(2), PLAYLIST: playlist(PATTERN, "gone")}).toPixelblaze(pb)
    assert pb.calls == []


@pytest.mark.parametrize("version", ["3.70", "4.0"])
def test_from_3_70_a_playlist_entry_with_no_pattern_is_restored(version):
    pb = Device(version)
    backup({f"/p/{PATTERN}": patternFile(2), PLAYLIST: playlist(PATTERN, "gone")}).toPixelblaze(pb)
    assert ("put", PLAYLIST) in pb.calls


def test_playlists_are_deleted_first_and_uploaded_last():
    pb = Device("3.69", files=["/config.json", PLAYLIST, "/p/old", "/pixelmap.dat"])
    backup({"/config.json": b"{}", PLAYLIST: playlist(PATTERN), f"/p/{PATTERN}": patternFile(2)}).toPixelblaze(pb)
    deletes = [call[1] for call in pb.calls if call[0] == "delete"]
    puts = [call[1] for call in pb.calls if call[0] == "put"]
    assert deletes == [PLAYLIST, "/p/old", "/pixelmap.dat"]  # config.json stays until it is overwritten
    assert puts[-1] == PLAYLIST
