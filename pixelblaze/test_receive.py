#!/usr/bin/env python3
"""Unit tests for the websocket send and receive paths: reply matching, acks, and the result of a pattern save.

No Pixelblaze required: a fake websocket plays the Pixelblaze's side of the conversation and keeps its own
clock, so a timeout takes no real time.

    python3 -m pytest pixelblaze/test_receive.py
"""

import types

import pytest
import websocket

import pixelblaze.pixelblaze
from pixelblaze.pixelblaze import Pixelblaze, PBP

ACK = '{"ack":1}'
SAVED = '{"ack":1,"saveProgramSourceFile":true}'
REFUSED = '{"ack":1,"saveProgramSourceFile":false}'
SETTINGS = '{"name":"test","pixelCount":8,"ver":"3.71"}'
SEQUENCER = ('{"activeProgram":{"activeProgramId":"abc","controls":{}},"sequencerMode":2,"runSequencer":true,'
             '"playlist":{"position":1,"id":"_defaultplaylist_","ms":30000,"remainingMs":100}}')
PLAYLIST = '{"playlist":{"id":"_defaultplaylist_","items":[{"id":"abc","ms":30000}]}}'


class FakeSocket:
    """Stands in for the websocket. `device` is called with each frame the client sends and returns the frames
    the Pixelblaze sends back. A read with nothing waiting moves the clock on by one second."""

    def __init__(self, device):
        self.device = device
        self.sent = []
        self.waiting = []
        self.now = 0
        self.sock = self

    def gettimeout(self):
        return 1

    def send(self, frame):
        self.sent.append(frame)
        self.waiting += self.device(frame)

    send_binary = send

    def recv(self):
        if self.waiting: return self.waiting.pop(0)
        self.now += 1000
        raise websocket.WebSocketTimeoutException()


class Device(Pixelblaze):
    """A Pixelblaze object connected to a FakeSocket."""

    def __init__(self, version, device):  # no connection
        self.ws = FakeSocket(device)
        self.connected = True
        self.latestVersion = version
        self._partials = {}

    def _time_in_millis(self):
        return self.ws.now


@pytest.fixture(autouse=True)
def fakeSelect(monkeypatch):
    """_connection_maint asks select() whether the socket has a frame to read."""
    select = lambda readers, writers, errors, timeout: ([reader for reader in readers if reader.waiting], [], [])
    monkeypatch.setattr(pixelblaze.pixelblaze, "select", types.SimpleNamespace(select=select))


def inTurn(*replies):
    """A device that answers the first frame with the first list of replies, and so on."""
    remaining = iter(replies)
    return lambda frame: next(remaining)


def acksOnce(frame):
    return [ACK]


def acksTwice(frame):
    return [ACK, ACK]


def previewChunk(patternId, flags, body):
    return bytes([Pixelblaze.messageTypes.previewImage, flags]) + patternId.encode() + body


def pattern():
    return PBP.fromComponents("p" * 17, name="test", previewImage=b"", byteCode=bytes(2000), sourceCode="")


def isLastChunk(frame):
    return bool(frame[1] & Pixelblaze.frameTypes.frameLast.value)


# --- acks

def test_a_missing_ack_does_not_cost_the_next_command_its_ack():
    pb = Device("3.71", inTurn([], [ACK], [ACK]))
    assert pb.sendPing() is None
    assert pb.sendPing() == ACK
    assert pb.sendPing() == ACK


def test_a_late_ack_is_dropped_before_the_next_send():
    pb = Device("3.71", lambda frame: [])
    assert pb.sendPing() is None
    pb.ws.waiting.append(ACK)  # the ack of the first ping arrives after the wait for it ended
    pb.ws.device = lambda frame: ['{"ack":1,"second":true}']
    assert pb.sendPing() == '{"ack":1,"second":true}'


def test_a_binary_send_stops_at_a_chunk_that_is_not_acked():
    pb = Device("3.71", inTurn([ACK], []))
    assert pb.wsSendBinary(pb.messageTypes.putSourceCode, bytes(3000), expectedResponse="ack") is None
    assert len(pb.ws.sent) == 2  # the third chunk is not sent
    assert pb.ws.now >= 1000 * pb.default_binary_ack_timeout


def test_v3_before_3_21_acks_each_binary_chunk_twice():
    pb = Device("3.20", acksTwice)
    assert pb.wsSendBinary(pb.messageTypes.putSourceCode, bytes(3000), expectedResponse="ack") == ACK
    assert len(pb.ws.sent) == 3
    assert pb.ws.waiting == []  # no ack is left for a later command to take


def test_v3_before_3_21_stops_when_the_second_ack_does_not_come():
    pb = Device("3.20", inTurn([ACK, ACK], [ACK]))
    assert pb.wsSendBinary(pb.messageTypes.putSourceCode, bytes(3000), expectedResponse="ack") is None
    assert len(pb.ws.sent) == 2


@pytest.mark.parametrize("version", ["2.29", "3.21", "3.71", "4.0h"])
def test_other_firmware_acks_each_binary_chunk_once(version):
    pb = Device(version, acksOnce)
    assert pb.wsSendBinary(pb.messageTypes.putSourceCode, bytes(3000), expectedResponse="ack") == ACK
    assert len(pb.ws.sent) == 3
    assert pb.ws.now == 0


# --- reply matching

def test_sequencer_state_is_not_taken_as_the_playlist():
    pb = Device("3.71", lambda frame: [SEQUENCER, PLAYLIST])
    assert pb.getSequencerPlaylist()["playlist"]["items"] == [{"id": "abc", "ms": 30000}]
    assert pb.latestSequencer == SEQUENCER  # skipped by the wait, but still cached


def test_sequencer_state_answers_a_wait_for_it():
    pb = Device("3.71", lambda frame: [SEQUENCER])
    assert pb.wsSendJson({"activeProgramId": "abc"}, expectedResponse="activeProgram") == SEQUENCER


def test_sequencer_state_is_asked_for_again_when_it_does_not_arrive():
    pb = Device("3.71", inTurn([SETTINGS], [SETTINGS, SEQUENCER]))
    assert pb.getConfigSequencer()["sequencerMode"] == 2
    assert len(pb.ws.sent) == 2


def test_a_preview_image_of_another_pattern_is_skipped():
    wanted, other = "W" * 17, "O" * 17
    first, last = Pixelblaze.frameTypes.frameFirst.value, Pixelblaze.frameTypes.frameLast.value
    pb = Device("3.71", lambda frame: [previewChunk(wanted, first, b"one "),
                                       previewChunk(other, first | last, b"not this"),
                                       previewChunk(wanted, last, b"two")])
    assert pb.getPreviewImage(wanted) == b"one two"


# --- pattern save

def test_a_save_reads_its_result_from_the_last_ack():
    pattern().toPixelblaze(Device("3.71", lambda frame: [SAVED if isLastChunk(frame) else ACK]))


def test_a_refused_save_raises():
    with pytest.raises(ValueError, match="refused"):
        pattern().toPixelblaze(Device("3.71", lambda frame: [REFUSED if isLastChunk(frame) else ACK]))


def test_a_plain_ack_is_not_the_result_of_a_save():
    pb = Device("3.71", lambda frame: [ACK, REFUSED] if isLastChunk(frame) else [ACK])
    with pytest.raises(ValueError, match="refused"):
        pattern().toPixelblaze(pb)


def test_a_save_with_no_result_raises():
    with pytest.raises(ValueError, match="did not confirm"):
        pattern().toPixelblaze(Device("3.71", acksOnce))


def test_a_save_with_no_acks_raises():
    pb = Device("3.71", lambda frame: [])
    with pytest.raises(ValueError, match="did not confirm"):
        pattern().toPixelblaze(pb)
    assert len(pb.ws.sent) == 1


def test_firmware_before_3_21_has_no_save_result():
    pattern().toPixelblaze(Device("3.20", acksTwice))
    pattern().toPixelblaze(Device("2.29", acksOnce))


# --- OSC

def test_an_osc_packet_goes_in_one_frame():
    pb = Device("4.0", acksOnce)
    pb.sendOscPacket(bytes(6144))
    assert len(pb.ws.sent) == 1
    assert pb.ws.sent[0][:2] == bytes([Pixelblaze.messageTypes.oscPacket, 5])  # first and last frame


@pytest.mark.parametrize("size", [0, 6145])
def test_an_osc_packet_that_does_not_fit_one_frame_is_refused(size):
    pb = Device("4.0", acksOnce)
    with pytest.raises(ValueError):
        pb.sendOscPacket(bytes(size))
    assert pb.ws.sent == []
