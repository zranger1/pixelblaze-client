#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
A library that provides a simple, synchronous interface for communicating with and controlling Pixelblaze LED controllers.

This module contains the following classes:

- [`Pixelblaze`](#class-pixelblaze): an object for controlling Pixelblazes.

- [`PBB`](#class-pbb): an object for creating and manipulating Pixelblaze Binary Backups.

- [`PBP`](#class-pbp): an object for creating and manipulating Pixelblaze Binary Patterns.

- [`EPE`](#class-epe): an object for creating and manipulating Electromage Pattern Exports.
"""

# ----------------------------------------------------------------------------
# Copyright 2020-2026 by the pixelblaze-client team
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this
# software and associated documentation files (the "Software"), to deal in the Software
# without restriction, including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons
# to whom the Software is furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all copies or
# substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING
# BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE
# AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
# CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
# ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#
# ----------------------------------------------------------------------------

__version__ = "1.2.0"

# | Version | Date       | Author        | Comment
# |---------|------------|---------------|--------------------------------------------------
# |  v1.2.0 | 12/10/2026 | simap         | Add Pixelblaze v4 support!   
# |  v1.1.8 | 09/02/2025 | zranger1,     | Fix gh issue #28, (lightweight enumerator)
# |  v1.1.6 | 09/02/2025 | TheMariday,   | Fix expander data bug, remove unused imports
# |         |            | zwily,        | replace py-mini-racer with mini-racer
# |         |            | zranger1      |
# |  v1.1.5 | 02/23/2025 | m@bustos.org  | Add socket timeout to lightweight enumerator
# |  v1.1.4 | 08/27/2024 | zranger1      | Update pattern compilation for new firmware
# |  v1.1.3 | 03/01/2023 | savdb         | Enhance mapping functionality
# |  v1.1.2 | 02/22/2023 | zranger1      | Bug fix for long-lived connections
# |  v1.1.1 | 02/15/2023 | zranger1      | Minor bug fix for Windows
# |  v1.1.0 | 12/25/2022 | @pixie        | Added pattern and map compilation functions
# |  v1.0.2 | 11/06/2022 | @pixie        | Bug fixes, added new map functions
# |  v1.0.1 | 11/04/2022 | zranger1      | Bug fixes, revisions to compatibility functions
# |  v1.0.0 | 10/10/2022 | @pixie        | large-scale refactoring to add new features; minor loss of compatibility
# |  v0.9.6 | 07/17/2022 | @pixie        | Tweak getPatternList() to handle slower Pixelblazes
# |  v0.9.5 | 07/16/2022 | @pixie        | Update ws_recv to receive long preview packets
# |  v0.9.4 | 02/04/2022 | zranger1      | Added setPixelcount(), pause(), unpause(), pattern cache
# |  v0.9.3 | 04/13/2021 | zranger1      | waitForEmptyQueue() return now agrees w/docs
# |  v0.9.2 | 01/16/2021 | zranger1      | Updated Pixelblaze sequencer support
# |  v0.9.1 | 12/16/2020 | zranger1      | Support for pypi upload
# |  v0.9.0 | 12/06/2020 | zranger1      | Added PixelblazeEnumerator class
# |  v0.0.2 | 12/01/2020 | zranger1      | Name change + color control methods
# |  v0.0.1 | 11/20/2020 | zranger1      | Created
# ----------------------------------------------------------------------------

#   Standard library imports.
import sys
import math  # not used here, but scripts that do `from pixelblaze import *` rely on it
import socket

import select
import errno
import json
import time
import re
import threading
import random
import base64
import binascii
import struct
import lzstring
import pathlib
import pytz
import traceback
import gzip
from typing import Union
from enum import Enum, Flag, IntEnum, IntFlag
from urllib.parse import urlparse, urljoin

#   Related third party imports.
import websocket
import requests
from py_mini_racer import MiniRacer


#   Local application/library specific imports.
#   -None-

# ----------------------------------------------------------------------------
#
#   ██████╗ ██╗██╗  ██╗███████╗██╗     ██████╗ ██╗      █████╗ ███████╗███████╗
#   ██╔══██╗██║╚██╗██╔╝██╔════╝██║     ██╔══██╗██║     ██╔══██╗╚══███╔╝██╔════╝
#   ██████╔╝██║ ╚███╔╝ █████╗  ██║     ██████╔╝██║     ███████║  ███╔╝ █████╗
#   ██╔═══╝ ██║ ██╔██╗ ██╔══╝  ██║     ██╔══██╗██║     ██╔══██║ ███╔╝  ██╔══╝
#   ██║     ██║██╔╝ ██╗███████╗███████╗██████╔╝███████╗██║  ██║███████╗███████╗
#   ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═════╝ ╚══════╝╚═╝  ╚═╝╚══════╝╚══════╝
#   ╔╦╗┬ ┬┌─┐  ╔═╗┬─┐ ┬┌─┐┬  ┌┐ ┬  ┌─┐┌─┐┌─┐  ╦ ╦┌─┐┌┐ ┌─┐┌─┐┌─┐┬┌─┌─┐┌┬┐  ╔═╗╔═╗╦
#    ║ ├─┤├┤   ╠═╝│┌┴┬┘├┤ │  ├┴┐│  ├─┤┌─┘├┤   ║║║├┤ ├┴┐└─┐│ ││  ├┴┐├┤  │   ╠═╣╠═╝║
#    ╩ ┴ ┴└─┘  ╩  ┴┴ └─└─┘┴─┘└─┘┴─┘┴ ┴└─┘└─┘  ╚╩╝└─┘└─┘└─┘└─┘└─┘┴ ┴└─┘ ┴   ╩ ╩╩  ╩
#
BEACON_PORT = 1889


def openBeaconSocket(hostIP: str = "0.0.0.0", timeout: float = None) -> socket.socket:
    """Open a UDP socket bound to the Pixelblaze discovery port (1889).

    Shared by the two beacon listeners. Sets SO_REUSEADDR and, where the
    platform has it, SO_REUSEPORT: on macOS and the BSDs SO_REUSEADDR alone
    does not let two wildcard UDP binders share a port, and beacons are
    broadcast, so every SO_REUSEPORT socket still receives each one. That
    is what lets `pb find`, `pb top`, and a Firestorm all listen at once.

    Args:
        hostIP (str, optional): Interface address to bind. Defaults to all interfaces.
        timeout (float, optional): Socket timeout in seconds; None for blocking.

    Returns:
        socket.socket: The bound socket.

    Raises:
        OSError: If the port cannot be bound, with a message naming the usual
            cause (another listener already holds UDP:1889) and how to check.
            Deliberately not swallowed: a listener that silently never binds
            looks exactly like a network with no Pixelblazes on it.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if hasattr(socket, "SO_REUSEPORT"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        if timeout is not None:
            sock.settimeout(timeout)
        sock.bind((hostIP, BEACON_PORT))
    except OSError as e:
        sock.close()
        raise OSError(
            e.errno,
            f"cannot listen for Pixelblaze beacons on UDP port {BEACON_PORT} "
            f"(bind {hostIP}): {e.strerror or e}. Another process probably holds "
            f"the port (an older pb, Firestorm, the Pixelblaze app?); check with "
            f"`lsof -nP -iUDP:{BEACON_PORT}` on macOS/Linux."
        ) from e
    return sock


def sendBeaconProbe(sock: socket.socket) -> str:
    """Broadcast one beacon packet from `sock` to solicit timeSync replies.

    A Pixelblaze answers any beacon it hears with a unicast timeSync packet
    (type 43) carrying its own chipId — including sync-group *followers*,
    which never broadcast beacons of their own and are otherwise invisible
    to a passive listener. One broadcast therefore makes every Pixelblaze on
    the LAN identify itself within a few milliseconds, with no TCP or
    websocket connection involved.

    Side effect, observed on firmware 3.51: after a few probes in quick
    succession the device listed this host among its sync-group peers
    (`getPeers`), and dropped it again within about a minute of the probes
    stopping. Callers reading peer lists should ignore their own address.

    The packet is a well-formed beacon (type 42, this host's IPv4 as the
    sender id, low 32 bits of the current time in ms). Devices only adjust
    their clocks on *timeSync* packets, never on beacons, so it is inert
    beyond eliciting the reply.

    Returns:
        str: This host's IPv4 address, which the caller should ignore as a
            sender since the broadcast loops back to our own listener; or ""
            if the send failed (no route, no broadcast permission), in which
            case the passive listen still works.
    """
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            probe.connect(("10.255.255.255", 1))  # no packet sent; resolves our address
            local = probe.getsockname()[0]
        finally:
            probe.close()
        now = int(round(time.time() * 1000)) % 0xFFFFFFFF
        packet = struct.pack("<L", 42) + socket.inet_aton(local) + struct.pack("<L", now)
        sock.sendto(packet, ("255.255.255.255", BEACON_PORT))
        return local
    except OSError:
        return ""


class Pixelblaze:
    """
    The Pixelblaze class presents a simple synchronous interface to a single Pixelblaze's websocket API.

    The constructor takes the Pixelblaze's IPv4 address in the usual 12 digit numeric form (for example, "192.168.4.1"). To control multiple Pixelblazes, create multiple objects.

    The objective is to provide 99% coverage of the functionality of the Pixelblaze webUI, and so the supported methods are named and grouped according to the tabs of the webUI:

    **CREATION**

    - [`__init__()`](#method-init)
    - [`EnumerateAddresses()`](#method-enumerateaddresses)
    - [`EnumerateDevices()`](#method-enumeratedevices)

    **PATTERNS tab**

    *SEQUENCER section*

    - [`getSequencerMode`](#method-getSequencerMode)/[`setSequencerMode`](#method-setSequencerMode)
    - [`getSequencerState`](#method-getSequencerState)/[`setSequencerState`](#method-setSequencerState)
    - [`getSequencerShuffleTime`](#method-getSequencerShuffleTime)/[`setSequencerShuffleTime`](#method-setSequencerShuffleTime)
    - [`getTransitionDuration`](#method-getTransitionDuration)/[`setTransitionDuration`](#method-setTransitionDuration)
    - [`getSequencerPlaylist`](#method-getSequencerPlaylist)/[`addToSequencerPlaylist`](#method-addToSequencerPlaylist)/[`setSequencerPlaylist`](#method-setSequencerPlaylist)
    - [`setPlaylistPosition`](#method-setPlaylistPosition)

    *SAVED PATTERNS section*

    - [`getPatternList`](#method-getPatternList)
    - [`getActivePattern`](#method-getActivePattern)/[`setActivePattern`](#method-setActivePattern)
    - [`getActiveVariables`](#method-getActiveVariables)/[`setActiveVariables`](#method-setActiveVariables)
    - [`getActiveControls`](#method-getActiveControls)/[`setActiveControls`](#method-setActiveControls)
    - [`deletePattern`](#method-deletePattern)
    - [`getPatternAsEpe`](#method-getPatternAsEpe)

    **EDIT tab**

    - [`getPatternControls`](#method-getPatternControls)
    - [`getPatternSourceCode`](#method-getPatternSourceCode)
    - [`sendPatternToRenderer`](#method-sendPatternToRenderer)
    - [`savePattern`](#method-savePattern)
    - [`compilePattern`](#method-compilePattern)

    **MAPPER tab**
    - [`createMapData`](#method-createMapData)
    - [`getMapFunction`](#method-getMapFunction)/[`setMapFunction`](#method-setMapFunction)
    - [`getMapData`](#method-getMapData)/[`setMapData`](#method-setMapData)
    - [`getMapperFit`](#method-getMapperFit)

    **PALETTES tab (v4 only)**

    - [`getPaletteTimer`](#method-getPaletteTimer)/[`setPaletteTimer`](#method-setPaletteTimer)
    - [`getPaletteBlendTime`](#method-getPaletteBlendTime)/[`setPaletteBlendTime`](#method-setPaletteBlendTime)

    **CONTROLS tab (v4 only)**

    - [`getOscPort`](#method-getOscPort)/[`setOscPort`](#method-setOscPort)
    - [`getDmxConfig`](#method-getDmxConfig)/[`setDmxConfig`](#method-setDmxConfig)
    - [`getRemoteStatus`](#method-getRemoteStatus)/[`getInputStatus`](#method-getInputStatus)/[`getDmxStatus`](#method-getDmxStatus)

    **SETTINGS tab**

    - [`getConfigSettings`](#method-getConfigSettings)
    - [`getConfigSequencer`](#method-getConfigSequencer)
    - [`getConfigExpander`](#method-getConfigExpander)

    ***NAME section***

    - [`getDeviceName`](#method-getDeviceName)/[`setDeviceName`](#method-setDeviceName)
    - [`getDiscovery`](#method-getDiscovery)/[`setDiscovery`](#method-setDiscovery)
    - [`getTimezone`](#method-getTimezone)/[`setTimezone`](#method-setTimezone)
    - [`getAutoOffEnable`](#method-getAutoOffEnable)/[`setAutoOffEnable`](#method-setAutoOffEnable)
    - [`getAutoOffStart`](#method-getAutoOffStart)/[`setAutoOffStart`](#method-setAutoOffStart)
    - [`getAutoOffEnd`](#method-getAutoOffEnd)/[`setAutoOffEnd`](#method-setAutoOffEnd)

    ***LED section***

    - [`getBrightnessLimit`](#method-getBrightnessLimit)/[`setBrightnessLimit`](#method-setBrightnessLimit)
    - [`getLedType`](#method-getLedType)/[`setLedType`](#method-setLedType)
    - [`getPixelCount`](#method-getPixelCount)/[`setPixelCount`](#method-setPixelCount)
    - [`getDataSpeed`](#method-getDataSpeed)/[`setDataSpeed`](#method-setDataSpeed)
    - [`getColorOrder`](#method-getColorOrder)/[`setColorOrder`](#method-setColorOrder)
    - [`getCpuSpeed`](#method-getCpuSpeed)/[`setCpuSpeed`](#method-setCpuSpeed)
    - [`getNetworkPowerSave`](#method-getNetworkPowerSave)/[`setNetworkPowerSave`](#method-setNetworkPowerSave)

    ***GROUP SYNC section***

    - [`getNodeId`](#method-getNodeId)/[`setNodeId`](#method-setNodeId)
    - [`getLeaderId`](#method-getLeaderId)/[`setLeaderId`](#method-setLeaderId)
    - [`getLeaderGoneTimeout`](#method-getLeaderGoneTimeout)/[`setLeaderGoneTimeout`](#method-setLeaderGoneTimeout)
    - [`refreshPeerDetail`](#method-refreshPeerDetail)

    ***SENSOR INPUT SOURCES section***

    - [`getSensorSources`](#method-getSensorSources)/[`setSensorSources`](#method-setSensorSources)

    ***UPDATES section***

    - [`getUpdateState`](#method-getUpdateState)/[`installUpdate`](#method-installUpdate)/[`installFirmwareFile`](#method-installFirmwareFile)
    - [`getUpdateTarget`](#method-getUpdateTarget)/[`repairFirmware`](#method-repairFirmware)
    - [`getVersion`](#method-getVersion)/[`getVersionMajor`](#method-getVersionMajor)/[`getVersionMinor`](#method-getVersionMinor)/

    ***BACKUPS section***

    - [`saveBackup`](#method-saveBackup)/[`restoreFromBackup`](#method-restoreFromBackup)
    - [`reboot`](#method-reboot)

    **ADVANCED tab**

    - [`getBrandName`](#method-getBrandName)/[`setBrandName`](#method-setBrandName)
    - [`getSimpleUiMode`](#method-getSimpleUiMode)/[`setSimpleUiMode`](#method-setSimpleUiMode)
    - [`getLearningUiMode`](#method-getLearningUiMode)/[`setLearningUiMode`](#method-setLearningUiMode)
    - [`getSavePatternOnButton`](#method-getSavePatternOnButton)/[`setSavePatternOnButton`](#method-setSavePatternOnButton)

    **GLOBAL CONTROLS**

    - [`getBrightnessSlider`](#method-getBrightnessSlider)/[`setBrightnessSlider`](#method-setBrightnessSlider)
    - [`getPower`](#method-getPower)/[`setPower`](#method-setPower)

    **LOW-LEVEL SEND/RECEIVE**

    - [`wsReceive`](#method-wsreceive)
    - [`wsSendJson`](#method-wssendjson)
    - [`wsSendBinary`](#method-wssendbinary)
    - [`sendOscPacket`](#method-sendoscpacket)
    - [`getPeers`](#method-getpeers)

    **FILESYSTEM**

    - [`getFileList`](#method-getfilelist)
    - [`getFile`](#method-getfile)/[`putFile`](#method-putfile)/[`deleteFile`](#method-deletefile)
    - [`getPatternPath`](#method-getpatternpath)/[`getProgramFileVersion`](#method-getprogramfileversion)

    **STATISTICS**

    - [`getStatistics`](#method-getStatistics)
    - [`getFPS`](#method-getFPS)
    - [`getUptime`](#method-getUptime)
    - [`getStorageSize`](#method-getStorageSize)
    - [`getStorageUsed`](#method-getStorageUsed)
    - [`getBeat`](#method-getBeat)

    """

    # --- PRIVATE DATA
    default_recv_timeout = 1
    # Ceiling on the websocket *handshake* (TCP connect + HTTP upgrade).
    # Without this, create_connection() inherits socket.getdefaulttimeout()
    # -- None -- and a Pixelblaze whose websocket server is wedged (accepts
    # the connection on :81, then never answers the upgrade) blocks the
    # calling thread forever. See _open().
    default_open_timeout = 4
    # Seconds to wait for the ack of a binary frame. The Pixelblaze acks a frame when it has finished
    # with it, and a write to flash can take 10 seconds.
    default_binary_ack_timeout = 15
    max_open_retries = 5
    ws = None
    connected = False
    ipAddress = None
    proxyUrl = None
    proxyDict = None

    # Pattern cache
    cacheRefreshTime = 0
    cacheRefreshInterval = 1000  # milliseconds used internally
    patternCache = None

    # Parser state cache
    latestStats = None
    latestSequencer = None
    latestExpander = None
    latestVersion = None
    latestPreviewImageId = None  # pattern id of the saved preview image that arrived last
    latestCompiler = (None, None)  # firmware version, and the compiler that version serves
    _partials = None  # in-flight chunked binary messages, keyed by message type (and pattern id for previews)
    latestUpdateCheck = None
    connectionBroken = False

    # --- OBJECT LIFETIME MANAGEMENT (CREATION/DELETION)

    def __init__(self, ipAddress: str, ignoreOpenFailure: bool = False, *, proxyUrl: str = None):
        """Initializes an object for communicating with and controlling a Pixelblaze.

        Args:
            ipAddress (str): The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1").
            ignoreOpenFailure (bool, optional): If True, the constructor will create the Pixelblaze object and not raise an exception
                if connection to the Pixelblaze can't be established. (The connection will be retried on any subsequent
                attempts to send to, or receive from, the Pixelblaze.) Defaults to False.
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port"
            (for example, "http://192.168.0.1:8888"). Defaults to None.
        """
        self.proxyUrl = proxyUrl
        if not proxyUrl is None:
            self.proxyDict = {"http": proxyUrl, "https": proxyUrl}
        self.ipAddress = ipAddress
        self.setCacheRefreshTime(600)  # seconds used in public api

        # try to connect to the Pixelblaze.  If we can't, raise an exception unless ignoreOpenFailure is True.
        try:
            self._open()
        except Exception:
            if not ignoreOpenFailure:
                raise

    def __enter__(self):
        """Internal class method for resource management.

        Returns:
            Pixelblaze: This object.
        """
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Internal class method for resource management.

        Args:
            exc_type (_type_): As per Python standard.
            exc_value (_type_): As per Python standard.
            traceback (_type_): As per Python standard.
        """
        # Make sure we clean up after ourselves.
        if not self is None: self._close()

    # --- STATIC METHODS

    class LightweightEnumerator:
        """Internal implementation class for the [`EnumerateAddresses`](#method-enumerateaddresses) and [`EnumerateDevices`](#method-enumeratedevices) methods."""

        # Enumerated type for the type of the Enumerator.
        class EnumeratorTypes(IntEnum):
            """Enumerator to specify the desired LightweightEnumerator type."""
            noType = 0  # Not used
            ipAddress = 1  # An enumerator that returns the IP Address of any Pixelblazes found.
            pixelblazeObject = 2  # An enumerator that returns a Pixelblaze object for any Pixelblazes found.

        # Members:
        listenSocket = None
        timeout = 0
        timeStop = 0
        enumeratorType = EnumeratorTypes.noType
        proxyUrl = None

        # private constructor:
        def __init__(self, enumeratorType: EnumeratorTypes, *, timeout: int = 1500, proxyUrl: str = None,
                     hostIP: str = "0.0.0.0", probe: bool = False):
            """
            Create an iterable object that listens for Pixelblaze beacon packets, returning a Pixelblaze object for each unique beacon seen during the timeout period.

            Args:
                enumeratorType (EnumeratorTypes): Which of the available enumerator types to create.
                hostIP (str, optional): The network interface on which to listen for Pixelblazes. Defaults to "0.0.0.0" meaning all available interfaces.
                timeout (int, optional): The amount of time in milliseconds to listen for a new Pixelblaze to announce itself (They announce themselves once per second). Defaults to 1500.
                proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
                probe (bool, optional): Also broadcast one beacon of our own and treat the timeSync replies as discoveries. Finds sync-group followers, which never beacon. See `sendBeaconProbe`. Defaults to False.

            Note:
                This method is not intended to be called directly; use the static methods [`EnumerateAddresses`](#method-enumerateaddresses) or [`EnumerateDevices`](#method-enumeratedevices) to create and return an iterator object.

            Raises:
                OSError: If UDP port 1889 cannot be bound (typically because another
                    listener already holds it). See `openBeaconSocket`.
            """
            # clear seenPixelblazes so we start fresh if the enumerator is used multiple times.
            self.seenPixelblazes = []
            # ip -> packet type (42 beacon, 43 timeSync reply to our probe) for
            # each address returned, so callers can tell how it was found.
            self.packetTypes = {}
            self.enumeratorType = enumeratorType
            self.timeout = timeout
            self.proxyUrl = proxyUrl
            self.probe = probe
            self.localAddress = ""
            self.listenSocket = openBeaconSocket(hostIP, timeout=timeout / 1000.0)
            if probe:
                self.localAddress = sendBeaconProbe(self.listenSocket)

        def __del__(self):
            """
            Stop listening for datagrams, terminate listener thread and close socket.
            """
            if self.listenSocket is not None:
                self.listenSocket.close()

        def __iter__(self):
            # Return __iter__ object.
            return self

        def __next__(self):
            """
            Return the next Pixelblaze found, until the timeout expires.
            """
            # If we receive a beacon packet from a new Pixelblaze, return an object for it.
            self.timeStop = self._time_in_millis() + self.timeout
            while self._time_in_millis() <= self.timeStop:
                try:
                    data, ipAddress = self.listenSocket.recvfrom(1024)
                    if len(data) < 12:
                        continue  # not ours; a beacon is 12 bytes, a timeSync 20
                    if ipAddress[0] == self.localAddress:
                        continue  # our own probe, looped back by the kernel
                    pkt = struct.unpack("<LLL", data[:12])
                    # 42 is a beacon. 43 is a timeSync, which only reaches us as a
                    # reply to a probe we sent -- and then it is a Pixelblaze too.
                    if pkt[0] == 42 or (pkt[0] == 43 and self.probe):
                        if ipAddress not in self.seenPixelblazes:
                            # Add this address to our list so we don't repeat it.
                            self.seenPixelblazes.append(ipAddress)
                            self.packetTypes[ipAddress[0]] = pkt[0]
                            # Return an enumerator of the appropriate type.
                            if self.enumeratorType == Pixelblaze.LightweightEnumerator.EnumeratorTypes.ipAddress:
                                return ipAddress[0]
                            elif self.enumeratorType == Pixelblaze.LightweightEnumerator.EnumeratorTypes.pixelblazeObject:
                                return Pixelblaze(ipAddress[0], proxyUrl=self.proxyUrl)
                            else:
                                # No such type...How did that happen?
                                raise
                except socket.timeout:
                    raise StopIteration

            # Exit because the timeout has expired.
            raise StopIteration

        def _time_in_millis(self) -> int:
            """
            Utility Method: Returns last 32 bits of the current time in milliseconds
            """
            return int(round(time.time() * 1000)) % 0xFFFFFFFF

    # Static methods:
    @staticmethod
    def EnumerateAddresses(*, timeout: int = 1500, proxyUrl: str = None,
                           hostIP: str = "0.0.0.0", probe: bool = False) -> LightweightEnumerator:
        """Returns an enumerator that will iterate through all the Pixelblazes on the local network, until {timeout} milliseconds have passed with no new devices appearing.

        Args:
            hostIP (str, optional): The network interface on which to listen for Pixelblazes. Defaults to "0.0.0.0" meaning all available interfaces.
            timeout (int, optional): The amount of time in milliseconds to listen for a new Pixelblaze to announce itself (They announce themselves once per second). Defaults to 1500.
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
            probe (bool, optional): Also broadcast one beacon and count the timeSync replies as discoveries, which finds sync-group followers (they never beacon). Defaults to False.

        Returns:
            LightweightEnumerator: A subclassed Python enumerator object that returns (as a string) the IPv4 address of a Pixelblaze, in the usual dotted-quads numeric format.

        Raises:
            OSError: If UDP port 1889 cannot be bound, e.g. another listener holds it.
        """
        return Pixelblaze.LightweightEnumerator(Pixelblaze.LightweightEnumerator.EnumeratorTypes.ipAddress,
                                                timeout=timeout, proxyUrl=proxyUrl, hostIP=hostIP,
                                                probe=probe)

    @staticmethod
    def EnumerateDevices(*, timeout: int = 1500, proxyUrl: str = None,
                         hostIP: str = "0.0.0.0", probe: bool = False) -> LightweightEnumerator:
        """Returns an enumerator that will iterate through all the Pixelblazes on the local network, until {timeout} milliseconds have passed with no new devices appearing.

        Args:
            hostIP (str, optional): The network interface on which to listen for Pixelblazes. Defaults to "0.0.0.0" meaning all available interfaces.
            timeout (int, optional): The amount of time in milliseconds to listen for a new Pixelblaze to announce itself (They announce themselves once per second). Defaults to 1500.
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
            probe (bool, optional): Also broadcast one beacon and count the timeSync replies as discoveries, which finds sync-group followers (they never beacon). Defaults to False.

        Returns:
            LightweightEnumerator: A subclassed Python enumerator object that returns a Pixelblaze object for controlling a discovered Pixelblaze.

        Raises:
            OSError: If UDP port 1889 cannot be bound, e.g. another listener holds it.
        """
        return Pixelblaze.LightweightEnumerator(Pixelblaze.LightweightEnumerator.EnumeratorTypes.pixelblazeObject,
                                                timeout=timeout, proxyUrl=proxyUrl, hostIP=hostIP,
                                                probe=probe)

    # --- CONNECTION MANAGEMENT

    def _open(self):
        """
        Opens a websocket connection to the Pixelblaze.

        This is called automatically when a Pixelblaze object is created; it is not necessary to explicitly
        call open to connect unless the websocket has been explicitly closed by the user previously.
        """
        if self.connected is False:
            uri = "ws://" + self.ipAddress + ":81"
            retryCount = 0
            while True:
                try:
                    if self.proxyUrl is not None:
                        url = urlparse(self.proxyUrl)
                        self.ws = websocket.create_connection(uri, sockopt=(
                        (socket.SOL_SOCKET, socket.SO_REUSEADDR, 1), (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)),
                                                              timeout=self.default_open_timeout,
                                                              proxy_type=url.scheme, http_proxy_host=url.hostname,
                                                              http_proxy_port=url.port)
                    else:
                        self.ws = websocket.create_connection(uri, sockopt=(
                        (socket.SOL_SOCKET, socket.SO_REUSEADDR, 1), (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1),),
                                                              timeout=self.default_open_timeout)
                    break
                except (websocket._exceptions.WebSocketConnectionClosedException,
                        websocket._exceptions.WebSocketBadStatusException,
                        ConnectionResetError):
                    # Connection failed - retry after a short delay
                    retryCount += 1
                    if retryCount >= self.max_open_retries:
                        raise
                    time.sleep(0.1 * retryCount)  # Slight backoffs, 100ms, 200ms, 300ms etc

            self.ws.settimeout(self.default_recv_timeout)
            self.connected = True
            # Reset our caches so we'll get them afresh.
            self.latestStats = None
            self.latestUpdateCheck = None
            self.latestVersion = None
            self.latestSequencer = None
            self.latestExpander = None
            self._partials = {}
            self._connection_maint()

    def _close(self):
        """Close websocket connection."""
        if self.connected is True:
            self.ws.close()
            self.connected = False

    # --- LOW-LEVEL SEND/RECEIVE

    class messageTypes(IntEnum):
        """Types of binary messages sent and received by a Pixelblaze.  The first byte of a binary frame contains the message type."""
        putSourceCode = 1  # from client to PB
        putByteCode = 3  # from client to PB
        previewImage = 4  # from client to PB
        previewFrame = 5  # from PB to client
        getSourceCode = 6  # from PB to client
        getProgramList = 7  # from client to PB
        putPixelMap = 8  # from client to PB
        ExpanderConfig = 9  # from client to PB *and* PB to client
        paletteConfig = 10  # from client to PB *and* PB to client (v4)
        sensorConfig = 11  # from client to PB *and* PB to client (v4)
        remotesConfig = 12  # from client to PB *and* PB to client (v4)
        routesConfig = 13  # from client to PB *and* PB to client (v4)
        inputsConfig = 14  # from client to PB *and* PB to client (v4)
        oscPacket = 15  # from client to PB (v4)
        # SPECIAL MESSAGE TYPES: These aren't part of the Pixelblaze protocol; they're flags for the state machine.
        specialConfig = -1
        specialStats = -2

    class frameTypes(Flag):
        """Continuation flags for messages sent and received by a Pixelblaze.  The second byte of a binary frame tells whether this packet is part of a set."""
        frameNone = 0
        frameFirst = 1
        frameMiddle = 2
        frameLast = 4

    def _dispatchFrame(self, frame) -> tuple:
        """Classify one received frame and update the caches it feeds.

        Every frame read from the socket passes through here, whether or not anyone is waiting for it,
        so unsolicited state and chunked messages are never lost.

        Returns:
            tuple: ("text", dict) for a JSON frame, or (frameType, payload) for a binary frame where payload is
            None until the last chunk of the message has arrived.
        """
        if not frame:
            return "text", {}  # empty payload, as on a close frame
        if type(frame) is str:
            try:
                message = json.loads(frame)
            except ValueError:
                return "text", {}
            # Unsolicited state is cached by key presence. The Pixelblaze makes no guarantee about key order
            # and a frame can carry several groups at once.
            if "fps" in message: self.latestStats = frame
            if "activeProgram" in message: self.latestSequencer = frame
            return "text", message

        frameType = frame[0]
        if frameType == self.messageTypes.previewFrame:
            return frameType, frame[1:]  # type byte, then RGB bytes. No chunk flags.

        # Chunked message: type, flags, then the body. Saved previews also carry the 17-byte pattern id in
        # every chunk, and partials are keyed by it so previews of different patterns can interleave.
        frameFlags = frame[1]
        if frameType == self.messageTypes.previewImage:
            key, body = (frameType, frame[2:19]), frame[19:]
        else:
            key, body = frameType, frame[2:]
        if frameFlags & self.frameTypes.frameFirst.value:
            self._partials[key] = bytearray(body)
        elif key in self._partials:
            self._partials[key] += body
        else:
            return frameType, None  # continuation of a message whose start we never saw
        if not (frameFlags & self.frameTypes.frameLast.value):
            return frameType, None
        message = bytes(self._partials.pop(key))
        if frameType == self.messageTypes.ExpanderConfig:
            self.latestExpander = self.__decodeExpanderData(message)
        if frameType == self.messageTypes.previewImage:
            self.latestPreviewImageId = key[1].decode('utf-8', errors='replace')
        return frameType, message

    def wsReceive(self, *, binaryMessageType: messageTypes = None, textKeys=None, timeout: float = None) -> Union[str, bytes, None]:
        """Wait for a message of a particular type from the Pixelblaze.

        Args:
            binaryMessageType (messageTypes, optional): The type of binary message to wait for. Defaults to None.
            textKeys (set, optional): JSON keys, any one of which identifies the text reply to wait for. A sequencer
                state frame answers only a wait for "activeProgram". True waits for the next text frame that is not
                statistics or sequencer state, and is the default when no binaryMessageType is given either. Defaults to None.
            timeout (float, optional): The number of seconds to wait. Defaults to None, which waits for the receive timeout.

        Returns:
            Union[str, bytes, None]: The message received from the Pixelblaze (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred.
        """
        if binaryMessageType is None and textKeys is None: textKeys = True
        startTime = self._time_in_millis()
        if timeout is None: timeout = max(self.default_recv_timeout, self.ws.gettimeout() or 0)
        timeoutMillis = 1000 * timeout
        # loop until we have all the packets we want or we hit timeout.
        while True:
            if (self._time_in_millis() - startTime) > timeoutMillis:
                return None
            try:
                frame = self.ws.recv()
                kind, payload = self._dispatchFrame(frame)
                if kind == "text":
                    if textKeys is True:
                        if "fps" not in payload and "activeProgram" not in payload: return frame
                    elif textKeys and not textKeys.isdisjoint(payload):
                        # Sequencer state arrives unprompted and has keys that replies also have (playlist),
                        # so it answers only a wait for activeProgram.
                        if "activeProgram" not in payload or "activeProgram" in textKeys: return frame
                    elif binaryMessageType is self.messageTypes.specialStats and "fps" in payload:
                        return frame
                    elif binaryMessageType is self.messageTypes.specialConfig and "activeProgram" in payload:
                        return frame
                elif kind == binaryMessageType:
                    startTime = self._time_in_millis()  # a chunk of the wanted message extends the deadline
                    if payload is not None: return payload
                elif kind == self.messageTypes.ExpanderConfig and payload is not None \
                        and binaryMessageType is self.messageTypes.specialConfig:
                    return payload

            except websocket._exceptions.WebSocketTimeoutException:  # the deadline check at the top of the loop decides
                pass

            except websocket._exceptions.WebSocketConnectionClosedException:  # try reopening
                # print("wsReceive reconnection")
                self.connectionBroken = True
                self._close()
                self._open()

            except IOError as e:
                # add test for WinError 10054 - existing connection reset
                if e.errno == errno.EPIPE or e.errno == 10054:
                    self.connectionBroken = True
                    self._close()
                    self._open()

            except Exception as e:
                self.connectionBroken = True
                traceback.print_stack()
                # print(f"wsReceive: unknown exception: {e}")
                raise

    def sendPing(self) -> Union[str, None]:
        """Send a Ping message to the Pixelblaze and wait for the Acknowledgement response.

        Returns:
            Union[str, None]: The acknowledgement message received from the Pixelblaze, or None if a timeout occurred.
        """
        return self.wsSendJson({"ping": True}, expectedResponse="ack")

    def _connection_maint(self):
        """
        Flush receive buffer and see that connection handshake is maintained.
        This is needed to keep the connection alive during extended sessions
        where the application is mostly sending data to the Pixelblaze

        Every frame read here goes through _dispatchFrame, so unsolicited state and in-flight chunked
        messages are kept. Since connection maintenance is handled by ws.recv(), this also keeps the
        connection alive.  Otherwise it'll time out and hang or disconnect after about 10 minutes.
        """
        while True:
            ready = select.select([self.ws.sock], [], [], 0)
            if not ready[0]:
                break
            try:
                self._dispatchFrame(self.ws.recv())
            except websocket._exceptions.WebSocketTimeoutException:
                break

    def wsSendJson(self, command: dict, *, expectedResponse=None, waitForAnyResponse=False) -> Union[str, bytes, None]:
        """Send a JSON-formatted command to the Pixelblaze, and optionally wait for a suitable response.

        Args:
            command (dict): A Python dictionary which will be sent to the Pixelblaze as a JSON command.
            expectedResponse (str, optional): If present, a key carried by the JSON reply to the command (or a messageTypes for a binary reply). Defaults to None.
            waitForAnyResponse (bool, optional): If True and expectedResponse is None, return the next text frame that is not a statistics or sequencer state frame. That frame is whatever the Pixelblaze sent next, not necessarily a reply to this command. Defaults to False (fire-and-forget).

        Returns:
            Union[str, bytes, None]: The message received from the Pixelblaze (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred.
        """
        self.connectionBroken = False
        while True:
            try:
                self._open()  # make sure it's open, even if it closed while we were doing other things.
                self._connection_maint()
                self.ws.send(json.dumps(command, indent=None, separators=(',', ':')).encode("utf-8"))

                if expectedResponse is None and not waitForAnyResponse:
                    return None

                    # If the pipe broke while we were sending, restart from the beginning.
                if self.connectionBroken: break

                # Wait for the reply.
                if type(expectedResponse) is str:
                    return self.wsReceive(textKeys={expectedResponse})
                elif type(expectedResponse) is self.messageTypes:
                    return self.wsReceive(binaryMessageType=expectedResponse)
                else:
                    return self.wsReceive(textKeys=True)

            except websocket._exceptions.WebSocketConnectionClosedException:
                self.connectionBroken = True
                self._close()
                self._open()  # try reopening

            except IOError as e:
                # add test for WinError 10054 - existing connection reset
                if e.errno == errno.EPIPE or e.errno == 10054:
                    self.connectionBroken = True
                    self._close()
                    self._open()

            except:
                self.connectionBroken = True
                self._close()
                self._open()  # try reopening
                # raise

    def wsSendBinary(self, binaryMessageType: messageTypes, blob: bytes, *, expectedResponse: str = None):
        """Send a binary command to the Pixelblaze, and optionally wait for a suitable response.

        Args:
            binaryMessageType (messageTypes, optional): The type of binary message to send.
            blob (bytes): The message body to be sent.
            expectedResponse (str, optional): If present, a key carried by the JSON response to each chunk (or a messageTypes for a binary response). Defaults to None.

        Returns:
            response: The message received from the Pixelblaze for the last chunk (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred. When a chunk gets no JSON response, the chunks after it are not sent.
        """
        # v3 firmware before 3.21 acks a binary frame twice, once when the frame arrives and once when it has finished with it.
        responsesPerChunk = 1
        if expectedResponse == "ack" and (3, 0) <= self._versionMajorMinor() < (3, 21): responsesPerChunk = 2
        self.connectionBroken = False
        while True:
            try:
                # Break the frame into manageable chunks.
                response = None
                maxFrameSize = 8192  ### the webUI source code says limit for v2 is 1024 but this still works...
                if binaryMessageType == self.messageTypes.putByteCode or binaryMessageType == self.messageTypes.putSourceCode:
                    maxFrameSize = 1280
                for i in range(0, len(blob), maxFrameSize):

                    # Set the frame header values.
                    frameHeader = bytearray(2)
                    frameHeader[0] = binaryMessageType.value
                    frameFlag = self.frameTypes.frameNone
                    if i == 0: frameFlag |= self.frameTypes.frameFirst
                    if (len(blob) - i) <= maxFrameSize:
                        frameFlag |= self.frameTypes.frameLast
                    else:
                        frameFlag |= self.frameTypes.frameMiddle
                    frameHeader[1] = frameFlag.value

                    # Send the packet.
                    self._connection_maint()
                    self.ws.send_binary(bytes(frameHeader) + blob[i:i + maxFrameSize])

                    # If the pipe broke while we were sending, restart from the beginning.
                    if self.connectionBroken: break

                    # Wait for the expected response. The Pixelblaze acks every binary chunk, and drops a
                    # chunk that arrives before it has finished with the one before.
                    if type(expectedResponse) is str:
                        for _ in range(responsesPerChunk):
                            response = self.wsReceive(textKeys={expectedResponse}, timeout=self.default_binary_ack_timeout)
                            if response is None: return None
                    elif type(expectedResponse) is self.messageTypes:
                        response = self.wsReceive(binaryMessageType=expectedResponse)
                # Now that we've sent all the chunks, return the last status received.
                return response

            except websocket._exceptions.WebSocketConnectionClosedException:
                # print("wsSendBinary reconnection")
                # try reopening
                self.connectionBroken = True
                self._close()
                self._open()

            except IOError as e:
                # add test for WinError 10054 - existing connection reset
                if e.errno == errno.EPIPE or e.errno == 10054:
                    self.connectionBroken = True
                    self._close()
                    self._open()

            except:
                # print("wsSendBinary received unexpected exception")
                # try reopening
                self.connectionBroken = True
                self._close()
                self._open()
                # raise

    def sendOscPacket(self, packet: bytes):
        """Sends a prebuilt OSC packet to the Pixelblaze over the websocket (v4 firmware).

        Args:
            packet (bytes): A complete OSC packet of 1 to 6144 bytes. The Pixelblaze reads each websocket frame as one whole packet, so a packet cannot be split.
        """
        if not 0 < len(packet) <= 6144: raise ValueError(f"an OSC packet must be 1 to 6144 bytes to fit in one frame, got {len(packet)}")
        self.wsSendBinary(self.messageTypes.oscPacket, packet, expectedResponse="ack")

    def getPeers(self) -> list[dict]:
        """Returns the sync-group peers this Pixelblaze is aware of.

        In group-sync (leader/follower) setups, follower devices do not
        broadcast LAN beacons on UDP:1889 — so `EnumerateAddresses` misses
        them. `getPeers` asks the Pixelblaze for its current view of the
        sync group, which the firmware maintains via peer-to-peer discovery.

        Confirmed working on firmware v3.51.

        Returns:
            list[dict]: One entry per peer, empty list if no peers. Each entry:
                id (int): chipId of the peer.
                address (str): IPv4 address.
                name (str): device name.
                ver (str): firmware version.
                isFollowing (int): 1 if this peer is a follower, 0 if leader/solo.
                nodeId (int): sync-group node id.
                followerCount (int): number of followers this peer has.
        """
        response = self.wsSendJson({"getPeers": True}, expectedResponse="peers")
        if response is None:
            return []
        return json.loads(response).get("peers", [])

    # --- PIXELBLAZE FILESYSTEM FUNCTIONS:

    def getUrl(self, endpoint: str = None) -> str:
        """Build the URL to communicate with the Pixelblaze using an HTTP endpoint.

        Args:
            endpoint (str, optional): The HTTP endpoint. Defaults to None, which returns the URL of the Pixelblaze webUI.

        Returns:
            str: The URL of the HTTP endpoint on the Pixelblaze.
        """
        return urljoin(f"http://{self.ipAddress}", endpoint)

    class fileTypes(IntFlag):
        """A Pixelblaze contains Patterns, PatternSettings, Configs, Playlists, System and Other types of files."""
        fileConfig = 1
        filePattern = 2
        filePatternSetting = 4
        filePlaylist = 8
        fileSystem = 16
        fileOther = 32
        fileAll = fileConfig | filePattern | filePatternSetting | filePlaylist | fileSystem | fileOther

    def getFileList(self, fileTypes: fileTypes = fileTypes.fileAll) -> list[str]:
        """Returns a list of all the files of a particular type stored on the Pixelblaze's filesystem.

        A file under "/p/" or "/x/" is a pattern, or the settings of a pattern, only when it is named for
        a pattern ID. Any other file there is a `fileOther`.

        For Pixelblazes running firmware versions lower than 2.29/3.24 (the point at which
        the necessary API was introduced), the list includes the names of optional configuration
        files that may or may not exist on a particular Pixelblaze, depending on its setup.

        Args:
            fileTypes (fileTypes, optional): A bitmasked enumeration of the fileTypes to be listed. Defaults to fileTypes.fileAll.

        Returns:
            list[str]: A list of filenames of the requested fileType.
        """
        fileList = []
        with requests.get(self.getUrl("list"), proxies=self.proxyDict) as rList:
            if rList.status_code == 200:
                for line in rList.text.split('\n'):
                    fileName = line.split('\t')[
                        0]  # '/list' returns a number of lines, each containing [filename][tab][size][newline]
                    if len(fileName) > 0: fileList.append(fileName)  # '/list' returns a blank line at the end.
            elif rList.status_code == 404:
                # If the Pixelblaze doesn't support the "/list" endpoint, get the patternList using WebSocket calls.
                fileList = []
                for fileName in self.getPatternList():
                    fileList.append(f"/p/{fileName}")  # the pattern blob
                    fileList.append(f"/p/{fileName}.c")  # the current value of any (optional) UI controls
                # Append the names of all the other files a Pixelblaze might contain, some of which may not exist on any particular device.
                for fileName in ["apple-touch-icon.png", "favicon.ico", "config.json", "obconf.dat", "pixelmap.txt",
                                 "pixelmap.dat", "l/_defaultplaylist_"]:
                    fileList.append(f"/{fileName}")
            else:
                rList.raise_for_status()

        # Filter the list depending on the fileTypes requested.
        for fileName in list(fileList):
            # fileConfigs:
            if fileName[1:] in ["config.json", "config2.json", "obconf.dat", "pixelmap.txt", "pixelmap.dat",
                                "sensors.dat", "palettes.dat", "remotes.dat", "routes.dat", "inputs.dat"]:
                if not bool(fileTypes & self.fileTypes.fileConfig):
                    fileList.remove(fileName)
            # filePatterns and filePatternSettings, which are named for a pattern ID. Any other file in these
            # directories, such as the "/p/tmp" of a save that did not finish, is a fileOther.
            elif (fileName.startswith("/p/") or fileName.startswith("/x/")) and self.isPatternId(fileName[3:].removesuffix(".c")):
                if fileName.endswith(".c"):
                    # filePatternSettings:
                    if not bool(fileTypes & self.fileTypes.filePatternSetting):
                        fileList.remove(fileName)
                else:
                    # filePattern:
                    if not bool(fileTypes & self.fileTypes.filePattern):
                        fileList.remove(fileName)
            # filePlaylists:
            elif fileName.startswith("/l/"):
                if not bool(fileTypes & self.fileTypes.filePlaylist):
                    fileList.remove(fileName)
            # fileSystem:
            elif fileName.endswith(".gz"):
                if not bool(fileTypes & self.fileTypes.fileSystem):
                    fileList.remove(fileName)
            # fileOthers:
            else:
                # Ignore the blank line returned by the '/list' endpoint.
                if not bool(fileTypes & self.fileTypes.fileOther):
                    fileList.remove(fileName)

        # Return the filtered list.
        fileList.sort()
        return fileList

    def getPatternPath(self, patternId: str) -> str:
        """Returns the filesystem path of a pattern on this Pixelblaze.

        Args:
            patternId (str): The patternId of the desired pattern.

        Returns:
            str: "/x/{patternId}" on v4 firmware, "/p/{patternId}" on earlier firmware.
        """
        return f"/x/{patternId}" if self.getVersionMajor() >= 4 else f"/p/{patternId}"

    def getProgramFileVersion(self) -> int:
        """Returns the pattern file format version this Pixelblaze's firmware stores and loads.

        Returns:
            int: 3 on v4 firmware, 2 on earlier firmware.
        """
        return 3 if self.getVersionMajor() >= 4 else 2

    def getFile(self, fileName: str) -> bytes:
        """Downloads a file from the Pixelblaze using the HTTP API.

        Args:
            fileName (str): The pathname (as returned from `getFileList`) of the file to be downloaded.

        Returns:
            bytes: The contents of the file.
        """
        with requests.get(self.getUrl(fileName), proxies=self.proxyDict) as rGet:
            if rGet.status_code not in [200, 404]:
                rGet.raise_for_status()
            if rGet.status_code != 200: return None
            return rGet.content

    def putFile(self, fileName: str, fileContents: bytes) -> bool:
        """Uploads a file to the Pixelblaze using the HTTP API.

        Args:
            fileName (str): The pathname at which to store the file.
            fileContents (bytes): The data to store in the file.

        Returns:
            bool: True if the file was successfully stored; False otherwise.
        """
        fileData = {'data': (fileName, fileContents)}
        with requests.post(self.getUrl("edit"), files=fileData, proxies=self.proxyDict) as rPost:
            if rPost.status_code != 200:
                rPost.raise_for_status()
                return False
        return True

    def deleteFile(self, fileName: str) -> bool:
        """Deletes a file from this Pixelblaze using the HTTP API.

        Args:
            fileName (str): The pathname (as returned from `getFileList`) of the file to be deleted.

        Returns:
            bool: True if the file was successfully stored; False otherwise.
        """
        with requests.get(self.getUrl(f"delete?path={fileName}"), proxies=self.proxyDict) as rFile:
            if rFile.status_code not in [200, 404]:
                rFile.raise_for_status()
                return False
        return True

    # --- GLOBAL functions: RENDERER STATISTICS:

    def getStatistics(self) -> dict:
        """Grab one of the statistical packets that Pixelblaze sends every second.

        Returns:
            dict: the JSON message received from the Pixelblaze.
        """
        self.setSendPreviewFrames(True)  # Make sure the Pixelblaze will send something.
        while True:
            if not self.latestStats is None: return json.loads(self.latestStats)
            ignored = self.wsReceive(binaryMessageType=self.messageTypes.specialStats)

    def setSendPreviewFrames(self, doUpdates: bool):
        """Set whether or not the Pixelblaze sends pattern preview frames.

        Args:
            doUpdates (bool): True sends preview frames, False stops.
        """
        assert type(doUpdates) is bool
        if doUpdates is True:
            response = self.messageTypes.previewFrame
        else:
            response = None
        self.wsSendJson({"sendUpdates": doUpdates}, expectedResponse=response)

    def getPreviewFrame(self) -> bytes:
        """Grab one of the preview frames that Pixelblaze sends after every render cycle.

        Returns:
            bytes: a collection of bytes representing `pixelCount` tuples containing the (R, G, B) values for each pixel in the pattern preview.
        """
        oldTimeout = self.ws.gettimeout()
        self.ws.settimeout(2 * self.default_recv_timeout)
        response = self.wsReceive(binaryMessageType=self.messageTypes.previewFrame)
        self.ws.settimeout(oldTimeout)
        return response

    # --- GLOBAL functions: RENDERER STATISTICS: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getFPS(self, savedStatistics: dict = None) -> float:
        """Return the speed (in Frames per Second) of the pattern rendering.

        Args:
            savedStatistics (dict, optional): If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None.

        Returns:
            int: The pattern speed in FPS, as reported in a Pixelblaze statistics message.
        """
        if savedStatistics is None: savedStatistics = self.getStatistics()
        return savedStatistics.get('fps')

    def getUptime(self, savedStatistics: dict = None) -> int:
        """Return the uptime (in seconds) of the Pixelblaze.

        Args:
            savedStatistics (dict, optional): If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None.

        Returns:
            int: The uptime in seconds, as reported in a Pixelblaze statistics message.
        """
        if savedStatistics is None: savedStatistics = self.getStatistics()
        return savedStatistics.get('uptime')

    def getStorageUsed(self, savedStatistics: dict = None) -> int:
        """Return the amount of Flash storage used on the Pixelblaze.

        Args:
            savedStatistics (dict, optional): If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None.

        Returns:
            int: The used storage in bytes, as reported in a Pixelblaze statistics message.
        """
        if savedStatistics is None: savedStatistics = self.getStatistics()
        return savedStatistics.get('storageUsed')

    def getStorageSize(self, savedStatistics: dict = None) -> int:
        """Return the available Flash storage on the Pixelblaze.

        Args:
            savedStatistics (dict, optional): If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None.

        Returns:
            int: The available storage in bytes, as reported in a Pixelblaze statistics message.
        """
        if savedStatistics is None: savedStatistics = self.getStatistics()
        return savedStatistics.get('storageSize')

    def getBeat(self, savedStatistics: dict = None) -> dict:
        """Returns the tempo the Pixelblaze is currently tracking from sound (v4 firmware).

        Args:
            savedStatistics (dict, optional): If provided, extracts the value from the results of a previous call to `getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew. Defaults to None.

        Returns:
            dict: The tempo estimate, with "periodMs", "phaseMs" and "confidence", or None while the Pixelblaze reports no tempo or the firmware has no tempo tracking.
        """
        if savedStatistics is None: savedStatistics = self.getStatistics()
        return savedStatistics.get('beat')

    # --- GLOBAL functions: CONTROLS (available on all tabs):

    def setBrightnessSlider(self, brightness: float, *, saveToFlash: bool = False):
        """Set the value of the UI brightness slider.

        Args:
            brightness (float): A floating-point value between 0.0 and 1.0.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"brightness": self._clamp(brightness, 0, 1), "save": saveToFlash}, expectedResponse=None)

    def setPower(self, powerOn: bool):
        """Turns the output on or off, like the power button in the webUI (v4 firmware).

        The power state is never saved; it is always on after a reboot. Turning on may raise a brightness
        of zero to a minimum level, and may override the auto-off schedule until its next transition. The
        Pixelblaze answers with a frame carrying brightness, power and brightnessOverride.

        Args:
            powerOn (bool): True for on, False for off.
        """
        self.wsSendJson({"power": 1 if powerOn else 0}, expectedResponse=None)

    # --- GLOBAL functions: CONTROLS: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings from the Pixelblaze anew."""

    def getBrightnessSlider(self, configSettings: dict = None) -> float:
        """Get the value of the UI brightness slider.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            float: A floating-point value between 0.0 and 1.0.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('brightness')

    def getPower(self, configSettings: dict = None) -> bool:
        """Returns whether the output is on.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: True if the output is on. Firmware that has no power state reports a nonzero brightness as on.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        power = configSettings.get('power')
        if power is None: power = configSettings.get('brightness', 0) != 0
        return bool(power)

    # --- PATTERNS tab: SEQUENCER section

    class sequencerModes(IntEnum):
        Off = 0
        ShuffleAll = 1
        Playlist = 2

    def setSequencerMode(self, sequencerMode: sequencerModes, *, saveToFlash: bool = False):
        """Sets the sequencer mode to one of the available sequencerModes (Off, ShuffleAll, or Playlist).

        Args:
            sequencerMode (enum): The desired sequencer mode.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"sequencerMode": sequencerMode, "save": saveToFlash}, expectedResponse=None)

    def setSequencerState(self, sequencerState: bool, saveToFlash: bool = False):
        """Set the run state of the sequencer.

        Args:
            sequencerState (bool): A boolean value determining whether or not the sequencer should run.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"runSequencer": sequencerState}, expectedResponse=None)

    # --- PATTERNS tab: SEQUENCER section: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getSequencerMode(self, configSequencer: dict = None) -> sequencerModes:
        """Gets the current sequencer mode.

        Args:
            configSequencer (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None.

        Returns:
            sequencerModes: The sequencerMode.
        """
        if configSequencer is None: configSequencer = self.getConfigSequencer()
        return configSequencer.get('sequencerMode')

    def getSequencerState(self, configSequencer: dict = None) -> bool:
        """Gets the current sequencer run state.

        Args:
            configSequencer (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: True if the sequencer is running; False otherwise.
        """
        if configSequencer is None: configSequencer = self.getConfigSequencer()
        return configSequencer.get('runSequencer')

    # --- PATTERNS tab: SEQUENCER section: SHUFFLE ALL mode

    def playSequencer(self, *, saveToFlash: bool = False):
        """Mimics the 'Play' button in the UI. Starts the pattern sequencer,
        the consequences of which will vary depending upon the sequencerMode.

        Args:
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.setSequencerState(True, saveToFlash)

    def pauseSequencer(self, *, saveToFlash: bool = False):
        """Mimics the 'Pause' button in the UI.  Pauses the pattern sequencer,
        without changing the current position in the shuffle or playlist.
        Has no effect if the sequencer is not currently running.

        Args:
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.setSequencerState(False, saveToFlash)

    def nextSequencer(self, *, saveToFlash: bool = False):
        """Mimics the 'Next' button in the UI.  If the sequencerMode is ShuffleAll or Playlist, advances the pattern sequencer to the next pattern.

        Args:
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"nextProgram": True, "save": saveToFlash}, expectedResponse=None)

    def setSequencerShuffleTime(self, nMillis: int, *, saveToFlash: bool = False):
        """Sets the time the Pixelblaze's sequencer will run each pattern before switching to the next.

        Args:
            nMillis (int): The number of milliseconds to play each pattern.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"sequenceTimer": nMillis / 1000, "save": saveToFlash}, expectedResponse=None)

    def setTransitionDuration(self, nMillis: int, *, saveToFlash: bool = False):
        """Sets the transition duration between patterns, whatever moved the sequencer on (v3 and later). The webUI labels it "Seconds of crossfade between patterns".

        Args:
            nMillis (int): The transition duration in milliseconds.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"transitionDuration": nMillis / 1000, "save": saveToFlash}, expectedResponse=None)

    # --- PATTERNS tab: SEQUENCER section: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getSequencerShuffleTime(self, configSequencer: dict = None) -> int:
        """Gets the time the Pixelblaze's sequencer will run each pattern before switching to the next.

        Args:
            configSequencer (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The number of milliseconds to play each pattern.
        """
        if configSequencer is None: configSequencer = self.getConfigSettings()
        return Pixelblaze._secondsToMillis(configSequencer.get("sequenceTimer"))

    def getTransitionDuration(self, configSettings: dict = None) -> int:
        """Gets the transition duration between patterns (v3 and later).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The transition duration in milliseconds, or None on firmware without the setting.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return Pixelblaze._secondsToMillis(configSettings.get('transitionDuration'))

    # --- PATTERNS tab: SEQUENCER section: PLAYLIST mode

    def getSequencerPlaylist(self, playlistId: str = "_defaultplaylist_"):
        """Fetches the specified playlist.  At the moment, only the default playlist is supported by the Pixelblaze.

        Args:
            playlistId (str, optional): The name of the playlist (for future enhancement; currently only '_defaultplaylist_' is supported). Defaults to "_defaultplaylist_".

        Returns:
            dict: The contents of the playlist.
        """
        return json.loads(self.wsSendJson({"getPlaylist": playlistId}, expectedResponse="playlist"))

    def setSequencerPlaylist(self, playlistContents: dict, playlistId: str = "_defaultplaylist_", *, saveToFlash: bool = False):
        """Replaces the entire contents of the specified playlist.  At the moment, only the default playlist is supported by the Pixelblaze.

        Args:
            playlistContents (dict): The new playlist contents.
            playlistId (str, optional): The name of the playlist (for future enhancement; currently only '_defaultplaylist_' is supported). Defaults to "_defaultplaylist_".
            saveToFlash (bool, optional): If True, adds an outer `save: true` so the firmware writes the playlist to `/l/<playlistId>` (persists across reboots). Defaults to False (RAM-only — lost on reboot).
        """
        self.latestSequencer = None  # clear cache to force refresh
        payload = dict(playlistContents)
        if saveToFlash:
            payload['save'] = True
        ignored = self.wsSendJson(payload, expectedResponse=None)

    def addToSequencerPlaylist(self, playlistContents: dict, *, patternId: str, duration: int) -> dict:
        """Appends a new entry to the specified playlist.

        Args:
            patternId (str): The patternId of the pattern to be played.
            duration (int): The number of milliseconds to play the pattern.
            playlistContents (dict): The results of a previous call to `getSequencerPlaylist`.

        Returns:
            dict: The updated playlist, which can then be sent back to the Pixelblaze with `setSequencerPlaylist`.
        """
        playlistContents.get('playlist').get('items').append({'id': patternId, 'ms': duration})
        return playlistContents

    def setPlaylistPosition(self, position: int):
        """Plays the playlist item at the given index, as clicking it in the webUI does. The Pixelblaze has no "previous" command; the webUI steps back by sending the previous index.

        Args:
            position (int): The zero-based index of the playlist item to play.
        """
        self.latestSequencer = None
        self.wsSendJson({"playlist": {"position": position}}, expectedResponse=None)

    # --- PATTERNS tab: SAVED PATTERNS section

    def getPatternList(self, forceRefresh: bool = False) -> dict:
        """Returns a list of all the patterns saved on the Pixelblaze.

        Normally reads from the cached pattern list, which is refreshed every 10 minutes by default. To change the cache refresh interval, call setCacheRefreshTime(seconds).

        Args:
            forceRefresh (bool, optional): Forces a refresh of the cached patternList. Defaults to False.

        Returns:
            dict: A dictionary of the patterns stored on the Pixelblaze, where the patternId is the key and the patternName is the value.
        """
        if forceRefresh is True or ((self._time_in_millis() - self.cacheRefreshTime) > self.cacheRefreshInterval):
            # Update the patternList cache.
            newPatternCache = dict()
            oldTimeout = self.ws.gettimeout()
            self.ws.settimeout(3 * self.default_recv_timeout)
            response = self.wsSendJson({"listPrograms": True}, expectedResponse=self.messageTypes.getProgramList)
            self.ws.settimeout(oldTimeout)
            if response is not None:
                for pattern in [m.split("\t") for m in response.decode("utf-8").split("\n")]:
                    if len(pattern) == 2:
                        newPatternCache[pattern[0]] = pattern[1]
                self.patternCache = newPatternCache
            self.cacheRefreshTime = self._time_in_millis()

        # Return the cached list.
        return self.patternCache

    def setActivePattern(self, patternId: str, *, saveToFlash: bool = False):
        """Sets the active pattern.

        Args:
            patternId (str): The patternId of the desired pattern.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        """Functionality changed."""
        if len(patternId) != 17: self.__printDeprecationMessage(self.deprecationReasons.functionalityChanged,
                                                                "setActivePattern(name_or_id)",
                                                                "setActivePattern(id)/setActivePatternByName(name")
        self.wsSendJson({"activeProgramId": patternId, "save": saveToFlash}, expectedResponse="activeProgram")

    def reloadActivePattern(self):
        """Restarts the pattern that is already running.

        The firmware decides where a pattern's sensor globals (`frequencyData`,
        `energyAverage`, `light`, ...) come from when the pattern loads. A
        pattern that started before remote sensor data began arriving keeps
        using its own simulated values until it is reloaded, so a host
        streaming sensor data with [`SensorSender`](#class-sensorsender) should
        call this once the frames are flowing. Verified on firmware 3.70.

        Does nothing if no pattern is active.
        """
        patternId = self.getActivePattern()
        if patternId: self.setActivePattern(patternId)

    def getPatternAsEpe(self, patternId: str) -> str:
        """Convert a stored pattern into an exportable, portable JSON format (which then needs to be saved by the caller).

        Args:
            patternId (str): The patternId of the desired pattern.

        Returns:
            str: The exported pattern as a JSON dictionary.
        """
        # Request the pattern elements from the Pixelblaze and combine them into an EPE.
        epe = {
            'name': self.getPatternList(forceRefresh=True).get(patternId, "Unknown Pattern"),
            'id': patternId,
            'sources': json.loads(self.getPatternSourceCode(patternId)),
            'preview': base64.b64encode(self.getPreviewImage(patternId)).decode('UTF-8')
        }
        return json.dumps(epe, indent=2)

    def deletePattern(self, patternId: str):
        """Delete a pattern saved on the Pixelblaze.

        Args:
            patternId (str): The patternId of the desired pattern.
        """
        self.wsSendJson({"deleteProgram": patternId}, expectedResponse=None)

    def getPreviewImage(self, patternId: str) -> bytes:
        """Gets the preview image (a JPEG with 150 iterations of the pattern) saved within a pattern.

        Args:
            patternId (str): The patternId of the desired pattern.

        Returns:
            bytes: A JPEG image in which each column represents a particular LED and each row represents an iteration of the pattern.
        """
        # An image that an earlier request asked for can still arrive, so wait for the one with this id.
        image = self.wsSendJson({"getPreviewImg": patternId}, expectedResponse=self.messageTypes.previewImage)
        while image is not None and self.latestPreviewImageId != patternId:
            image = self.wsReceive(binaryMessageType=self.messageTypes.previewImage)
        return image

    def getActiveVariables(self) -> dict:
        """Gets the names and values of all variables exported by the current pattern.

        Returns:
            dict: A dictionary containing all the variables exported by the active pattern, with variableName as the key and variableValue as the value.
        """
        return json.loads(self.wsSendJson({"getVars": True}, expectedResponse="vars")).get('vars')

    def setActiveVariables(self, dictVariables: dict):
        """Sets the values of one or more variables exported by the current pattern.

        Variables not present in the current pattern are ignored.

        Args:
            dictVariables: A dictionary containing the variables to be set, with variableName as the key and variableValue as the value.
        """
        self.wsSendJson({"setVars": dictVariables}, expectedResponse=None)

    def setActiveControls(self, dictControls: dict, *, saveToFlash: bool = False):
        """Sets the value of one or more UI controls exported from the active pattern.

        Args:
            dictControls (dict): A dictionary containing the values to be set, with controlName as the key and controlValue as the value.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"setControls": dictControls, "save": saveToFlash}, expectedResponse="ack")

    # --- PATTERNS tab: SAVED PATTERNS section: convenience functions
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getActivePattern(self, configSequencer: dict = None) -> str:
        """Returns the ID of the pattern currently running on the Pixelblaze.

        Args:
            configSequencer (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None.

        Returns:
            str: The patternId of the current pattern, if any; otherwise an empty string.
        """
        if configSequencer is None: configSequencer = self.getConfigSequencer()
        return configSequencer.get('activeProgram').get('activeProgramId', '')

    def getActiveControls(self, configSequencer: dict = None) -> dict:
        """Returns the collection of controls for the pattern currently running on the Pixelblaze.

        If there are no controls or no pattern has been set, returns an empty dictionary.

        Args:
            configSequencer (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None.

        Returns:
            dict: A dictionary containing the control names and values, with controlName as the key and controlValue as the value.
        """
        if configSequencer is None: configSequencer = self.getConfigSequencer()
        return configSequencer.get('activeProgram', {}).get('controls', {})

    # --- EDIT tab:

    def getPatternControls(self, patternId: str) -> dict:
        """Returns the name and value of any UI controls exported by the specified pattern.

        Args:
            patternId (str): The patternId of the pattern.

        Returns:
            dict: A dictionary containing the control names and values, with controlName as the key and controlValue as the value.
        """
        response = self.wsSendJson({"getControls": patternId}, expectedResponse="controls")
        if not response is None: return json.loads(response)
        return None

    def getPatternSourceCode(self, patternId: str) -> str:
        """Gets the sourceCode of a saved pattern from the Pixelblaze.

        Args:
            patternId (str): The patternId of the desired pattern.

        Returns:
            str: A string representation of a JSON dictionary containing the pattern source code.
        """
        sources = self.wsSendJson({"getSources": patternId}, expectedResponse=self.messageTypes.getSourceCode)
        if sources is not None: return Pixelblaze._decompress_from_uint8array(sources)
        return None

    def compilePattern(self, patternCode: str, allow_cache: bool = False) -> bytes:
        """Compiles pattern sourcecode into a bytecode blob.

        v2/v3 firmware serves version-specific compiler fragments that this method scrapes,
        evals, and packs into a bytecode blob in Python. v4+ firmware serves a self-contained
        compiler bundle whose `window.compile` returns the complete payload; that path does no
        Python-side packing.

        The compiler is downloaded once and kept in memory for as long as this object finds the same
        firmware version.

        Args:
            patternCode (str): The PBscript sourcecode of the pattern.
            allow_cache (bool): If True, also keep the compiler in a file, so that a later run of the program does not download it again. The file is named for the firmware version. Defaults to False.

        Returns:
            bytes: a compiled blob of bytecode, ready to send to the Pixelblaze using `sendPatternToRenderer()`.
        """

        def _get_compiler_cache_dir():
            """Get the compiler cache directory."""
            import sys
            if sys.platform == 'win32':
                cache_dir = pathlib.Path.home() / 'AppData' / 'Local' / 'pixelblaze' / 'compiler_cache'
            else:
                cache_dir = pathlib.Path.home() / '.config' / 'pixelblaze' / 'compiler_cache'
            cache_dir.mkdir(parents=True, exist_ok=True)
            return cache_dir

        # A cache file holds the compiler as the adapters below cut it from the webUI, without the shim.
        # "<version>.js" is the name that earlier releases use for a file that also holds their shim, and
        # neither kind of file works with the other release. The different name keeps them apart.
        def _get_cache_file(version: str):
            """Get the cache file for a specific version, or None if the version cannot be a file name."""
            # The version comes from the Pixelblaze, so it names a file only when it has no character
            # that could lead out of the cache directory.
            if re.fullmatch(r"[0-9][0-9A-Za-z._-]*", str(version)) is None: return None
            return _get_compiler_cache_dir() / f"{version}.compiler.js"

        def _get_cached_compiler(version: str):
            """Get cached compiler code for a specific version."""
            try:
                cache_file = _get_cache_file(version)
                if cache_file is not None and cache_file.exists():
                    return cache_file.read_text(encoding="utf-8") or None  # an empty file is a write that failed
            except Exception:
                pass
            return None

        def _cache_compiler(version: str, compiler_code: str):
            """Cache compiler code for future use."""
            try:
                cache_file = _get_cache_file(version)
                if cache_file is not None: cache_file.write_text(compiler_code, encoding="utf-8")
            except Exception:
                pass

        # Firmware-dependent adapters.
        def getSubstring(text: str, startValue: str, endValue: str):
            start = text.index(startValue)
            finish = text.index(endValue, start)
            return text[start:finish]

        def extractCompiler(webUI: str):
            # Search through the script blocks to find the compiler module.
            while len(webUI) > 0:
                before, during, after = webUI.partition("<script>")
                script, during, webUI = after.partition("</script>")
                # Find the compiler.
                if script.find("window.compile") != -1:
                    return script

        # The entry point called from Python, appended to the compiler scraped from the webUI. v2/v3 compilers
        # return a program that is packed into bytecode below.
        legacyShim = """
            const compilePattern = (src) => {
                try {
                    compilerOptions = { predefinedGlobals: predefinedGlobals, extendedOperators: extendedOperators, constants: constants }
                    program = window.compile(src, compilerOptions);

                    //  Get rid of a few recursive properties that inhibit serialization.
                    delete program.parent; delete program.breaks; delete program.continues; delete program.placeholders; delete program.placeholder;
                    program.blocks.forEach(function (v) { delete v.parent; delete v.breaks; delete v.continues; delete v.placeholders; delete v.placeholder; });
                    program.sourceBits.forEach(function (v) { delete v.short; v.start = {}; v.end = {}; });
                    program.sourceBits.forEach(function (v) { if (v.loc != null) for (const [key, value] of Object.entries(v.loc.start)) { v.start[key] = value; } });
                    program.sourceBits.forEach(function (v) { if (v.loc != null) for (const [key, value] of Object.entries(v.loc.end)) { v.end[key] = value; } });
                    program.sourceBits.forEach(function (v) { delete v.loc; });

                    //  Rearrange a few properties for easier access from Python.
                    function surfaceList(list) { temp = Object.keys(list).reduce(function (r, k) { return r.concat(list[k]); }, []); return temp; }
                    program.exports = surfaceList(program.exports);
                    program.identifiers = surfaceList(program.identifiers);
                    program.blocks.forEach(function (v) { v.identifiers = surfaceList(v.identifiers); })

                    return { "status": "OK", "program": program }
                }
                catch (ex) {
                    return { "status": ex.description + " at line " + ex.lineNumber.toString() + " column " + ex.column.toString(), "program": {} }
                }
            }
            """

        # v4 compilers return the finished payload. MiniRacer cannot marshal a Uint8Array, so it crosses as a plain int array.
        v4Shim = """
            const compilePattern = (src) => {
                try {
                    var outcome = window.compile(src);
                }
                catch (ex) {
                    return { "status": String((ex && ex.message) || ex) }
                }
                if (outcome && outcome.program) {
                    return { "status": "OK", "bytes": Array.from(outcome.program.bytes) }
                }
                var err = (outcome && outcome.error) || {};
                var where = err.line === undefined ? "" : " at line " + err.line + " column " + err.column;
                return { "status": (err.message || "compilation failed") + where }
            }
            """

        # V8 as embedded by py_mini_racer omits the Encoding spec globals the v4 bundle relies on;
        # this UTF-8 shim stands in for them and is a no-op wherever the runtime already has them.
        v4TextCodecPolyfill = """
            if (typeof TextEncoder === 'undefined') {
                globalThis.TextEncoder = function TextEncoder() {};
                globalThis.TextEncoder.prototype.encode = function (str) {
                    str = String(str);
                    var bytes = [];
                    for (var i = 0; i < str.length; i++) {
                        var code = str.charCodeAt(i);
                        if (code < 0x80) {
                            bytes.push(code);
                        } else if (code < 0x800) {
                            bytes.push(0xc0 | (code >> 6), 0x80 | (code & 0x3f));
                        } else if (code >= 0xd800 && code <= 0xdbff && i + 1 < str.length) {
                            var next = str.charCodeAt(i + 1);
                            if (next >= 0xdc00 && next <= 0xdfff) {
                                var cp = 0x10000 + ((code - 0xd800) << 10) + (next - 0xdc00);
                                bytes.push(0xf0 | (cp >> 18), 0x80 | ((cp >> 12) & 0x3f),
                                           0x80 | ((cp >> 6) & 0x3f), 0x80 | (cp & 0x3f));
                                i++;
                                continue;
                            }
                            bytes.push(0xe0 | (code >> 12), 0x80 | ((code >> 6) & 0x3f), 0x80 | (code & 0x3f));
                        } else {
                            bytes.push(0xe0 | (code >> 12), 0x80 | ((code >> 6) & 0x3f), 0x80 | (code & 0x3f));
                        }
                    }
                    return new Uint8Array(bytes);
                };
            }
            if (typeof TextDecoder === 'undefined') {
                globalThis.TextDecoder = function TextDecoder() {};
                globalThis.TextDecoder.prototype.decode = function (buf) {
                    var bytes = buf instanceof Uint8Array ? buf : new Uint8Array(buf ? (buf.buffer || buf) : []);
                    var out = '';
                    var i = 0;
                    while (i < bytes.length) {
                        var b = bytes[i++];
                        if (b < 0x80) {
                            out += String.fromCharCode(b);
                        } else if (b >= 0xc0 && b < 0xe0) {
                            out += String.fromCharCode(((b & 0x1f) << 6) | (bytes[i++] & 0x3f));
                        } else if (b >= 0xe0 && b < 0xf0) {
                            out += String.fromCharCode(((b & 0x0f) << 12) | ((bytes[i++] & 0x3f) << 6) | (bytes[i++] & 0x3f));
                        } else {
                            var cp = ((b & 0x07) << 18) | ((bytes[i++] & 0x3f) << 12) |
                                     ((bytes[i++] & 0x3f) << 6) | (bytes[i++] & 0x3f);
                            cp -= 0x10000;
                            out += String.fromCharCode(0xd800 + (cp >> 10), 0xdc00 + (cp & 0x3ff));
                        }
                    }
                    return out;
                };
            }
            """

        def v2Adapter(webUI: str):
            # Extract the model-dependent constants from the webUI.
            components = {}
            components["hardwareVariant"] = ""
            components["extendedOperators"] = getSubstring(webUI, "extendedOperators={", ",constants=")
            components["constants"] = getSubstring(webUI, "constants=", ",lastErrorMarkers=[],")
            components["compiler"] = extractCompiler(webUI)
            return components

        def v3AdapterV1(webUI: str):
            # Extract the model-dependent constants from the webUI.
            components = {}
            components["hardwareVariant"] = getSubstring(webUI, "var hardwareVariant=", ",")
            components["extendedOperators"] = getSubstring(webUI, "extendedOperators={", "var constants;")
            components["constants"] = getSubstring(webUI, "var constants;", "var lastErrorMarkers=[],")
            components["compiler"] = extractCompiler(webUI)
            return components

        def v3AdapterV2(webUI: str):
            # Extract the model-dependent constants from the webUI.
            components = {}
            components["hardwareVariant"] = getSubstring(webUI, "var hardwareVariant=", "$('")
            components["extendedOperators"] = getSubstring(webUI, "extendedOperators={", "var constants;")
            components["constants"] = getSubstring(webUI, "var constants;", "var lastErrorMarkers=[],")
            components["compiler"] = extractCompiler(webUI)
            return components

        ",[])"

        def v3AdapterV3(webUI: str):
            # Extract the model-dependent constants from the webUI.
            components = {}
            components["hardwareVariant"] = "var " + getSubstring(webUI, "hardwareVariant=", ",varWatcherPoller") + ";"
            components["extendedOperators"] = getSubstring(webUI, "extendedOperators={", ",lastErrorMarkers=") + ";"
            components["constants"] = "var constants;" + getSubstring(webUI, '"ESP8266"===hardwareVariant&&',
                                                                      ",[])") + ";"
            components["compiler"] = extractCompiler(webUI) + ";"
            return components

        def v4Adapter(webUI: str):
            # v4 serves one self-contained compiler bundle in a <script id="compiler"> block.
            components = {}
            components["hardwareVariant"] = ""
            components["extendedOperators"] = ""
            components["constants"] = ""
            marker = '<script id="compiler">'
            start = webUI.find(marker)
            if start == -1:
                raise ValueError("Compilation error: the served page has no <script id=\"compiler\"> block.")
            start += len(marker)
            components["compiler"] = webUI[start:webUI.index("</script>", start)]
            return components

        # Determine which adapter to use based on the firmware version.
        def getAdapter(version: tuple):
            # print("Version is: ", version)
            if version >= (4, 0):
                return v4Adapter
            elif version < (3, 0):
                # print("Using v2Adapter")
                return v2Adapter
            elif version <= (3, 20):
                # print("Using v3AdapterV1")
                return v3AdapterV1
            elif version <= (3, 40):
                # print("Using v3AdapterV2")
                return v3AdapterV2
            else:
                # print("Using v3AdapterV3")
                return v3AdapterV3

        # The compiler is kept in memory. The file cache is for a program that runs for a short time, such
        # as a command line tool, and is used only when the caller allows it.
        version = self.getVersion()
        compiler = self.latestCompiler[1] if self.latestCompiler[0] == version else None
        cached = _get_cached_compiler(version) if allow_cache else None
        if compiler is None: compiler = cached

        if compiler is None:
            # Download the webUI from the Pixelblaze and extract the pieces we need for compilation.
            webUI = gzip.decompress(self.getFile("/index.html.gz")).decode('utf-8-sig')
            # DEBUG BLOCK -- REMOVE BEFORE COMMITTING
            # print(webUI.encode('utf-8-sig'))
            # quit(0)
            # DEBUG BLOCK -- REMOVE BEFORE COMMITTING
            components = getAdapter(self._versionMajorMinor())(webUI)
            # print("Hardware Variant: ", components["hardwareVariant"].encode('utf-8-sig'))
            # print("Constants: ", components["constants"].encode('utf-8'))
            # print("Extended Operators: ", components["extendedOperators"].encode('utf-8'))
            # print("Compiler: ", components["compiler"].encode('utf-8-sig'))

            # Build up the compiler from bits and pieces. The shim is not one of them, so that a cached
            # compiler does not keep the shim of the release that cached it.
            compiler = components["hardwareVariant"] + '\n' + components["constants"] + '\n' + \
                       components["extendedOperators"] + '\n' + components["compiler"]

        # Load the compiler into the interpreter, between the parts that belong to this library.
        polyfill, shim = (v4TextCodecPolyfill, v4Shim) if self.getVersionMajor() >= 4 else ("", legacyShim)
        ctx = MiniRacer()
        ctx.eval('window = {};\nvar predefinedGlobals = ["pixelCount"];\n' + polyfill + '\n' + compiler + '\n' + shim)

        # Cache the compiler for future use, now that it has loaded. The file is written only if caching is enabled.
        self.latestCompiler = (version, compiler)
        if allow_cache and cached is None:
            _cache_compiler(version, compiler)

        # Use the interpreter to run the compiler to convert the sourcecode into the bytecode.
        # set up MiniRacer to give detailed error messages

        result = ctx.call("compilePattern", patternCode)
        if result["status"] != "OK":
            raise ValueError(f'Compilation error: {result["status"]}')

        # A v4 compiler returns the finished payload.
        if "bytes" in result: return bytes(result["bytes"])

        # Build the results into a bytecode packet.
        program = result["program"]

        # We first need to build the EXPORTS table to determine its size.
        exportSize = 0
        for symbol in program["exports"]: exportSize += 4 + len(symbol["name"]) + 1

        # First DWORD is the size in bytes of the OPCODES section.
        bytecode = int.to_bytes(4 * len(program["compiled"]), 4, "little")

        # Second DWORD is the size in bytes of the EXPORTS section.
        bytecode += int.to_bytes(exportSize, 4, "little")

        # Then come the OPCODES themselves...
        for opcode in program["compiled"]:
            bytecode += int.to_bytes(opcode, 4, "little", signed=True)

        # ...And finally the EXPORTS.
        for symbol in program["exports"]:
            bytecode += int.to_bytes(symbol["address"], 4, "little")
            bytecode += bytes(symbol["name"], "ascii") + int.to_bytes(0, 1, "little")

        # save flag.  (apparently new with v3.5-ish firmware
        # bytecode += int.to_bytes(0, 1, "little")

        # Return the completed bytecode blob.
        return bytecode

    # --- EDIT tab: pattern id and encoding helpers

    _pattern_id_chars = "23456789ABCDEFGHJKLMNPQRSTWXYZabcdefghijkmnopqrstuvwxyz"

    def makeId(self):
        # build a 17-character ID consisting of characters from the list above
        return ''.join(random.choice(Pixelblaze._pattern_id_chars) for _ in range(17))
    
    @staticmethod
    def isPatternId(id: str):
        return len(id) == 17 and all(c in Pixelblaze._pattern_id_chars for c in id)

    @staticmethod
    def _compress_to_uint8array(text: str) -> bytes:
        """Compress text and encode as Uint8Array format (matching JavaScript LZString.compressToUint8Array)."""
        compressed_str = lzstring.LZString.compress(text) or ""
        return b''.join(
            (ord(c) >> 8).to_bytes(1, 'big') + (ord(c) & 0xFF).to_bytes(1, 'big')
            for c in compressed_str
        )

    @staticmethod
    def _decompress_from_uint8array(data: bytes) -> str:
        """Decompress from Uint8Array format (matching JavaScript LZString.decompressFromUint8Array)."""
        if data is None or len(data) == 0:
            return ""
        # Convert byte pairs back to 16-bit characters
        compressed_str = ''.join(
            chr((data[i] << 8) | data[i + 1])
            for i in range(0, len(data), 2)
        )
        return lzstring.LZString.decompress(compressed_str) or ""

    def calculate_crc32(self, data):
        return binascii.crc32(data) & 0xffffffff

    def sendPatternToRenderer(self, bytecode: bytes, controls: dict = {}):
        """Sends a blob of bytecode and a JSON dictionary of UI controls to the Renderer. Mimics the actions of the webUI code editor.

        Args:
            bytecode (bytes): A valid blob of bytecode as generated by the Editor tab in the Pixelblaze webUI.
            controls (dict, optional): a dictionary of UI controls exported by the pattern, with controlName as the key and controlValue as the value. Defaults to {}.
        """
        # NOTE: crc may only be needed for v3.5+ firmware, but doesn't seem to hurt other versions
        crcVal = self.calculate_crc32(bytecode)
        self.wsSendJson(
            {"pause": True, "setCode": {"size": len(bytecode), "crc": crcVal, "name": "", "id": self.makeId()}},
            expectedResponse="ack")
        self.wsSendBinary(self.messageTypes.putByteCode, bytecode, expectedResponse="ack")
        time.sleep(0.25)
        self.wsSendJson({"setControls": controls}, expectedResponse="ack")
        self.wsSendJson({"pause": False}, expectedResponse="ack")
        time.sleep(0.25)

    def savePattern(self, *, previewImage: bytes, sourceCode: str, name: str, id: str = None, allowCache: bool = False) -> str:
        """Saves a new pattern to the Pixelblaze. Mimics the effects of the 'Save' button in the Web UI.

        Args:
            previewImage (bytes): A JPEG image preview.
            sourceCode (str): The raw pattern source code (e.g. "export function render...").
            name (str): The name of the pattern.
            patternId (str, optional): The 17-character ID to use. If None, one will be generated.
        """
        if id is None:
            id = self.makeId()
        
        byteCode = self.compilePattern(sourceCode, allowCache)
        pbp = PBP.fromComponents(
            patternId=id,
            name=name,
            previewImage=previewImage,
            byteCode=byteCode,
            sourceCode=sourceCode,
            version=self.getProgramFileVersion()
        )

        pbp.toPixelblaze(self)
        return id

        

    # --- MAPPER tab: Pixelmap settings

    def getMapFunction(self) -> str:
        """Returns the mapFunction text used to populate the Mapper tab in the Pixelblaze UI.

        Returns:
            str: The text of the mapFunction.
        """
        result = self.getFile("/pixelmap.txt")
        return result.decode('utf-8') if result else None

    def setMapCoordinates(self, mapCoordinates: list) -> bool:
        """Sets raw coordinates for the map

        Note that setting the coordinates also compiles and updates the mapData
        used by the Pixelblaze.

        Args:
            mapCoordinates (list): A list-of-lists containing the map coordinates

        Returns:
            bool: True if the function text was successfully saved; otherwise False.
        """
        mapData = self.createMapData(mapCoordinates)
        # The Mapper tab reads the text as JSON, so numpy values are written as plain numbers. A zero-length
        # upload leaves no file on the Pixelblaze, so an empty map is saved as a space.
        mapFunction = json.dumps(mapCoordinates, default=lambda value: value.tolist()) if len(mapCoordinates) > 0 else " "
        result = self.putFile('/pixelmap.txt', mapFunction)
        self.putFile('/pixelmap.dat', mapData)
        self.setMapData(mapData)
        return result

    def setMapFunction(self, mapFunction: str) -> bool:
        """Sets the mapFunction text used to populate the Mapper tab in the Pixelblaze UI.

        Note that setting the map function also compiles and updates the mapData
        used by the Pixelblaze.

        Args:
            mapFunction (str): The text of the mapFunction.

        Returns:
            bool: True if the function text was successfully saved; otherwise False.
        """
        # Call the mapping function and get the pixelmap. The text is assigned to a variable first, as the Mapper tab
        # does, so it can be an arrow function and can end with a semicolon or a comment.
        configSettings = self.getConfigSettings()
        ctx = MiniRacer()
        ctx.eval("var map = " + mapFunction + "\n;")
        mapCoordinates = ctx.call("map", self.getPixelCount(configSettings))
        mapData = self.createMapData(mapCoordinates, mapperFit=self.getMapperFit(configSettings) or self.mapperFits.Fill)
        result = self.putFile('/pixelmap.txt', mapFunction)
        self.putFile('/pixelmap.dat', mapData)
        self.setMapData(mapData)
        return result

    class mapperFits(IntEnum):
        """How the Mapper tab scales a map: Fill stretches each dimension on its own to fill the world; Contain keeps the map's proportions and centers it, sized to its largest dimension."""
        Fill = 0
        Contain = 1

    def createMapData(self, mapCoordinates: list, *, mapperFit: mapperFits = None) -> bytes:
        """Returns binary mapData based on a list of coordinates.

        The coordinates are scaled the same way the Mapper tab of the Pixelblaze webUI scales them.

        Args:
            mapCoordinates (list): A list-of-lists containing the map coordinates. A list of numbers is a 1D map.
            mapperFit (mapperFits, optional): How to scale the map. Defaults to None, which uses the fit selected on the Mapper tab.

        Returns:
            bytes: The binary mapData generated by this function
        """
        # The Pixelblaze stores the map already scaled, so the fit has to be applied here.
        if mapperFit is None: mapperFit = self.getMapperFit()

        # A bare number is a point in a 1D map.
        points = []
        for point in mapCoordinates:
            try:
                points.append(list(point))
            except TypeError:
                points.append([point])
        numPixels = len(points)
        numDimensions = max((len(point) for point in points), default=0)

        # Normalize the pixelmap coordinates.
        maxValue = []
        minValue = []
        largestSize = 0
        for dimension in range(numDimensions):
            values = [point[dimension] for point in points if len(point) > dimension]
            maxValue.append(max(values))
            minValue.append(min(values))
            largestSize = max(largestSize, maxValue[dimension] - minValue[dimension])

        # Build a mapData structure for consumption by the Pixelblaze.
        formatVersion = 2 if self.getVersionMajor() >= 3 else 1  # v3 and later use version 2; v2 uses version 1
        maxInt = pow(2, 8 * formatVersion) - 1
        mapData = int.to_bytes(formatVersion, 4, 'little')
        mapData += int.to_bytes(numDimensions, 4, 'little')
        mapData += int.to_bytes(numPixels * numDimensions * formatVersion, 4, 'little')
        for pixel in range(numPixels):
            for dimension in range(numDimensions):
                if len(points[pixel]) > dimension:
                    # Rescale the elements appropriately. A dimension with no range is centered.
                    size = maxValue[dimension] - minValue[dimension]
                    value = 0.5 if size == 0 else (points[pixel][dimension] - minValue[dimension]) / size
                    if mapperFit == self.mapperFits.Contain:
                        # Maintain the aspect ratio, and center by adding half the difference.
                        ratio = size / largestSize if largestSize != 0 else 0
                        value = value * ratio + (1 - ratio) / 2
                    value = int(maxInt * value + 0.5)
                else:
                    value = 0  # a point with fewer coordinates than the map has dimensions
                mapData += int.to_bytes(value, formatVersion, 'little', signed=False)
        return mapData

    def getMapData(self) -> bytes:
        """Gets the binary representation of the pixelMap entered on the 'Mapper' tab.

        Returns:
            bytes: The binary mapData as generated by the Mapper tab of the Pixelblaze webUI.
        """
        return self.getFile('/pixelmap.dat')

    def setMapData(self, mapData: bytes, *, saveToFlash: bool = True):
        """Sets the binary mapData used by the Pixelblaze.

        Args:
            mapData (bytes): a blob of binary mapData as generated by the Mapper tab of the Pixelblaze webUI.
            saveToFlash (bool, optional): A boolean indicating whether the mapData should be saved to Flash. Defaults to True.
        """
        # Send the mapData...
        self.wsSendBinary(self.messageTypes.putPixelMap, mapData, expectedResponse="ack")
        # ...and make it permanent (same as pressing "Save" in the map editor).
        if saveToFlash: self.wsSendJson({"savePixelMap": True}, expectedResponse=None)

    def getMapCoordinates(self, mapData: bytes = None) -> list:
        """Gets a unit-normalized representation of the pixelMap as an array (1D/2D/3D) of arrays.

        The map does not have to match the pixelCount. As on the Pixelblaze, points beyond the pixelCount are ignored, and a pixel
        beyond the end of the map is spaced by its index in the first dimension and centered in the others.

        Args:
            mapData (bytes, optional): A blob of mapData as returned from getMapData(); if omitted, the mapData will be fetched from the Pixelblaze anew.

        Returns:
            list: A list containing one list of floats for each dimension of the map (usually one to three, for X, Y and Z), representing the world coordinates (range 0..1) for each pixel.
        """
        # Get the pixelCount because we'll need it for one thing or another.
        pixelCount = self.getPixelCount()

        # If no mapData was provided, fetch it from the Pixelblaze.
        if mapData is None: mapData = self.getMapData()

        # Parse the mapData header. A map that was saved empty is a header with no dimensions and no data.
        headerSize = 3 * 4  # first 3 longwords are the header.
        offsets = (0, 0, 0) if mapData is None else struct.unpack('<3I', mapData[:headerSize])
        fileVersion = offsets[0]
        numDimensions = offsets[1]
        dataSize = offsets[2]

        # If no map has been defined, generate and return a 1D map with the pixels spaced at regular intervals.
        if numDimensions == 0 or dataSize == 0:
            return [list((pixel / max(pixelCount - 1, 1)) for pixel in range(pixelCount))]

        # Read in the list of 8- or 16-bit coordinates
        wordSize = fileVersion * 1  # v1 uses uint8, v2 uses uint16
        worldMap = [[] for dimension in range(numDimensions)]
        exponent = pow(2, 8 * wordSize)
        format = f"<{numDimensions}{'BH'[wordSize - 1]}"
        for tuple in struct.iter_unpack(format, mapData[headerSize:]):
            if len(worldMap[0]) >= pixelCount: break
            for dimension in range(numDimensions):
                value = tuple[dimension] / (exponent - 1)
                worldMap[dimension].append(value)

        # The Pixelblaze gives a pixel beyond the end of the map a position from its index.
        for pixel in range(len(worldMap[0]), pixelCount):
            for dimension in range(numDimensions):
                worldMap[dimension].append(pixel / pixelCount if dimension == 0 else 0.5)

        # Return the resulting worldMap.
        return worldMap

    def getMapOffsets(self, mapCoordinates: list = None) -> list:
        """Gets an integer-based representation of the pixelMap as an array (1D/2D/3D) of arrays.

        Args:
            mapCoordinates (list, optional): A list of mapCoordinates as returned from getMapCoordinates(); if omitted, the mapCoordinates will be fetched from the Pixelblaze anew.

        Returns:
            list: A list containing one to three lists of integers, representing the X, Y and Z indices (range 0..pixelCount) for each pixel.
        """
        # Get the worldMap.
        if mapCoordinates is None: mapCoordinates = self.getMapCoordinates()
        numElements = len(mapCoordinates[0])

        # Analyze the sparseness of the points in the worldMap.
        minValue = []
        maxValue = []
        minDelta = []
        for dimension in range(len(mapCoordinates)):
            sortedMap = sorted(mapCoordinates[dimension])
            minValue.append(min(sortedMap))
            maxValue.append(max(sortedMap))
            minDelta.append(1.0)
            for element in range(len(mapCoordinates[dimension])):
                delta = abs(sortedMap[element] - sortedMap[(element + 1) % numElements])
                if delta > 0: minDelta[dimension] = min(minDelta[dimension], delta)

        # Rescale the elements in this dimension appropriately.
        offsetMap = []
        for dimension in range(len(mapCoordinates)):
            offsetMap.append([])
            for element in range(len(mapCoordinates[dimension])):
                offsetMap[dimension].append(
                    round((mapCoordinates[dimension][element] - minValue[dimension]) / minDelta[dimension]))

        # Return the resulting map.
        return offsetMap

    # --- MAPPER tab: Pixelmap settings: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values,
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getMapperFit(self, configSettings: dict = None) -> mapperFits:
        """Gets the fit selected on the Mapper tab, which `createMapData` uses to scale a map.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            mapperFits: The fit, or None on firmware without the setting.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        mapperFit = configSettings.get('mapperFit')
        return None if mapperFit is None else self.mapperFits(mapperFit)

    # --- PALETTES tab (v4 only)

    def setPaletteTimer(self, nMillis: int, *, saveToFlash: bool = False):
        """Sets the palette cycle interval: how long each palette holds while the override cycles (v4 firmware). The Pixelblaze clamps it to 0.5 to 600 seconds.

        Args:
            nMillis (int): The palette cycle interval in milliseconds.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"paletteTimer": nMillis / 1000, "save": saveToFlash}, expectedResponse=None)

    def setPaletteBlendTime(self, nMillis: int, *, saveToFlash: bool = False):
        """Sets the palette blend duration: how long a palette change takes to crossfade (v4 firmware). 0 snaps instantly. The Pixelblaze clamps it to 0 to 5000 ms.

        Args:
            nMillis (int): The palette blend duration in milliseconds.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"paletteBlendMs": nMillis, "save": saveToFlash}, expectedResponse=None)

    # --- PALETTES tab (v4 only): helper functions:
    """The Pixelblaze API has functions to 'set' individual property values,
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getPaletteTimer(self, configSettings: dict = None) -> int:
        """Gets the palette cycle interval (v4 firmware).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The palette cycle interval in milliseconds, or None on firmware without palettes.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return Pixelblaze._secondsToMillis(configSettings.get('paletteTimer'))

    def getPaletteBlendTime(self, configSettings: dict = None) -> int:
        """Gets the palette blend duration (v4 firmware).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The palette blend duration in milliseconds, or None on firmware without palettes.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('paletteBlendMs')

    # --- CONTROLS tab (v4 only): OSC and DMX settings

    def setOscPort(self, port: int, *, saveToFlash: bool = False):
        """Sets the OSC port: the UDP port an OSC controller sends to (v4 firmware). 0 turns the OSC server off.

        Args:
            port (int): The UDP port, or 0 to turn the OSC server off.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"oscPort": port, "save": saveToFlash}, expectedResponse=None)

    class dmxProtocols(IntEnum):
        Off = 0
        ArtNet = 1
        E131 = 2

    class dmxPersonalities(IntEnum):
        eightBit = 1
        sixteenBit = 2

    def setDmxConfig(self, *, protocol: dmxProtocols = None, universe: int = None, startChannel: int = None,
                     timeoutMillis: int = None, personality: dmxPersonalities = None, saveToFlash: bool = False):
        """Sets the DMX settings (v4 firmware). Only the arguments given are changed.

        Args:
            protocol (dmxProtocols, optional): Off, Art-Net or E1.31.
            universe (int, optional): The universe (for Art-Net, the 15-bit port address). E1.31 has no universe 0.
            startChannel (int, optional): The start channel.
            timeoutMillis (int, optional): The timeout in milliseconds.
            personality (dmxPersonalities, optional): 8 bit or 16 bit.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        command = {"dmxProtocol": protocol, "dmxUniverse": universe, "dmxStartChannel": startChannel,
                   "dmxTimeout": timeoutMillis, "dmxPersonality": personality}
        command = {key: value for key, value in command.items() if value is not None}
        command["save"] = saveToFlash
        self.wsSendJson(command, expectedResponse=None)

    # --- CONTROLS tab (v4 only): OSC and DMX settings: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values,
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getOscPort(self, configSettings: dict = None) -> int:
        """Gets the OSC port (v4 firmware).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The UDP port, 0 when the OSC server is off, or None on firmware without OSC.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('oscPort')

    def getDmxConfig(self, configSettings: dict = None) -> dict:
        """Gets the DMX settings (v4 firmware).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            dict: The keys "protocol", "universe", "startChannel", "timeoutMillis" and "personality", as the Pixelblaze reports them, each None on firmware without DMX.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return {"protocol": configSettings.get('dmxProtocol'), "universe": configSettings.get('dmxUniverse'),
                "startChannel": configSettings.get('dmxStartChannel'), "timeoutMillis": configSettings.get('dmxTimeout'),
                "personality": configSettings.get('dmxPersonality')}

    # --- CONTROLS tab (v4 only): status requests

    def _requestStatus(self, command: str, replyKey: str) -> dict:
        response = self.wsSendJson({command: True}, expectedResponse=replyKey)
        return None if response is None else json.loads(response)

    def getRemoteStatus(self) -> dict:
        """Returns the status of the remotes, as shown on the Controls tab (v4 firmware).

        Returns:
            dict: The reply, with the status under "remoteStatus", or None if the Pixelblaze did not reply before the timeout.
        """
        return self._requestStatus("getRemoteStatus", "remoteStatus")

    def getInputStatus(self) -> dict:
        """Returns the status of the hardware inputs such as the button, as shown on the Controls tab (v4 firmware).

        Returns:
            dict: The reply, with the status under "inputStatus", or None if the Pixelblaze did not reply before the timeout.
        """
        return self._requestStatus("getInputStatus", "inputStatus")

    def getDmxStatus(self) -> dict:
        """Returns the DMX receiver status, as shown on the Controls tab (v4 firmware).

        Returns:
            dict: The reply, with the status under "dmxStatus", or None if the Pixelblaze did not reply before the timeout. With no DMX protocol on, the status has "active" False.
        """
        return self._requestStatus("getDmxStatus", "dmxStatus")

    # --- SETTINGS menu

    def getConfigSettings(self) -> dict:
        """Returns the configuration as defined on the Settings tab of the Pixelblaze.

        Returns:
            dict: A dictionary containing the configuration settings, with settingName as the key and settingValue as the value.
        """
        # getConfig replies with several messages: the settings JSON, activeProgram, and the config files
        # the firmware has (the output expander file, and on v4 the sensor, remotes, routes, inputs and
        # palette files). The order depends on the firmware, and optional files are skipped. The settings
        # JSON and activeProgram are always sent, activeProgram after the settings, so the reply is taken
        # as complete at the first activeProgram that arrives after the settings JSON. The later chunks of
        # a long config file can follow it, and _dispatchFrame assembles them whenever they arrive. An
        # activeProgram received before the settings JSON is an unsolicited one sent ahead of the getConfig
        # reply and does not count.
        self.latestSequencer = None  # clear cache to force refresh
        self.latestExpander = None  # clear cache to force refresh

        # First the settings JSON. The settings block travels whole and nothing the Pixelblaze sends
        # unprompted carries pixelCount, so that key identifies it (the webUI uses the same rule).
        settings = {}
        while True:
            self.wsSendJson({"getConfig": True}, expectedResponse=None)
            response = self.wsReceive(textKeys={"pixelCount"})
            if response is not None:
                settings = json.loads(response)
                break
        self.latestVersion = settings.get('ver', self.latestVersion)

        # Now the rest, until the activeProgram that ends the reply (or a timeout).
        self.latestSequencer = None
        while self.latestSequencer is None:
            if self.wsReceive(binaryMessageType=self.messageTypes.specialConfig) is None: break

        return settings

    def getConfigSequencer(self) -> dict:
        """Retrieves the Sequencer state.

        Returns:
            dict: The sequencer configuration as a dictionary, with settingName as the key and settingValue as the value.
        """
        # getConfigSettings gives up on the sequencer state after a timeout, so ask again until it arrives.
        self.latestSequencer = None
        while self.latestSequencer is None: ignored = self.getConfigSettings()
        return json.loads(self.latestSequencer)

    def getConfigExpander(self) -> dict:
        """Retrieves the OutputExpander configuration.

        Returns:
            dict: The OutputExpander configuration as a dictionary, with settingName as the key and settingValue as the value.
        """
        if self.latestExpander is None: ignored = self.getConfigSettings()
        return self.latestExpander if self.latestExpander is not None else {'expanders': []}

    def __decodeExpanderData(self, data: bytes) -> dict:
        """An internal function to convert the OutputExpander from its native binary format into a human-readable JSON representation.

        Args:
            data (bytes): The binary OutputExpander blob received from the Pixelblaze.

        Returns:
            dict: A human-readable dictionary of the configuration items.
        """
        # Check that we support the version number.
        versionNumber = data[0]
        if versionNumber != 5:
            return {'expanders': [],
                    'error': f"expander data has incorrect magic number (expected 5, received {versionNumber})"}

        # Parse the rest of the data.
        binaryData = data[1:]
        binarySize = len(binaryData)
        rowSize = 12
        if binarySize % rowSize != 0:
            return {'expanders': [],
                    'error': f"expander data has incorrect length (must be a multiple of {rowSize}, received {binarySize})"}

        # Convert the file to a human-readable equivalent.
        boards = {'expanders': []}
        # ledTypes = [ 'notUsed', 'WS2812B', 'drawAll', 'APA102 Data', 'APA102 Clock' ]
        colorOrders = {0x24: 'RGB', 0x18: 'RBG', 0x09: 'BRG', 0x06: 'BGR', 0x21: 'GRB', 0x12: 'GBR', 0xE4: 'RGBW',
                       0xE1: 'GRBW'}
        for row in range(binarySize // rowSize):
            offsets = struct.unpack('<4B2HI', binaryData[(row * rowSize):(row + 1) * rowSize])
            boardAddress = offsets[0] >> 3
            channel = offsets[0] % 8
            ledType = offsets[1]
            numElements = offsets[2]
            colorOrder = offsets[3]
            pixelCount = offsets[4]
            startIndex = offsets[5]
            dataSpeed = offsets[6]

            #   boardAddress
            #       channel | type | startIndex | pixelCount | colorOrder | dataSpeed
            board = next((b for b in boards['expanders'] if b['address'] == boardAddress), None)
            if board is None:  # start a new board
                board = {'address': boardAddress, 'rows': {}}
                boards['expanders'].append(board)
            board['rows'][channel] = []
            if ledType == 1 or ledType == 3:
                board['rows'][channel].append(
                    {'channel': channel, 'type': ledType, 'numElements' : numElements, 'startIndex': startIndex,
                     'count': pixelCount,'options': colorOrders.get(colorOrder, colorOrder), 'dataSpeed': dataSpeed})
            else:
                board['rows'][channel].append({'channel': channel, 'type': ledType})

        # Return the finished configuration.
        return boards

    # --- SETTINGS menu: CONTROLLER section: NAME settings

    def setDeviceName(self, name: str):
        """Sets the device name of the Pixelblaze.

        Args:
            name (str): The human-readable name of the Pixelblaze.
        """
        self.wsSendJson({"name": name}, expectedResponse=None)

    def setDiscovery(self, enableDiscovery: bool, timezoneName: str = None):
        """Sets whether this Pixelblaze announces its presence to (and gets a clocktime reference from) the Electromage Discovery Service.

        Args:
            enableDiscovery (bool): A boolean controlling whether this Pixelblaze announces itself to the Electromage Discovery Service.
            timezoneName (str, optional): If present, a Unix tzstring specifying how to adjust the clocktime reference received from the Electromage Discovery Service. Defaults to None.
        """
        if timezoneName is not None:
            # Validate the timezone name.
            if not timezoneName in pytz.all_timezones:
                print(f"setDiscovery: unrecognized timezone {timezoneName}")
                return
        self.wsSendJson({"discoveryEnable": enableDiscovery, "timezone": timezoneName}, expectedResponse=None)

    def setTimezone(self, timezoneName: str):
        """Sets the Pixelblaze's timezone, which specifies how to adjust the clocktime reference provided by the Electromage Discovery Service.

        To clear the timezone, pass an empty string.

        Args:
            timezoneName (str): A Unix tzstring specifying how to adjust the clocktime reference provided by the Electromage Discovery Service.
        """
        if len(timezoneName) > 0:
            # Validate the timezone name.
            if not timezoneName in pytz.all_timezones: raise ValueError(
                f"setDiscovery: unrecognized timezone {timezoneName}")
        self.wsSendJson({"timezone": timezoneName}, expectedResponse=None)

    def setAutoOffEnable(self, boolValue: bool, *, saveToFlash: bool = False):
        """Enables or disables the Pixelblaze's auto-Off scheduler.

        Args:
            boolValue (bool): A boolean indicating whether the auto-Off scheduler should be used.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"autoOffEnable": boolValue, "save": saveToFlash}, expectedResponse=None)

    def setAutoOffStart(self, timeValue: str, saveToFlash: bool = False):
        """Sets the time at which the Pixelblaze will turn off the pattern.

        Args:
            timeValue (str): A Unix time string in "HH:MM" format.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        # if type(timeValue) is time: timeValue = timeValue.strftime('%H:%M')
        self.wsSendJson({"autoOffStart": timeValue, "save": saveToFlash}, expectedResponse=None)

    def setAutoOffEnd(self, timeValue: str, saveToFlash: bool = False):
        """Sets the time at which the Pixelblaze will turn on the pattern.

        Args:
            timeValue (str): A Unix time string in "HH:MM" format.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        # if type(timeValue) is time: timeValue = timeValue.strftime('%H:%M')
        self.wsSendJson({"autoOffEnd": timeValue, "save": saveToFlash}, expectedResponse=None)

    # --- SETTINGS menu: CONTROLLER section: NAME settings: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getDeviceName(self, configSettings: dict = None) -> str:
        """Returns the user-friendly name of the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            str: The user-friendly name of the Pixelblaze.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('name')

    def getDiscovery(self, configSettings: dict = None) -> bool:
        """
        Returns a boolean signifying whether the Pixelblaze announces itself to the Electromage Discovery Service.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: A boolean signifying whether the Pixelblaze announces itself to the Electromage Discovery Service.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('discoveryEnable')

    def getTimezone(self, configSettings: dict = None) -> str:
        """Returns the timezone, if any, for the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            str: A standard Unix tzstring.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('timezone')

    def getAutoOffEnable(self, configSettings: dict = None) -> bool:
        """Returns whether the auto-Off timer is enabled.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: A boolean indicating whether the auto-Off timer is enabled.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('autoOffEnable')

    def getAutoOffStart(self, configSettings: dict = None) -> str:
        """Returns the time, if any, at which the Pixelblaze will turn off the pattern when the auto-Off timer is enabled.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            str: A Unix time string in "HH:MM" format.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('autoOffStart')

    def getAutoOffEnd(self, configSettings: dict = None) -> str:
        """Returns the time, if any, at which the Pixelblaze will turn on the pattern when the auto-Off timer is enabled.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            str: A Unix time string in "HH:MM" format.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('autoOffEnd')

    # --- SETTINGS menu: CONTROLLER section: LED settings

    def setBrightnessLimit(self, maxBrightness: int, *, saveToFlash: bool = False):
        """Sets the Pixelblaze's global brightness limit.

        Args:
            maxBrightness (int): The maximum brightness, expressed as a percent value between 0 and 100 (yes, it's inconsistent with the 'brightness' settings).
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"maxBrightness": self._clamp(maxBrightness, 0, 100), "save": saveToFlash},
                        expectedResponse=None)

    class ledTypes(IntEnum):
        noLeds = 0
        APA102 = 1
        SK9822 = 1  # synonym for APA102
        DotStar = 1  # synonym for APA102
        unbufferedWS2812 = 2  # v2 type
        unbufferedSK6822 = 2  # v2 synonym for unbufferedWS2812
        unbufferedNeoPixel = 2  # v2 synonym for unbufferedWS2812
        WS2812 = 2  # v3 type
        SK6822 = 2  # v3 synonym for WS2812
        NeoPixel = 2  # v3 synonym for WS2812
        WS2801 = 3
        bufferedWS2812 = 4  # v2 only
        bufferedSK6822 = 4  # v2 synonym for bufferedWS2812
        bufferedNeoPixel = 4  # v2 synonym for bufferedWS2812
        OutputExpander = 5
        WS2816 = 6
        NS108 = 7
        UCS5603 = 8
        UCS7604 = 9
        WS2812Alt = 10
        OutputExpanderSPI = 11  # v4 only

    def setLedType(self, ledType: ledTypes, *, dataSpeed: int = None, saveToFlash: bool = False):
        """Defines the type of LEDs connected to the Pixelblaze.

        Args:
            ledType (ledTypes): The type of LEDs connected to the Pixelblaze.
            dataSpeed (int, optional): If provided, sets a custom data speed for communication with the LEDs; otherwise the defaults from the webUI are used. Defaults to None.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        assert type(ledType) is self.ledTypes
        # If no dataSpeed was specified, default to what the v3 UI sends.
        if dataSpeed is None:
            if ledType == self.ledTypes.noLeds: dataSpeed = None
            if ledType == self.ledTypes.APA102: dataSpeed = 2000000
            if ledType == self.ledTypes.WS2812: dataSpeed = 2250000  # 3500000 for v2
            if ledType == self.ledTypes.WS2801: dataSpeed = 2000000
            if ledType == self.ledTypes.bufferedWS2812: dataSpeed = 3500000
            if ledType == self.ledTypes.NS108: dataSpeed = 2000000
            if ledType in [self.ledTypes.WS2816, self.ledTypes.UCS5603, self.ledTypes.UCS7604,
                           self.ledTypes.WS2812Alt]: dataSpeed = 3500000
            if ledType == self.ledTypes.OutputExpander: dataSpeed = 2000000
            if ledType == self.ledTypes.OutputExpanderSPI: dataSpeed = 8000000

        self.wsSendJson({"ledType": ledType, "dataSpeed": dataSpeed, "save": saveToFlash}, expectedResponse=None)

    def setPixelCount(self, nPixels: int, *, saveToFlash: bool = False):
        """Sets the number of LEDs attached to the Pixelblaze.

        Note that changing the number of pixels does not recalculate the pixelMap.

        Args:
            nPixels (int): The number of pixels.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        # TBD: The Pixelblaze UI also re-evaluates the map function and resends the map data...Should we do the same?
        self.wsSendJson({"pixelCount": nPixels, "save": saveToFlash}, expectedResponse=None)

    def setDataSpeed(self, speed: int, *, saveToFlash: bool = False):
        """Sets custom data rate for communicating with the LEDs.

        CAUTION: For advanced users only.  If you don't know exactly why you want to do this, DON'T DO IT.
        See discussion in this thread on the Pixelblaze forum: https://forum.electromage.com/t/timing-of-a-cheap-strand/739

        Args:
            speed (int): The data rate for communicating with the LEDs.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"dataSpeed": speed, "save": saveToFlash}, expectedResponse=None)

    class colorOrders(Enum):
        RGB = 'RGB'
        RBG = 'RBG'
        BRG = 'BRG'
        BGR = 'BGR'
        GRB = 'GRB'
        GBR = 'GBR'
        RGBW = 'RGBW'
        GRBW = 'GRBW'
        RGB_W = 'RGB-W'
        GRB_W = 'GRB-W'

    def setColorOrder(self, colorOrder: colorOrders, *, saveToFlash: bool = False):
        """Sets the color order for the LEDs connected to the Pixelblaze.

        Args:
            colorOrder (colorOrders): The ordering for the color data sent to the LEDs.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        assert type(colorOrder) is self.colorOrders
        self.wsSendJson({"colorOrder": colorOrder.value, "save": saveToFlash}, expectedResponse=None)

    # --- SETTINGS menu: CONTROLLER section: LED settings: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getBrightnessLimit(self, configSettings: dict = None) -> int:
        """Returns the maximum brightness for the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The maximum brightness, expressed as a percent value between 0 and 100 (yes, it's inconsistent with the 'brightness' settings).
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('maxBrightness', None)

    def getLedType(self, configSettings: dict = None) -> ledTypes:
        """Returns the type of LEDs connected to the Pixelblaze."""
        if configSettings is None: configSettings = self.getConfigSettings()
        return self.ledTypes(configSettings.get('ledType'))

    def getPixelCount(self, configSettings: dict = None) -> int:
        """Returns the number of LEDs connected to the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The number of LEDs connected to the Pixelblaze.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('pixelCount', None)

    def getDataSpeed(self, configSettings: dict = None) -> int:
        """Returns the data speed of the LEDs connected to the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The data speed for communicating with the LEDs.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('dataSpeed', None)

    def getColorOrder(self, configSettings: dict = None) -> colorOrders:
        """Returns the color order of the LEDs connected to the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            colorOrders: The ordering for the color data sent to the LEDs.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('colorOrder', None)

    # --- SETTINGS menu (v3 and later): CONTROLLER section: POWER SAVING settings

    class cpuSpeeds(Enum):
        low = "80"
        medium = "160"
        high = "240"

    def setCpuSpeed(self, cpuSpeed: cpuSpeeds):
        """Sets the CPU speed of the Pixelblaze.

        Note that this setting will not take effect until the Pixelblaze is rebooted (which can be done with the `reboot` function).

        Args:
            cpuSpeed (cpuSpeeds): The desired CPU speed.
        """
        assert type(cpuSpeed) is self.cpuSpeeds
        # The "cpuSpeed" setting doesn't exist on v2, so ignore it on v2.
        if self.getVersionMajor() >= 3:
            self.wsSendJson({"cpuSpeed": int(cpuSpeed.value)}, expectedResponse=None)

    def setNetworkPowerSave(self, disableWifi: bool):
        """Enables or disables the WiFi connection on the Pixelblaze, which can significantly reduce power requirements for battery-powered installations.

        Note that this setting will not take effect until the Pixelblaze is rebooted (which can be done with the `reboot` function).

        Args:
            disableWifi (bool): A boolean indicating whether to disable Wifi.
        """
        self.wsSendJson({"networkPowerSave": disableWifi}, expectedResponse=None)

    # --- GLOBAL functions: CONTROLS: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getCpuSpeed(self, configSettings: dict = None) -> cpuSpeeds:
        """Returns the CPU speed of the Pixelblaze.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            cpuSpeeds: An enumeration representing the CPU speed.
        """
        # The "cpuSpeed" setting doesn't exist on v2, so return the default.
        if configSettings is None: configSettings = self.getConfigSettings()
        return self.cpuSpeeds(str(configSettings.get('cpuSpeed') or 240))

    def getNetworkPowerSave(self, configSettings: dict = None) -> bool:
        """Returns whether the "Network Power Saving" mode is enabled (and WiFi is disabled).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: Whether the "Network Power Saving" mode is enabled.
        """
        # The "networkPowerSave" setting doesn't exist on v2, so return the default.
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('networkPowerSave', False)

    # --- SETTINGS menu (v3 and later): GROUP SYNC settings

    def setNodeId(self, nodeId: int, *, saveToFlash: bool = False):
        """Sets the Node ID: an identifier for this controller within its group, readable from pattern code as nodeId() (v3 and later).

        Args:
            nodeId (int): The Node ID.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"nodeId": nodeId, "save": saveToFlash}, expectedResponse=None)

    def setLeaderId(self, leaderId: int, *, saveToFlash: bool = False):
        """Sets the group sync mode (v3 and later): Solo / Leader, or follow another controller to run the patterns it runs. Sensor expansion board data is shared along with them.

        Args:
            leaderId (int): 0 for Solo / Leader, or the id of the controller to follow, as listed by `getPeers`.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"leaderId": leaderId, "save": saveToFlash}, expectedResponse=None)

    def setLeaderGoneTimeout(self, nMillis: int, *, saveToFlash: bool = False):
        """Sets the leader gone timeout: the silence before a following device assumes the leader is gone and returns to its own patterns (v3 and later). The Pixelblaze will not accept less than 60 seconds.

        Args:
            nMillis (int): The timeout in milliseconds.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"leaderGoneTimeout": nMillis / 1000, "save": saveToFlash}, expectedResponse=None)

    def refreshPeerDetail(self):
        """Asks the peers to re-announce themselves instead of waiting out their beacon interval, so the next `getPeers` reply is current (v4 firmware)."""
        self.wsSendJson({"refreshPeerDetail": True}, expectedResponse=None)

    # --- SETTINGS menu (v3 and later): GROUP SYNC settings: helper functions:
    """The Pixelblaze API has functions to 'set' individual property values,
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getNodeId(self, configSettings: dict = None) -> int:
        """Gets the Node ID (v3 and later).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The Node ID, or None on firmware without group sync.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('nodeId')

    def getLeaderId(self, configSettings: dict = None) -> int:
        """Gets the group sync mode (v3 and later).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: 0 for Solo / Leader, the id of the controller being followed, or None on firmware without group sync.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('leaderId')

    def getLeaderGoneTimeout(self, configSettings: dict = None) -> int:
        """Gets the leader gone timeout (v3 and later).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            int: The timeout in milliseconds, or None on firmware without group sync.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return Pixelblaze._secondsToMillis(configSettings.get('leaderGoneTimeout'))

    # --- SETTINGS menu: Sensor input sources

    class sensorSources(IntEnum):
        """Sensor-input source preference (per accelSrc/soundSrc/lightSrc/analogSrc).

        Two values, matching the stock Settings-page dropdown. Each is a
        *preference* — the firmware falls back to the other source if the
        preferred one isn't reporting.
        """
        preferRemote = 0     # Prefer OTA/remote sensor data (e.g. audio capture tool)
        preferLocal  = 1     # Prefer local (onboard / Sensor Expansion Board)

    def getSensorSources(self, configSettings: dict = None) -> dict:
        """Returns all sensor input source preferences.

        Args:
            configSettings (dict, optional): If provided, extracts values from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            dict: Dictionary with keys 'accel', 'light', 'sound', 'analog' mapped to source preference (0=preferRemote, 1=preferLocal).
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return {
            "accel": configSettings.get("accelSrc", 0),
            "light": configSettings.get("lightSrc", 0),
            "sound": configSettings.get("soundSrc", 0),
            "analog": configSettings.get("analogSrc", 0),
        }

    def setSensorSources(self, accel: int = None, light: int = None, sound: int = None, analog: int = None, *, saveToFlash: bool = False):
        """Sets multiple sensor input source preferences at once.

        Useful for bulk configuration of all sensor inputs in a single command.

        Args:
            accel (int, optional): Accelerometer source preference (0=preferRemote, 1=preferLocal). Defaults to None (no change).
            light (int, optional): Light sensor source preference. Defaults to None (no change).
            sound (int, optional): Audio/sound sensor source preference. Defaults to None (no change).
            analog (int, optional): Analog input source preference. Defaults to None (no change).
            saveToFlash (bool): If True, saves the settings to persistent flash storage. Defaults to False.

        Examples:
            # Prefer remote (OTA) audio sensor data from a host bridge
            pb.setSensorSources(sound=Pixelblaze.sensorSources.preferRemote, saveToFlash=True)

            # Prefer local hardware for all sensors
            pb.setSensorSources(accel=1, light=1, sound=1, analog=1)
        """
        payload = {}
        if accel is not None: payload["accelSrc"] = int(accel)
        if light is not None: payload["lightSrc"] = int(light)
        if sound is not None: payload["soundSrc"] = int(sound)
        if analog is not None: payload["analogSrc"] = int(analog)

        if saveToFlash:
            payload["save"] = True

        if payload:  # Only send if there's something to set
            self.wsSendJson(payload, expectedResponse=None)

    # --- SETTINGS menu: WIFI settings (HTTP-only, no WebSocket required)

    class wifiModes(IntEnum):
        """WiFi operating modes reported by the Pixelblaze."""
        modeClient = 3
        modeAccessPoint = 6
        modeSetup = 255

    @staticmethod
    def getWifiStatus(ipAddress: str, timeout: float = 5.0) -> dict:
        """Returns the current WiFi status of the Pixelblaze.

        This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection.

        Args:
            ipAddress (str): The IP address of the Pixelblaze.
            timeout (float): Request timeout in seconds. Defaults to 5.0.

        Returns:
            dict: WiFi status with keys: status (int), ip (str), ssid (str), mac (str).
        """
        response = requests.get(f"http://{ipAddress}/wifistatus", timeout=timeout)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def getWifiScan(ipAddress: str, timeout: float = 15.0, poll_interval: float = 1.0) -> list[dict]:
        """Scans for available WiFi access points.

        This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection.
        Polls until the scan completes.

        Args:
            ipAddress (str): The IP address of the Pixelblaze.
            timeout (float): Maximum time to wait for scan results in seconds. Defaults to 15.0.
            poll_interval (float): Time between poll attempts in seconds. Defaults to 1.0.

        Returns:
            list[dict]: List of access points, each with keys: rssi (int), ssid (str), bssid (str), channel (int), secure (bool).
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            response = requests.get(f"http://{ipAddress}/wifiscan", timeout=5.0)
            response.raise_for_status()
            result = response.json()
            if isinstance(result, list):
                return result
            # Still scanning — {"scanning": 1}
            time.sleep(poll_interval)
        return []

    @staticmethod
    def setWifiConfig(ipAddress: str, mode: str, ssid: str = "", passphrase: str = "", discover: bool = True, timeout: float = 5.0) -> dict:
        """Sets the WiFi configuration on the Pixelblaze.

        This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection.

        Args:
            ipAddress (str): The IP address of the Pixelblaze.
            mode (str): WiFi mode — "CLIENT", "AP", or "SETUP".
            ssid (str): The SSID of the network to join or create. Defaults to "".
            passphrase (str): The password for the network. Defaults to "".
            discover (bool): Whether to enable Electromage discovery. Defaults to True.
            timeout (float): Request timeout in seconds. Defaults to 5.0.

        Returns:
            dict: Response from the Pixelblaze, typically {"ack": 1}.
        """
        payload = {
            "mode": mode,
            "ssid": ssid,
            "passphrase": passphrase,
            "discover": "true" if discover else "false",
        }
        response = requests.post(
            f"http://{ipAddress}/wifisave",
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
            timeout=timeout,
        )
        if response.status_code == 400:
            # Return the raw response for debugging
            raise requests.HTTPError(
                f"400 Bad Request from /wifisave (body: {response.text!r})",
                response=response,
            )
        response.raise_for_status()
        return response.json()

    # --- SETTINGS menu: UPDATES settings

    class updateStates(IntEnum):
        unknown = 0
        checking = 1
        inProgress = 2
        updateError = 3
        upToDate = 4
        updateAvailable = 5
        updateComplete = 6
        inProgressAlt = 7  # observed alongside inProgress during OTA writes; treat as in-progress

    def getUpdateState(self) -> updateStates:
        """Returns the updateState of the Pixelblaze.

        Returns:
            updateStates: An enumeration describing the updateState of the Pixelblaze.
        """
        # We don't want to query the server every time, because changes don't happen very often.
        checkFrequency = 15 * 60 * 60 * 1000  # 15 minutes
        if self.latestUpdateCheck is None: self.latestUpdateCheck = self._time_in_millis() - (checkFrequency + 1)
        if (self._time_in_millis() - self.latestUpdateCheck) > checkFrequency:
            self.wsSendJson({"upgradeVersion": "check"}, expectedResponse=None)

        # Get the state. If it's indeterminate, wait until it resolves.
        state = self.wsSendJson({"getUpgradeState": True}, expectedResponse="upgradeState")
        while True:
            if state is None: return self.updateStates.unknown
            state = json.loads(state).get("upgradeState").get("code", 0)
            if state != self.updateStates.checking: return state
            state = self.wsSendJson({"getUpgradeState": True}, expectedResponse="upgradeState")

    def installUpdate(self) -> updateStates:
        """Installs new Pixelblaze firmware, if the current updateState indicates that an update is available.

        Returns:
            updateStates: An enumeration describing the new updateState of the Pixelblaze.
        """
        # We can't do the update if there isn't one available.
        if self.getUpdateState() != self.updateStates.updateAvailable: return self.updateStates.unknown
        # But if there is one available, we'll give it a try.
        self.latestVersion = None  # clear cache to force refresh
        self.wsSendJson({"upgradeVersion": "update"}, expectedResponse=None)
        state = self.updateStates.unknown
        while True:
            state = self.getUpdateState()
            if state in [3, 4, 5, 6]: break
            print(f"updateProgress: {self.updateStates(state).name}")
            time.sleep(0.5)
        return state

    def getUpdateTarget(self) -> str:
        """Returns the version an update would install, which the webUI offers as "Update to v...", once an update check has found a newer one (v4 firmware).

        Returns:
            str: The target version, or None if no check has found a newer version, the Pixelblaze did not reply, or the firmware does not report it.
        """
        state = self.wsSendJson({"getUpgradeState": True}, expectedResponse="upgradeState")
        if state is None: return None
        return json.loads(state).get("upgradeState").get("target")

    def repairFirmware(self):
        """Repairs the installed firmware, as the Repair button in the webUI does (v3.18 and later). The Pixelblaze restarts on its own when it is done. Earlier firmware ignores the command."""
        self.latestVersion = None
        self.wsSendJson({"upgradeVersion": "repair"}, expectedResponse=None)

    def quietForUpdate(self) -> dict:
        """Ask the device to do as little as possible while it is being written.

        The firmware's own `recovery.html` opens with
        `{"sendUpdates":false,"getConfig":true,"getUpgradeState":true}` — it
        silences the preview/status stream before it does anything else. We did
        not, so every flash this client attempted ran with the board still
        rendering and still pushing a frame after every render cycle, over the
        same websocket it was being flashed through. On a 200-pixel board that
        was measured at 19-86 fps *during* an OTA.

        Order matters: the sequencer advancing a pattern **unpauses the
        renderer**, so the sequencer has to stop first or the pause does not
        hold for the length of an upload.

        Nothing is written to flash (`saveToFlash=False` throughout), so a
        successful update — which reboots — comes back with the settings it had.
        `unquietAfterUpdate` puts them back when the update does *not* happen.

        Returns:
            dict: the prior state worth restoring, plus which steps took.
        """
        prior = {'brightness': None, 'sequencerWasRunning': None, 'steps': {}}
        try:
            settings = self.getConfigSettings() or {}
            prior['brightness'] = settings.get('brightness')
            prior['sequencerWasRunning'] = bool(settings.get('runSequencer'))
        except Exception:
            pass

        # Quietest first, so a failure part-way still leaves it quieter.
        for label, act in (
            ('sendUpdates', lambda: self.setSendPreviewFrames(False)),
            ('sequencer',   lambda: self.pauseSequencer()),
            ('renderer',    lambda: self.pauseRenderer(True)),
            ('brightness',  lambda: self.setBrightnessSlider(0)),
        ):
            try:
                act()
                prior['steps'][label] = True
            except Exception:
                prior['steps'][label] = False
        return prior

    def unquietAfterUpdate(self, prior: dict) -> None:
        """Undo `quietForUpdate`. Only needed when the flash did not happen — a
        device that actually updated has rebooted into its saved settings."""
        try:
            self.pauseRenderer(False)
        except Exception:
            pass
        if prior.get('sequencerWasRunning'):
            try:
                self.playSequencer()
            except Exception:
                pass
        if prior.get('brightness') is not None:
            try:
                self.setBrightnessSlider(float(prior['brightness']))
            except Exception:
                pass
        try:
            self.setSendPreviewFrames(True)
        except Exception:
            pass

    def freshVersion(self):
        """`getVersion()` caches in `self.latestVersion`, so after a flash it
        happily reports the version the device used to run. This re-reads."""
        self.latestVersion = None
        return self.getVersion()

    def installFirmwareFile(self, filePath: str, *, monitor: bool = True, callback=None,
                            chunkSize: int = 8192, timeout: float = 300.0,
                            postUploadPollSeconds: float = 5.0,
                            minUploadSeconds: float = 20.0,
                            quiet: bool = True) -> bool:
        """Uploads a local firmware `.stfu` file directly to the device's /update endpoint.

        Mirrors the built-in recovery.html flow (a multipart/form-data POST with field
        name `update`). Useful for offline recovery when the device is reachable via
        HTTP (its regular IP or SoftAP at 192.168.4.1) but the online updater can't
        reach ElectroMage's servers, or when the WebSocket API is unresponsive.

        When `monitor` is True (default), streams the upload in chunks and — in a
        background thread — polls the same `{"getUpgradeState": true}` WebSocket
        channel that recovery.html uses. The two signals combine to judge success:
        the HTTP outcome, the byte count actually written, upload wall-clock time,
        and any device-reported `updateStates` (inProgress/inProgressAlt/updateError/
        updateComplete).

        The primary success signal is an HTTP 200 with body "OK" (per ESPAsyncElegantOTA
        convention). A `ChunkedEncodingError` or reboot-flavored `ConnectionError` is a
        safety-net: on some builds or network paths the device restarts before the client
        finishes reading the response body, and that disconnect is optimistically taken
        as success unless the WS poller reports otherwise.

        When `monitor` is False, uses a single non-streaming `requests.post(files=...)`
        with no side channels — fastest possible path, no progress signalling, success
        is judged solely from the HTTP response.

        Args:
            filePath (str): Path to the .stfu firmware file.
            monitor (bool, optional): If True (default), stream chunks + poll device
                state + apply stricter success heuristics. If False, single-shot POST
                and trust the HTTP response only.
            callback (callable, optional): When set, receives progress event dicts:
                `{'type': 'start',  'total': int}`
                `{'type': 'chunk',  'sent': int, 'total': int}`
                `{'type': 'device', 'code': int, 'progress': str, 'raw': dict}`
                `{'type': 'result', 'ok': bool, 'reason': str}`
                Ignored when `monitor` is False (no events are emitted).
            chunkSize (int, optional): Bytes per chunk (progress tick). Defaults to 8192.
            timeout (float, optional): HTTP read timeout in seconds. Defaults to 300.
            postUploadPollSeconds (float, optional): After upload returns, keep polling
                for a final state=6/3 frame for this many seconds. Defaults to 5.
            minUploadSeconds (float, optional): If the upload returns faster than this
                and no device-side confirmation ever came in, treat as suspicious even
                on 200/OK — real flashes take tens of seconds. Defaults to 20.

        Returns:
            bool: True if the device appears to have accepted the firmware, False
            otherwise. Rationale is delivered via the final `'result'` callback event
            when `callback` is set.

        Raises:
            FileNotFoundError: If `filePath` does not exist.
            requests.exceptions.Timeout: If the device never responds within `timeout`.
        """
        path = pathlib.Path(filePath)

        # Quiet the board before a byte goes out; see `quietForUpdate`.
        prior = self.quietForUpdate() if quiet else None
        ok = False
        try:
            ok = self._installFirmwareFile(
                path, monitor=monitor, callback=callback, chunkSize=chunkSize,
                timeout=timeout, postUploadPollSeconds=postUploadPollSeconds,
                minUploadSeconds=minUploadSeconds)
            return ok
        finally:
            # Only when the flash did not happen. A device that updated has
            # rebooted into its saved settings, and nothing here was saved.
            if prior is not None and not ok:
                self.unquietAfterUpdate(prior)

    def _installFirmwareFile(self, path, *, monitor, callback, chunkSize, timeout,
                             postUploadPollSeconds, minUploadSeconds):
        if not monitor:
            startedAt = time.monotonic()
            try:
                with open(path, 'rb') as f:
                    files = {'update': (path.name, f, 'application/octet-stream')}
                    with requests.post(self.getUrl("update"), files=files,
                                       proxies=self.proxyDict, timeout=timeout) as r:
                        return self._interpretUpdateResponse(r)
            except requests.exceptions.ChunkedEncodingError:
                pass  # fall through to timing heuristic
            except requests.exceptions.ConnectionError as e:
                if not self._isRebootDrop(str(e)):
                    raise
            # Reboot-flavored disconnect: only trust it if the upload was underway long
            # enough that a real flash could have happened (real flashes take tens of
            # seconds). An immediate drop is a fault, not a successful reboot.
            return (time.monotonic() - startedAt) >= minUploadSeconds

        # --- monitor=True path: streaming upload + WS poller + heuristic success ---
        fileSize = path.stat().st_size
        boundary = f"----pixelblazeUpdate{time.time_ns():x}"
        preamble = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="update"; filename="{path.name}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n"
        ).encode()
        epilogue = f"\r\n--{boundary}--\r\n".encode()

        def emit(evt):
            if callback:
                try:
                    callback(evt)
                except Exception:
                    pass  # never let a caller's bug abort a flash

        emit({'type': 'start', 'total': fileSize})

        # Shared state used by both the upload thread (main) and the poller thread.
        state = {'lastCode': None, 'sawInProgress': False, 'sawComplete': False, 'sawError': False}
        stopEvt = threading.Event()

        def pollDeviceState():
            try:
                # Separate Pixelblaze/WS instance — the main thread's `self` isn't thread-safe.
                with Pixelblaze(self.ipAddress, ignoreOpenFailure=True,
                                proxyUrl=self.proxyUrl) as poll_pb:
                    while not stopEvt.is_set():
                        try:
                            frame = poll_pb.wsSendJson({"getUpgradeState": True},
                                                      expectedResponse="upgradeState")
                            if frame:
                                st = json.loads(frame).get("upgradeState", {}) or {}
                                code = st.get("code", 0)
                                progress = str(st.get("progress") or "").strip()
                                if code in (self.updateStates.inProgress,
                                            self.updateStates.inProgressAlt):
                                    state['sawInProgress'] = True
                                if code == self.updateStates.updateError:
                                    state['sawError'] = True
                                if code == self.updateStates.updateComplete:
                                    state['sawComplete'] = True
                                parsed = self._parseUpgradeProgress(progress)
                                # Emit on any change to code OR progress string, so mid-file
                                # ticks (e.g. bytesRemain shrinking) surface too.
                                lastKey = (state['lastCode'], state.get('lastProgress'))
                                if (code, progress) != lastKey:
                                    state['lastCode'] = code
                                    state['lastProgress'] = progress
                                    emit({'type': 'device', 'code': code,
                                          'progress': progress, 'parsed': parsed, 'raw': st})
                                if code in (self.updateStates.updateError,
                                            self.updateStates.updateComplete):
                                    return
                        except Exception:
                            pass
                        stopEvt.wait(0.5)
            except Exception:
                pass

        poller = threading.Thread(target=pollDeviceState, daemon=True)
        poller.start()

        bytesSent = {'n': 0}

        def bodyIter():
            yield preamble
            with open(path, 'rb') as f:
                while True:
                    chunk = f.read(chunkSize)
                    if not chunk:
                        break
                    yield chunk
                    bytesSent['n'] += len(chunk)
                    emit({'type': 'chunk', 'sent': bytesSent['n'], 'total': fileSize})
            yield epilogue

        headers = {
            'Content-Type': f'multipart/form-data; boundary={boundary}',
            'Content-Length': str(len(preamble) + fileSize + len(epilogue)),
        }

        startedAt = time.monotonic()
        httpAccepted = None
        httpReason = ""
        try:
            with requests.post(self.getUrl("update"), data=bodyIter(), headers=headers,
                               proxies=self.proxyDict, timeout=timeout) as r:
                httpAccepted = self._interpretUpdateResponse(r)
                httpReason = f"HTTP {r.status_code} body={(r.text or '')[:80]!r}"
        except requests.exceptions.ChunkedEncodingError:
            httpAccepted = True
            httpReason = "connection closed by device mid-response (reboot?)"
        except requests.exceptions.ConnectionError as e:
            if self._isRebootDrop(str(e)):
                httpAccepted = True
                httpReason = "connection dropped by device (reboot?)"
            else:
                stopEvt.set()
                poller.join(timeout=2.0)
                raise
        elapsed = time.monotonic() - startedAt

        # Give the poller a moment to catch a final updateComplete/updateError frame.
        deadline = time.monotonic() + postUploadPollSeconds
        while time.monotonic() < deadline and not (state['sawComplete'] or state['sawError']):
            time.sleep(0.1)
        stopEvt.set()
        poller.join(timeout=2.0)

        ok, reason = self._judgeUpdateOutcome(
            fileSize=fileSize, bytesSent=bytesSent['n'], elapsed=elapsed,
            minUploadSeconds=minUploadSeconds, httpAccepted=httpAccepted, httpReason=httpReason,
            sawInProgress=state['sawInProgress'], sawComplete=state['sawComplete'],
            sawError=state['sawError'],
        )
        emit({'type': 'result', 'ok': ok, 'reason': reason})
        return ok

    @staticmethod
    def _parseUpgradeProgress(progress: str):
        """Best-effort parser for upgradeState.progress strings observed from the device.

        Known formats:
            "Starting"                     → {'phase': 'starting'}
            "File 4/4 644041 bytes remain" → {'phase': 'file', 'fileIndex': 4,
                                              'fileCount': 4, 'bytesRemain': 644041}

        Returns None for empty, unknown, or malformed strings. Never raises.
        """
        if not progress:
            return None
        s = progress.strip()
        if s == 'Starting':
            return {'phase': 'starting'}
        try:
            parts = s.split()
            if len(parts) >= 5 and parts[0] == 'File' and '/' in parts[1] and parts[3] == 'bytes':
                idx_str, total_str = parts[1].split('/', 1)
                return {
                    'phase': 'file',
                    'fileIndex': int(idx_str),
                    'fileCount': int(total_str),
                    'bytesRemain': int(parts[2]),
                }
        except (ValueError, IndexError):
            pass
        return None

    @staticmethod
    def _isRebootDrop(msg: str) -> bool:
        return ('RemoteDisconnected' in msg
                or 'Connection aborted' in msg
                or 'Connection reset' in msg)

    @staticmethod
    def _judgeUpdateOutcome(*, fileSize, bytesSent, elapsed, minUploadSeconds,
                            httpAccepted, httpReason, sawInProgress, sawComplete,
                            sawError) -> tuple[bool, str]:
        """Combine byte-transfer, timing, HTTP, and WS signals into one accept/reject
        verdict with a human-readable reason string."""
        # Device explicitly told us it failed: authoritative reject.
        if sawError:
            return (False, f"device reported upgradeState.updateError; {httpReason}")
        # Device explicitly told us it finished: authoritative accept.
        if sawComplete:
            return (True, f"device reported upgradeState.updateComplete; {httpReason}")
        # Not enough bytes made it out — POST returned before we streamed the file.
        if bytesSent < fileSize:
            return (False, f"only sent {bytesSent}/{fileSize} bytes before upload returned; {httpReason}")
        # HTTP said reject and device didn't contradict.
        if httpAccepted is False:
            return (False, f"HTTP rejected the file; {httpReason}")
        # HTTP said accept but device never even entered 'in progress' AND upload was
        # suspiciously fast — real flashes take tens of seconds.
        if httpAccepted and not sawInProgress and elapsed < minUploadSeconds:
            return (False, f"upload finished in {elapsed:.2f}s (< {minUploadSeconds}s) "
                           f"and device never confirmed progress; {httpReason}")
        # HTTP said accept, bytes made it, no error reported — best-guess success even
        # if the WS was silent (some builds don't stream progress reliably).
        if httpAccepted:
            confirm = "with device in-progress signal" if sawInProgress else "no device confirmation available"
            return (True, f"HTTP accepted, all bytes sent in {elapsed:.1f}s; {confirm}")
        return (False, f"indeterminate outcome; {httpReason}")

    @staticmethod
    def _interpretUpdateResponse(r) -> bool:
        """Parses an /update HTTP response. Returns True on accept, False on rejection.

        ESPAsyncWebServer OTA returns "OK" on success and "FAIL" (sometimes with
        detail) on rejection. Some builds respond with an empty body on success.
        """
        if r.status_code != 200:
            return False
        body = (r.text or '').strip().upper()
        return not ('FAIL' in body or 'ERROR' in body)

    # --- SETTINGS menu: UPDATES section: convenience functions

    def getVersion(self) -> str:
        """Returns the firmware version of the Pixelblaze.

        Returns:
            str: The firmware version, in major.minor format.
        """
        if self.latestVersion is None:
            self.latestVersion = self.getConfigSettings().get('ver', None)
        return self.latestVersion

    def getVersionMajor(self) -> int:
        """Returns the major version number.

        Returns:
            int: A positive integer representing the integer portion of the version number (e.g. for v3.24, returns 3).
        """
        return self._versionMajorMinor()[0]

    def getVersionMinor(self) -> int:
        """Returns the minor version number.

        Returns:
            int: A positive integer representing the fractional portion of the version number (e.g. for v3.24, returns 24).
        """
        return self._versionMajorMinor()[1]

    # --- SETTINGS menu: BACKUPS section

    def saveBackup(self, fileName: str):
        """Saves the contents of this Pixelblaze into a Pixelblaze Binary Backup file.

        Args:
            fileName (str): The desired filename for the Pixelblaze Binary Backup.
        """
        PBB.fromPixelblaze(self).toFile(fileName)

    def restoreFromBackup(self, fileName: str):
        """Restores the contents of this Pixelblaze from a Pixelblaze Binary Backup file.

        Args:
            fileName (str): The desired filename for the Pixelblaze Binary Backup.
        """
        PBB.fromFile(fileName).toPixelblaze(self)

    def reboot(self):
        """Reboots the Pixelblaze.

        This is occasionally necessary, e.g. to force the Pixelblaze to recognize changes to configuration files.
        """
        with requests.post(self.getUrl("reboot"), proxies=self.proxyDict) as rReboot:
            if rReboot.status_code not in [200, 404]:
                rReboot.raise_for_status()

    # --- ADVANCED menu:

    def setBrandName(self, brandName: str):
        """Sets the brand name of the Pixelblaze (used by VARs to change the brand name that appears on the webUI).

        Args:
            brandName (str): The new name.
        """
        self.wsSendJson({"brandName": brandName}, expectedResponse=None)

    def setSimpleUiMode(self, doSimpleMode: bool):
        """Enables or disables "Simple UI Mode" which makes the UI more suitable for non-technical audiences.

        Args:
            doSimpleMode (bool): Whether to enable "Simple UI Mode".
        """
        self.wsSendJson({"simpleUiMode": doSimpleMode}, expectedResponse=None)

    def setLearningUiMode(self, doLearningMode: bool):
        """Enables or disables "Learning UI Mode" which has additional UI help for new users.

        Args:
            doLearningMode (bool): Whether to enable "Learning UI Mode".
        """
        self.wsSendJson({"learningUiMode": doLearningMode}, expectedResponse=None)

    def setSavePatternOnButton(self, doSave: bool, *, saveToFlash: bool = False):
        """Sets "Save pattern on button press" (v3 and later): the button remembers whichever pattern it lands on, so the Pixelblaze starts on it next time.

        Args:
            doSave (bool): True to save the pattern on button press.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        self.wsSendJson({"savePatternOnButton": doSave, "save": saveToFlash}, expectedResponse=None)

    # --- ADVANCED menu: convenience functions
    """The Pixelblaze API has functions to 'set' individual property values, 
    but can only 'get' property values as part of a JSON dictionary containing all the settings
    on a particular UI page. These functions will extract the property value from a 
    previously-fetched dictionary, if provided; otherwise they will fetch the settings anew."""

    def getBrandName(self, configSettings: dict = None) -> str:
        """Returns the brand name, if any, of this Pixelblaze (blank unless rebadged by a reseller).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            str: The brand name.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('brandName', None)

    def getSimpleUiMode(self, configSettings: dict = None) -> bool:
        """Returns whether "Simple UI Mode" is enabled.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: A boolean indicating whether "Simple UI Mode" is enabled.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('simpleUiMode', None)

    def getLearningUiMode(self, configSettings: dict = None) -> bool:
        """Returns whether "Learning UI Mode" is enabled.

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: A boolean indicating whether "Learning UI Mode" is enabled.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('learningUiMode', None)

    def getSavePatternOnButton(self, configSettings: dict = None) -> bool:
        """Gets "Save pattern on button press" (v3 and later).

        Args:
            configSettings (dict, optional): If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None.

        Returns:
            bool: The setting, or None on firmware without it.
        """
        if configSettings is None: configSettings = self.getConfigSettings()
        return configSettings.get('savePatternOnButton')

    # --- PRIVATE HELPER FUNCTIONS

    class deprecationReasons(IntEnum):
        renamed = 1
        functionalityChanged = 2
        notRequired = 3

    warningsGiven = []

    def __printDeprecationMessage(self, deprecationReason: deprecationReasons, oldFunction: str, newFunction: str):
        """For functions that have been deprecated, print an explanatory warning message the first time they are called.

        Args:
            deprecationReason (deprecationReasons): An enumerated value indicating which message to display.
            oldFunction (str): The old name of the function.
            newFunction (str): The new name of the function, where appropriate.
        """
        if not oldFunction in self.warningsGiven:
            self.warningsGiven.append(oldFunction)
            if deprecationReason == self.deprecationReasons.renamed:
                print(
                    f'[pixelblaze-client] Warning: function "{oldFunction}" has been renamed and this compatibility stub will be removed in a future release; to avoid disruption, modify your code to use the replacement function "{newFunction}".')
            elif deprecationReason == self.deprecationReasons.functionalityChanged:
                print(
                    f'[pixelblaze-client] Warning: function "{oldFunction}" has been changed and may not have the same behavior; review the changelog and (if necessary) modify your code to use the replacement function "{newFunction}".')
            elif deprecationReason == self.deprecationReasons.notRequired:
                print(
                    f'[pixelblaze-client] Warning: function "{oldFunction}" is no longer required and will be removed in a future release; you may safely remove it from your code.')

    def _clamp(self, n, smallest, largest):
        """
        Utility Method: Why doesn't Python have clamp()?
        """
        return max(smallest, min(n, largest))

    def _time_in_millis(self) -> int:
        """
        Utility Method: Returns current time in milliseconds
        """
        return int(round(time.time() * 1000))

    @staticmethod
    def _secondsToMillis(seconds: float) -> int:
        """
        Utility Method: Converts a seconds value from the Pixelblaze API to this library's milliseconds, keeping None.
        """
        return None if seconds is None else round(seconds * 1000)

    @staticmethod
    def _parseVersion(version: str) -> tuple:
        """
        Utility Method: Splits a firmware version string into (major, minor). The parts are integers and
        may be followed by a suffix, as in "3.71" and "4.0h".
        """
        match = re.match(r'(\d+)\.(\d+)', str(version))
        if match is None: raise ValueError(f"unrecognized firmware version {version!r}")
        return int(match.group(1)), int(match.group(2))

    def _versionMajorMinor(self) -> tuple:
        """
        Utility Method: Returns this Pixelblaze's firmware version as (major, minor).
        """
        return Pixelblaze._parseVersion(self.getVersion())

    # --- LEGACY FUNCTIONS (may be deprecated, removed or altered in the near future)
    #
    # Note to future editors: Some of these will probably need to stay around as a
    # simplified syntax "convenience" layer. In particular, the color control functions are handy
    # for home automation integrations. When deprecating or eliminating, make sure there's an
    # easy-to-use replacement in the current API.

    def pauseRenderer(self, doPause: bool):
        """Pause rendering. Lasts until unpaused or the Pixelblaze is reset.

        CAUTION: For advanced users only.  Only used to stop the render engine before
        sending new bytecode.

        If you don't know exactly why you want to do this, DON'T DO IT.

        Args:
            doPause (bool): If True, pause the render engine; if False, resume it.
        """
        self.wsSendJson({"pause": doPause}, expectedResponse="ack")

    def setActivePatternByName(self, patternName: str, *, saveToFlash: bool = False):
        """Sets the currently running pattern using a text name.

        Args:
            patternName (str): The name of the pattern.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        patternId = dict((value, key) for key, value in self.getPatternList().items()).get(patternName)
        self.setActivePattern(patternId, saveToFlash=saveToFlash)

    def controlExists(self, controlName: str, patternId: str = None) -> bool:
        """Tests whether the named control exists in the specified pattern.
        If no pattern is specified, the currently active pattern is assumed.

        Note that the active pattern can be undefined on a freshly started
        Pixelblaze until the pattern has been explicitly set.  This function
        also will return False if the active pattern is not available.

        Args:
            controlName (str): The name of the control.
            patternId (str, optional): The pattern in which to test for the presence of the control. Defaults to None.

        Returns:
            bool: True if the specified control exists, False otherwise.
        """
        result = self.getPatternControls(patternId)
        return True if controlName in result else False

    def getColorControlNames(self, patternId: str = None) -> list:
        """
        Returns a list of names of the specified pattern's rgbPicker or
        hsvPicker controls if any exist, None otherwise.  If the pattern
        argument is not specified, check the currently running pattern
        """
        controls = self.getActiveControls()
        if controls is None:
            return None

        # check for hsvPicker
        result = dict(filter(lambda ctl: "hsvPicker" in ctl[0], controls.items()))
        ctl_list = list(result.keys())

        # check for rgbPicker
        result = dict(filter(lambda ctl: "rgbPicker" in ctl[0], controls.items()))
        ctl_list += list(result.keys())

        return ctl_list if (len(ctl_list) > 0) else None

    def getColorControlName(self, patternId: str = None) -> str:
        """Returns the name of the specified pattern's first rgbPicker or
        hsvPicker control if one exists, or None otherwise.

        Args:
            patternId (str, optional): The pattern to search for color controls; or the currently active pattern if not specified. Defaults to None.

        Returns:
            str: The name of the specified pattern's first rgbPicker or hsvPicker control if one exists, or None otherwise.
        """
        result = self.getColorControlNames(patternId)
        if result is None:
            return result
        else:
            return result[0]

    def setColorControl(self, controlName: str, color, saveToFlash: bool = False):
        """Sets the 3-element color of the specified HSV or RGB color picker.

        Args:
            controlName (str): The name of the color control to change.
            color: RGB or HSV colors, with all values in the range 0-1.
            saveToFlash (bool, optional): If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False.
        """
        # based on testing w/Pixelblaze, no run-time length or range validation is performed
        # on color. Pixelblaze ignores extra elements, sets unspecified elements to zero,
        # takes only the fractional part of elements outside the range 0-1, and
        # does something (1-(n % 1)) for negative elements.
        self.setActiveControls({controlName: color}, saveToFlash=saveToFlash)

    def setCacheRefreshTime(self, seconds: int):
        """Set the interval, in seconds, after which calls to `getPatternList()` clear the pattern cache and fetch a new pattern list from the Pixelblaze.

        The Default is 600 seconds (10 minutes); the maximum allowable value is clamped to a million seconds (about 277 hours, or 11.5 days). Anything else would be excessive.

        Args:
            seconds (int): The maximum age of the pattern cache.
        """
        self.cacheRefreshInterval = 1000 * self._clamp(seconds, 0, 1000000)


# ----------------------------------------------------------------------------
#
#   ██████╗ ██████╗ ██████╗
#   ██╔══██╗██╔══██╗██╔══██╗
#   ██████╔╝██████╔╝██████╔╝
#   ██╔═══╝ ██╔══██╗██╔══██╗
#   ██║     ██████╔╝██████╔╝
#   ╚═╝     ╚═════╝ ╚═════╝
#   ╔═╗┬─┐ ┬┌─┐┬  ┌┐ ┬  ┌─┐┌─┐┌─┐  ╔╗ ┬┌┐┌┌─┐┬─┐┬ ┬  ╔╗ ┌─┐┌─┐┬┌─┬ ┬┌─┐
#   ╠═╝│┌┴┬┘├┤ │  ├┴┐│  ├─┤┌─┘├┤   ╠╩╗││││├─┤├┬┘└┬┘  ╠╩╗├─┤│  ├┴┐│ │├─┘
#   ╩  ┴┴ └─└─┘┴─┘└─┘┴─┘┴ ┴└─┘└─┘  ╚═╝┴┘└┘┴ ┴┴└─ ┴   ╚═╝┴ ┴└─┘┴ ┴└─┘┴
#
class PBB:
    """This class provides methods for importing, exporting, and manipulating the contents of a Pixelblaze Binary Backup, as created from the Settings menu on a Pixelblaze.

    **CREATION**
    - [`fromFile()`](method-fromfile)
    - [`fromIpAddress()`](method-fromipaddress)
    - [`fromPixelblaze()`](method-frompixelblaze)

    **PROPERTIES**
    - [`deviceName()`](method-devicename)
    - [`getFileList()`](method-getfilelist)

    **MANIPULATION**
    - [`getFile()`](method-getfile)/[`putFile()`](method-putfile)/[`deleteFile()`](method-deletefile)

    **PERSISTENCE**
    - [`toFile()`](method-tofile)
    - [`toIpAddress()`](method-toipaddress)
    - [`toPixelblaze()`](method-topixelblaze)

    Note:
        The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above.
    """
    # Members:
    __textData = None
    __fromDevice = None

    # private constructor
    def __init__(self, name: str, blob: bytes):
        """Initializes a new Pixelblaze Binary Backup (PBB) object.

        Args:
            id (str): The patternId of the pattern.
            blob (bytes): The binary contents of the pattern.

        Note:
            This method is not intended to be called directly; use the static methods `fromFile()`, `fromIpAddress()` or `fromPixelblaze()` methods to create and return a Pixelblaze Binary Backup (PBB) object.
        """
        self.__fromDevice = name
        self.__textData = blob

    # Static methods:
    @staticmethod
    def fromFile(
            fileName: str) -> 'PBB':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from a file on disk.

        Args:
            fileName (str): The filename of the Pixelblaze Binary Backup.

        Returns:
            PBB: A new Pixelblaze Binary Backup object.
        """
        return PBB(pathlib.Path(fileName).stem, pathlib.Path(fileName).read_text())

    @staticmethod
    def fromIpAddress(ipAddress: str, *, proxyUrl: str = None,
                      verbose: bool = False) -> 'PBB':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from a Pixelblaze specified by IP address.

        Args:
            ipAddress (str): The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1").
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
            verbose (bool, optional): A boolean specifying whether to print detailed progress statements. Defaults to False.

        Returns:
            PBB: A new Pixelblaze Binary Backup object.
        """
        # Make a connection to the Pixelblaze.
        with Pixelblaze(ipAddress, proxyUrl=proxyUrl) as pb:
            return PBB.fromPixelblaze(pb, verbose=verbose)

    @staticmethod
    def fromPixelblaze(pb: Pixelblaze, *,
                       verbose: bool = False) -> 'PBB':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from an existing Pixelblaze object.

        Args:
            pb (Pixelblaze): A Pixelblaze object.
            verbose (bool, optional): A boolean specifying whether to print detailed progress statements. Defaults to False.

        Returns:
            PBB: A new Pixelblaze Binary Backup object.
        """
        newOne = PBB(pb.ipAddress, json.dumps({"files": {}}, indent=2))
        #   Get the file list.
        for line in pb.getFileList(PBB.fileTypes.fileAll ^ PBB.fileTypes.fileSystem):
            filename = line.split('\t')[0]
            if verbose: print(f"  Downloading {filename}")
            contents = pb.getFile(filename)
            if not contents is None:
                newOne.putFile(filename, contents)
        return newOne

    # Class properties:
    @property
    def deviceName(self) -> str:
        """Gets the user-friendly name of the device from which this PixelBlazeBackup was made.

        Returns:
            str: The user-friendly name of the device from which this PixelBlazeBackup was made.
        """
        return self.__fromDevice

    # Class methods:
    class fileTypes(IntFlag):
        """A Pixelblaze contains Patterns, PatternSettings, Configs, Playlists, System and Other types of files."""
        fileConfig = 1
        filePattern = 2
        filePatternSetting = 4
        filePlaylist = 8
        fileSystem = 16
        fileOther = 32
        fileAll = fileConfig | filePattern | filePatternSetting | filePlaylist | fileSystem | fileOther

    def getFileList(self, fileTypes: fileTypes = fileTypes.fileAll) -> list[str]:
        """Returns a sorted list of the files contained in this PixelBlazeBackup.

        A file under "/p/" or "/x/" is a pattern, or the settings of a pattern, only when it is named for
        a pattern ID. Any other file there is a `fileOther`.

        Args:
            fileTypes (fileTypes, optional): An bitwise enumeration indicating the types of files to list. Defaults to fileTypes.fileAll.

        Returns:
            list[str]: A list of filenames.
        """
        fileList = []
        for fileName in json.loads(self.__textData.encode().decode('utf-8-sig'))['files']:
            # Filter the list depending on the fileTypes requested.
            # fileConfigs:
            if fileName[1:] in ["config.json", "config2.json", "obconf.dat", "pixelmap.txt", "pixelmap.dat",
                                "sensors.dat", "palettes.dat", "remotes.dat", "routes.dat", "inputs.dat"]:
                if not bool(fileTypes & self.fileTypes.fileConfig):
                    continue
            # filePatterns and filePatternSettings, which are named for a pattern ID. Any other file in these
            # directories, such as the "/p/tmp" of a save that did not finish, is a fileOther.
            elif (fileName.startswith("/p/") or fileName.startswith("/x/")) and Pixelblaze.isPatternId(fileName[3:].removesuffix(".c")):
                if fileName.endswith(".c"):
                    # filePatternSettings:
                    if not bool(fileTypes & self.fileTypes.filePatternSetting):
                        continue
                else:
                    # filePattern:
                    if not bool(fileTypes & self.fileTypes.filePattern):
                        continue
            # filePlaylists:
            elif fileName.startswith("/l/"):
                if not bool(fileTypes & self.fileTypes.filePlaylist):
                    continue
            # fileSystem:
            elif fileName.endswith(".gz"):
                if not bool(fileTypes & self.fileTypes.fileSystem):
                    continue
            # fileOthers:
            else:
                # Ignore the blank line returned by the '/list' endpoint.
                if not bool(fileTypes & self.fileTypes.fileOther):
                    continue

            # This file must have passed safely through all the filters.
            fileList.append(fileName)

        # Return the filtered list.
        fileList.sort()
        return fileList

    def getFile(self, fileName: str) -> bytes:
        """Returns the contents of a particular file contained in this PixelBlazeBackup.

        Args:
            fileName (str): The name of the file to be returned.

        Returns:
            bytes: The contents of the requested file.
        """
        return base64.b64decode(json.loads(self.__textData.encode().decode('utf-8-sig'))['files'][fileName])

    def putFile(self, fileName: str, fileContents: bytes):
        """Inserts or replaces the contents of a particular file into this PixelBlazeBackup.

        Args:
            fileName (str): The name of the file to be stored.
            fileContents (bytes): The contents of the file to be stored.
        """
        jsonContents = json.loads(self.__textData.encode().decode('utf-8-sig'))
        jsonContents.get('files', {})[fileName] = base64.b64encode(fileContents).decode('UTF-8')
        self.__textData = json.dumps(jsonContents, indent=2)

    def deleteFile(self, fileName: str):
        """Removes a particular file from this PixelBlazeBackup.

        Args:
            fileName (str): The name of the file to be deleted.
        """
        jsonContents = json.loads(self.__textData.encode().decode('utf-8-sig'))
        if jsonContents.get(fileName, None):
            del jsonContents[fileName]
            self.__textData = json.dumps(jsonContents, indent=2)

    def toFile(self, fileName: str = None, explode: bool = False):
        """Writes this Pixelblaze Binary Backup to a file on disk.

        Args:
            fileName (str, optional): If specified, the filename of the Pixelblaze Binary Backup to be created; otherwise the originating Pixelblaze name is used. Defaults to None.
            explode (bool, optional): If specified, also exports the files within the Pixelblaze Binary Backup to a subdirectory. Defaults to False.

        Raises:
            ValueError: If the backup holds a file whose name leads out of that subdirectory.
        """

        def safeFilename(unsafeName):
            # Sanitize filenames: Only '/' (U+002F SOLIDUS) is forbidden.
            # Other suitable candidates: '⁄' (U+2044 FRACTION SLASH); '∕' (U+2215 DIVISION SLASH); '⧸' (U+29F8 BIG SOLIDUS);
            #   '／' (U+FF0F FULLWIDTH SOLIDUS); and '╱' (U+2571 BOX DRAWINGS LIGHT DIAGONAL UPPER RIGHT TO LOWER LEFT).
            return unsafeName.replace("/", "∕")

        if fileName is None:
            path = pathlib.Path.cwd().joinpath(self.deviceName).with_suffix(".pbb")
        else:
            path = pathlib.Path(fileName).with_suffix(".pbb")
        with open(path, "w") as file:
            file.write(self.__textData)
        # If 'explode' is requested, export the contents of this Pixelblaze Binary Backup (PBB) as individual files.
        if explode is True:
            # Exploded files go in a subdirectory named after the Pixelblaze Binary Backup.
            path = pathlib.Path(path).with_suffix('')
            path.mkdir(parents=True, exist_ok=True)
            # Loop through the backup contents and save them appropriately.
            for fileName in self.getFileList(PBB.fileTypes.fileConfig):
                # Config files go in the "Configuration" subdirectory...
                configPath = path.joinpath("Configuration/")
                configPath.mkdir(parents=True, exist_ok=True)
                configPath.joinpath(fileName[1:]).write_bytes(self.getFile(fileName))
            for fileName in self.getFileList(PBB.fileTypes.filePlaylist):
                # Playlists go in the "Playlists" subdirectory...
                playlistPath = path.joinpath("Playlists/")
                playlistPath.mkdir(parents=True, exist_ok=True)
                playlistPath.joinpath("defaultPlaylist.json").write_bytes(self.getFile(fileName))
            for fileName in self.getFileList(PBB.fileTypes.filePattern | PBB.fileTypes.filePatternSetting):
                # Patterns go in the "Patterns" subdirectory...
                patternPath = path.joinpath("Patterns/")
                patternPath.mkdir(parents=True, exist_ok=True)
                if fileName.endswith('.c'):
                    # For pattern settings files, get the name from the original pattern. Settings can
                    # outlive their pattern, and are then named for the pattern ID.
                    settingsName = pathlib.Path(fileName[3:]).stem
                    if fileName[:-2] in self.getFileList(PBB.fileTypes.filePattern):
                        settingsName = safeFilename(PBP.fromBytes(settingsName, self.getFile(fileName[:-2])).name)
                    patternPath.joinpath(settingsName).with_suffix('.json').write_bytes(
                        self.getFile(fileName))
                else:
                    pbp = PBP.fromBytes(pathlib.Path(fileName[3:]).stem, self.getFile(fileName))
                    pbpPath = patternPath.joinpath(safeFilename(pbp.name)).with_suffix('.pbp')
                    pbp.toFile(pbpPath)
                    pbp.explode(pbpPath)
            for fileName in self.getFileList(PBB.fileTypes.fileOther):
                # And everything else (should just be the Icons) goes in the root directory...
                otherPath = path.joinpath(fileName[1:])
                # The name comes from the backup file, so it must not lead out of the subdirectory.
                if not otherPath.resolve().is_relative_to(path.resolve()):
                    raise ValueError(f"The backup has a file with a name that is not safe to export: {fileName}")
                otherPath.parent.mkdir(parents=True, exist_ok=True)  # "/p/tmp" has a directory of its own
                otherPath.write_bytes(self.getFile(fileName))

    def toIpAddress(self, ipAddress: str, *, proxyUrl: str = None, verbose: bool = False):
        """Restores the contents of this PixelBlazeBackup to a Pixelblaze identified by IP Address.

        Args:
            ipAddress (str): The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1").
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
            verbose (bool, optional): A boolean specifying whether to print detailed progress statements. Defaults to False.
        """
        # Make a connection to the Pixelblaze.
        with Pixelblaze(ipAddress, proxyUrl=proxyUrl) as pb:
            self.toPixelblaze(pb, verbose=verbose)

    def toPixelblaze(self, pb: Pixelblaze, *, verbose: bool = False):
        """Uploads the contents of this PixelBlazeBackup to the destination Pixelblaze.

        v4 firmware stores patterns in a different file format than v2 and v3. A pattern in the other format is recompiled with the destination's compiler.

        Args:
            pb (Pixelblaze): A Pixelblaze object.
            verbose (bool, optional): A boolean specifying whether to print detailed progress statements. Defaults to False.

        Raises:
            ValueError: If a pattern cannot be converted, or if the destination firmware is older than 3.70 and a playlist in the backup names a pattern that the backup does not have. Nothing on the Pixelblaze has been changed.
        """
        # Work out what to upload first. A pattern in the other firmware's file format is recompiled here, so
        # that one that does not convert stops the restore before anything is deleted.
        foreign, native = ("/p/", "/x/") if pb.getVersionMajor() >= 4 else ("/x/", "/p/")
        patternFiles = self.getFileList(PBB.fileTypes.filePattern | PBB.fileTypes.filePatternSetting)
        uploads = []
        migrated = set()
        failures = []
        for filename in self.getFileList():
            if filename in ["/index.html.gz", "/recovery.html.gz"]: continue
            contents = self.getFile(filename)
            if filename in patternFiles and filename.startswith(foreign):
                patternId = filename[3:].removesuffix(".c")
                if filename.endswith(".c"):
                    if patternId in migrated: filename = f"{native}{patternId}.c"
                else:
                    try:
                        pbp = PBP.fromBytes(patternId, contents)
                        if pbp.needsRecompile(pb):
                            contents = pbp.recompiled(pb).binaryData
                            filename = f"{native}{patternId}"
                            migrated.add(patternId)
                    except Exception as e:
                        failures.append(f"{filename} ({e})")
            uploads.append((filename, contents))
        if failures:
            raise ValueError(f"Restore not started, could not convert {', '.join(failures)}")

        # Firmware before 3.70 is soft-bricked by a playlist that names a pattern it cannot load, so such a
        # playlist must not be on the Pixelblaze at any point, including when a restore stops part way.
        # Playlists are therefore deleted first and uploaded last.
        if (pb.getVersionMajor(), pb.getVersionMinor()) < (3, 70):
            patternIds = {filename[3:] for filename, contents in uploads if filename.startswith(native) and Pixelblaze.isPatternId(filename[3:])}
            missing = [f"{item.get('id')} (in {filename})" for filename, contents in uploads if filename.startswith("/l/")
                       for item in json.loads(contents).get('items', []) if item.get('id') not in patternIds]
            if missing:
                raise ValueError(f"Restore not started, a playlist names patterns that are not in the backup: {', '.join(missing)}")

        # Delete all the files that are currently loaded on the Pixelblaze, excepting the WebApp itself and
        # config.json, which stays in place until the backup's copy overwrites it.
        deletions = pb.getFileList(PBB.fileTypes.fileAll ^ PBB.fileTypes.fileSystem)
        for filename in sorted(deletions, key=lambda filename: not filename.startswith("/l/")):
            if filename == "/config.json": continue
            if verbose: print(f"  Deleting {filename}")
            pb.deleteFile(filename)
        # Upload everything that's in this PixelBlazeBackup to the Pixelblaze.
        for filename, contents in sorted(uploads, key=lambda upload: upload[0].startswith("/l/")):
            if verbose: print(f"  Uploading {filename}")
            pb.putFile(filename, contents)
        # Send a reboot command so the Pixelblaze will recognize the new configuration.
        if verbose: print(f"  Rebooting {pb.ipAddress}")
        pb.reboot()


# ----------------------------------------------------------------------------
#
#   ██████╗ ██████╗ ██████╗
#   ██╔══██╗██╔══██╗██╔══██╗
#   ██████╔╝██████╔╝██████╔╝
#   ██╔═══╝ ██╔══██╗██╔═══╝
#   ██║     ██████╔╝██║
#   ╚═╝     ╚═════╝ ╚═╝
#   ╔═╗┬─┐ ┬┌─┐┬  ┌┐ ┬  ┌─┐┌─┐┌─┐  ╔╗ ┬┌┐┌┌─┐┬─┐┬ ┬  ╔═╗┌─┐┌┬┐┌┬┐┌─┐┬─┐┌┐┌
#   ╠═╝│┌┴┬┘├┤ │  ├┴┐│  ├─┤┌─┘├┤   ╠╩╗││││├─┤├┬┘└┬┘  ╠═╝├─┤ │  │ ├┤ ├┬┘│││
#   ╩  ┴┴ └─└─┘┴─┘└─┘┴─┘┴ ┴└─┘└─┘  ╚═╝┴┘└┘┴ ┴┴└─ ┴   ╩  ┴ ┴ ┴  ┴ └─┘┴└─┘└┘
#
class PBP:
    """This class represents a Pixelblaze Binary Pattern, as stored on the Pixelblaze filesystem or contained in a Pixelblaze Binary Backup.

    **CREATION**
    - [`fromBytes()`](method-frombytes)
    - [`fromFile()`](method-fromfile)
    - [`fromIpAddress()`](method-fromipaddress)
    - [`fromPixelblaze()`](method-frompixelblaze)
    - [`fromComponents()`](method-fromcomponents)

    **PROPERTIES**
    - [`id()`](method-id)
    - [`name()`](method-name)
    - [`jpeg()`](method-jpeg)
    - [`byteCode()`](method-bytecode)
    - [`sourceCode()`](method-sourcecode)
    - [`version()`](method-version)
    - [`binaryData()`](method-binarydata)

    **PERSISTENCE**
    - [`toFile()`](method-tofile)
    - [`toIpAddress()`](method-toipaddress)
    - [`toPixelblaze()`](method-topixelblaze)
    - [`needsRecompile()`](method-needsrecompile)/[`recompiled()`](method-recompiled)
    - [`toEPE()`](method-toepe)
    - [`explode()`](method-explode)


    Note:
        The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above.
    """
    # Members:
    __id = None
    __binaryData = None

    # The first 9 DWORDs of the binaryData is a header containing offsets to the components:
    #   0=version,
    #   1=nameOffset, 2=nameLength,
    #   3=jpegOffset, 4=jpegLength,
    #   5=bytecodeOffset, 6=bytecodeLength,
    #   7=sourceOffset, 8=sourceLength

    # private constructor
    def __init__(self, id: str, blob: bytes):
        """Initializes a new Pixelblaze Binary Pattern (PBP) object.

        Args:
            id (str): The patternId of the pattern.
            blob (bytes): The binary contents of the pattern.

        Note:
            This method is not intended to be called directly; use the static methods `fromBytes()`, `fromFile()`, `fromIpAddress()` or `fromPixelblaze()` methods to create and return a PBP object.
        """
        self.__id = id
        self.__binaryData = blob

    # Static methods:
    @staticmethod
    def fromBytes(patternId: str,
                  blob: bytes) -> 'PBP':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Pixelblaze Binary Pattern (PBP) whose contents are initialized from a bytes array.

        Args:
            patternId (str): A patternId for the Pixelblaze Binary Pattern to be created.
            blob (bytes): The binary contents of the Pixelblaze Binary Pattern to be created.

        Returns:
            PBP: A new Pixelblaze Binary Pattern object.
        """
        return PBP(patternId, blob)

    @staticmethod
    def fromFile(
            fileName: str) -> 'PBP':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Pixelblaze Binary Pattern (PBP) whose contents are loaded from a file on disk.

        Args:
            fileName (str): The name of the file to be loaded into a Pixelblaze Binary Pattern.

        Returns:
            PBP: A new Pixelblaze Binary Pattern object.
        """
        return PBP.fromBytes(pathlib.Path(fileName).stem, pathlib.Path(fileName).read_bytes())

    @staticmethod
    def fromIpAddress(ipAddress: str, patternId: str, *,
                      proxyUrl: str = None) -> 'PBP':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new pattern Pixelblaze Binary Pattern (PBP) whose contents are downloaded from a URL.

        Args:
            ipAddress (str): The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1").
            patternId (str): The patternId of the Pixelblaze Binary Pattern to be loaded from the Pixelblaze.
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.

        Returns:
            PBP: A new Pixelblaze Binary Pattern object.
        """
        # Make a connection to the Pixelblaze.
        with Pixelblaze(ipAddress, proxyUrl=proxyUrl) as pb:
            return PBP.fromPixelblaze(pb, patternId)

    @staticmethod
    def fromPixelblaze(pb: Pixelblaze,
                       patternId: str) -> 'PBP':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new pattern Pixelblaze Binary Pattern (PBP) whose contents are downloaded from an active Pixelblaze object.

        Args:
            pb (Pixelblaze): An active Pixelblaze object.
            patternId (str): The patternId of the Pixelblaze Binary Pattern to be loaded from the Pixelblaze.

        Returns:
            PBP: A new Pixelblaze Binary Pattern object.
        """
        return PBP.fromBytes(patternId, pb.getFile(pb.getPatternPath(patternId)))

    @staticmethod
    def fromComponents(patternId: str, *, name: str, previewImage: bytes, byteCode: bytes, sourceCode: str, version: int = 2) -> 'PBP':
        """Creates and returns a new Pixelblaze Binary Pattern (PBP) by building it from individual components.

        Args:
            patternId (str): The 17-character pattern ID.
            name (str): The human-readable pattern name.
            previewImage (bytes): JPEG preview image data.
            byteCode (bytes): Compiled bytecode.
            sourceCode (str): Pattern js source code (e.g. exported render function...).
            version (int, optional): The pattern file format version: 2 for v2 and v3 firmware, 3 for v4. Defaults to 2.

        Returns:
            PBP: A new Pixelblaze Binary Pattern object.
        """
        # Wrap source code in JSON container {"main": ...}, convert to string
        # This is required by the firmware to identify the source file.
        source_payload_str = json.dumps({"main": sourceCode}, separators=(',', ':'))
        
        # Encode components
        name_bytes = name.encode('utf-8')
        jpeg_bytes = previewImage
        bytecode_bytes = byteCode
        
        # Compress source code and encode as Uint8Array format (matching JavaScript)
        source_bytes = Pixelblaze._compress_to_uint8array(source_payload_str)

        # Calculate offsets (header is 36 bytes)
        header_size = 36
        name_offset = header_size
        name_length = len(name_bytes)

        jpeg_offset = name_offset + name_length
        jpeg_length = len(jpeg_bytes)

        bytecode_offset = jpeg_offset + jpeg_length
        bytecode_length = len(bytecode_bytes)

        source_offset = bytecode_offset + bytecode_length
        source_length = len(source_bytes)

        # Build header (9 DWORDs = 36 bytes, little-endian)
        # Format: version, nameOffset, nameLength, jpegOffset, jpegLength,
        #         bytecodeOffset, bytecodeLength, sourceOffset, sourceLength
        header = struct.pack('<9I',
            version,  # version (2 on v2 and v3 firmware, 3 on v4)
            name_offset, name_length,
            jpeg_offset, jpeg_length,
            bytecode_offset, bytecode_length,
            source_offset, source_length
        )

        # Concatenate all parts to create the binary blob
        blob = header + name_bytes + jpeg_bytes + bytecode_bytes + source_bytes

        return PBP.fromBytes(patternId, blob)

    # Class properties:
    @property
    def id(self) -> str:
        """Returns the patternId of the pattern contained in this Pixelblaze Binary Pattern (PBP).

        Returns:
            str: The patternId of the pattern contained in this Pixelblaze Binary Pattern (PBP).
        """
        return self.__id

    @property
    def name(self) -> str:
        """Returns the (human-readable) name of the pattern contained in this Pixelblaze Binary Pattern (PBP).

        Returns:
            str: The (human-readable) name of the pattern contained in this Pixelblaze Binary Pattern (PBP).
        """
        # Calculate the offset for this component.
        offsets = struct.unpack('<9I', self.__binaryData[:36])
        return self.__binaryData[offsets[1]:offsets[1] + offsets[2]].decode('UTF-8')

    @property
    def jpeg(self) -> bytes:
        """Returns (as a collection of bytes) the preview JPEG of the pattern contained in this Pixelblaze Binary Pattern (PBP).

        Returns:
            bytes: The preview JPEG of the pattern contained in this Pixelblaze Binary Pattern (PBP).
        """
        # Calculate the offset for this component.
        offsets = struct.unpack('<9I', self.__binaryData[:36])
        return self.__binaryData[offsets[3]:offsets[3] + offsets[4]]

    @property
    def byteCode(self) -> bytes:
        """Returns (as a collection of bytes) the bytecode of the pattern contained in this Pixelblaze Binary Pattern (PBP).

        Returns:
            bytes: The bytecode of the pattern contained in this Pixelblaze Binary Pattern (PBP).
        """
        # Calculate the offset for this component.
        offsets = struct.unpack('<9I', self.__binaryData[:36])
        return self.__binaryData[offsets[5]:offsets[5] + offsets[6]]

    @property
    def sourceCode(self) -> str:
        """Returns the source code of the pattern in this Pixelblaze Binary Pattern (PBP).

        Returns:
            str: The source code of the pattern as a JSON-encoded string.
        """
        # Calculate the offset for this component.
        offsets = struct.unpack('<9I', self.__binaryData[:36])
        return Pixelblaze._decompress_from_uint8array(self.__binaryData[offsets[7]:offsets[7] + offsets[8]])

    @property
    def version(self) -> int:
        """Returns the file format version of this Pixelblaze Binary Pattern (PBP).

        Returns:
            int: 2 for v2 and v3 firmware, 3 for v4.
        """
        return struct.unpack('<I', self.__binaryData[:4])[0]

    @property
    def binaryData(self) -> bytes:
        """Returns (as a collection of bytes) this Pixelblaze Binary Pattern (PBP) as stored on the Pixelblaze.

        Returns:
            bytes: The pattern file contents.
        """
        return self.__binaryData

    # Class methods:
    def toFile(self, fileName: str = None):
        """Saves this Pixelblaze Binary Pattern (PBP) to a file on disk.

        Args:
            fileName (str, optional): If provided, A name for the Pixelblaze Binary Pattern file to be created; otherwise, the name is derived from the patternId. Defaults to None.
        """
        if fileName is None:
            fileName = pathlib.Path.cwd().joinpath(self.id).with_suffix(".pbp")
        else:
            fileName = pathlib.Path(fileName).with_suffix(".pbp")
        with open(fileName, "wb") as file:
            file.write(self.__binaryData)

    def toIpAddress(self, ipAddress: str, *, proxyUrl: str = None):
        """Uploads this Pixelblaze Binary Pattern (PBP) to a Pixelblaze identified by its IP address.

        Args:
            ipAddress (str): The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1").
            proxyUrl (str, optional): The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None.
        """
        # Make a connection to the Pixelblaze.
        with Pixelblaze(ipAddress, proxyUrl=proxyUrl) as pb:
            self.toPixelblaze(pb)

    def toPixelblaze(self, pb: Pixelblaze):
        """Uploads this Pixelblaze Binary Pattern (PBP) to an active Pixelblaze object.

        Args:
            pb (Pixelblaze): An active Pixelblaze object.

        Raises:
            ValueError: If the Pixelblaze refuses the pattern, or if firmware that reports the result of a save (v3.21 and later) does not report it.
        """
        # Send via WebSocket using Packet Type 1 (putSourceCode / SAVEPROGRAMSOURCEFILE)
        # The firmware expects: patternId (17 bytes) + binary blob
        pbp = self
        if self.needsRecompile(pb):
            pbp = self.recompiled(pb)
        payload = pbp.__id.encode('utf-8') + pbp.__binaryData
        response = pb.wsSendBinary(pb.messageTypes.putSourceCode, payload, expectedResponse="ack")
        # From v3.21 the ack of the last chunk carries saveProgramSourceFile, the result of the save, which is
        # how the webUI knows the pattern was saved. An ack without it is not the result.
        if (pb.getVersionMajor(), pb.getVersionMinor()) >= (3, 21):
            if response is not None and 'saveProgramSourceFile' not in json.loads(response):
                response = pb.wsReceive(textKeys={"saveProgramSourceFile"}, timeout=pb.default_binary_ack_timeout)
            if response is None:
                raise ValueError(f"Pixelblaze did not confirm that it saved pattern {self.__id}")
        if response is not None and json.loads(response).get('saveProgramSourceFile') is False:
            raise ValueError(f"Pixelblaze refused to save pattern {self.__id}")

    def needsRecompile(self, pb: Pixelblaze) -> bool:
        """Returns whether this pattern's file format differs from the one a Pixelblaze's firmware uses.

        Args:
            pb (Pixelblaze): The Pixelblaze the pattern would be sent to.

        Returns:
            bool: True if the pattern must be recompiled before that Pixelblaze can load it.
        """
        return (self.version == 3) != (pb.getProgramFileVersion() == 3)

    def recompiled(self, pb: Pixelblaze) -> 'PBP':
        """Returns a copy of this pattern compiled for a Pixelblaze's firmware, keeping the id, name, preview and source.

        Args:
            pb (Pixelblaze): The Pixelblaze whose compiler and file format to use.

        Returns:
            PBP: The recompiled pattern.
        """
        offsets = struct.unpack('<9I', self.__binaryData[:36])
        sources = self.__binaryData[offsets[7]:offsets[7] + offsets[8]]
        byteCode = pb.compilePattern(json.loads(self.sourceCode)['main'])
        parts = [self.name.encode('utf-8'), self.jpeg, byteCode, sources]
        header = [pb.getProgramFileVersion()]
        offset = 36
        for part in parts:
            header += [offset, len(part)]
            offset += len(part)
        return PBP(self.__id, struct.pack('<9I', *header) + b''.join(parts))

    def toEPE(
            self) -> 'EPE':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates a new Electromage Pattern Export (EPE) and initializes it from the contents of this Pixelblaze Binary Pattern (PBP).

        Returns:
            EPE: A new Electromage Pattern Export object.
        """
        epe = {
            'name': self.name,
            'id': self.id,
            'sources': json.loads(self.sourceCode),
            'preview': base64.b64encode(self.jpeg).decode('UTF-8')
        }
        return EPE.fromBytes(json.dumps(epe, indent=2))

    def explode(self, path: str = None):
        """Exports all the components of this Pixelblaze Binary Pattern (PBP) as separate files.

        Args:
            path (str, optional): If provided, a pathname for the folder in which to export the components; otherwise derived from the patternId. Defaults to None.
        """
        # Get a Path to help with creating filenames.
        if path is None: path = pathlib.Path.cwd().joinpath(self.id)
        patternPath = pathlib.Path(path)

        # ...the human-readable name.
        with open(patternPath.with_suffix('.metadata'), 'w') as outfile:
            outfile.write(self.name)

        # ...the preview image.
        with open(patternPath.with_suffix('.jpg'), 'wb') as outfile:
            outfile.write(self.jpeg)

        # ...the human-readable source code.
        with open(patternPath.with_suffix('.js'), 'w') as outfile:
            outfile.write(json.loads(self.sourceCode)['main'])

        # ...the bytecode.
        with open(patternPath.with_suffix('.bytecode'), 'wb') as outfile:
            outfile.write(self.byteCode)

        # and combine the above into a portable JSON archive (.EPE)
        self.toEPE().toFile(patternPath.with_suffix('.epe'))


# ----------------------------------------------------------------------------
#
#   ███████╗██████╗ ███████╗
#   ██╔════╝██╔══██╗██╔════╝
#   █████╗  ██████╔╝█████╗
#   ██╔══╝  ██╔═══╝ ██╔══╝
#   ███████╗██║     ███████╗
#   ╚══════╝╚═╝     ╚══════╝
#   ╔═╗┬  ┌─┐┌─┐┌┬┐┬─┐┌─┐┌┬┐┌─┐┌─┐┌─┐  ╔═╗┌─┐┌┬┐┌┬┐┌─┐┬─┐┌┐┌  ╔═╗─┐ ┬┌─┐┌─┐┬─┐┌┬┐
#   ║╣ │  ├┤ │   │ ├┬┘│ ││││├─┤│ ┬├┤   ╠═╝├─┤ │  │ ├┤ ├┬┘│││  ║╣ ┌┴┬┘├─┘│ │├┬┘ │
#   ╚═╝┴─┘└─┘└─┘ ┴ ┴└─└─┘┴ ┴┴ ┴└─┘└─┘  ╩  ┴ ┴ ┴  ┴ └─┘┴└─┘└┘  ╚═╝┴ └─┴  └─┘┴└─ ┴
#
class EPE:
    """This class provides methods for importing, exporting, and manipulating the contents of an Electromage Pattern Export (EPE), as exported from the Patterns list on a Pixelblaze.

    **CREATION**
    - [`fromBytes()`](method-frombytes)
    - [`fromFile()`](method-fromfile)

    **PROPERTIES**
    - [`patternId()`](method-patternid)
    - [`patternName()`](method-patternname)
    - [`sourceCode()`](method-sourcecode)
    - [`previewImage()`](method-previewimage)

    **PERSISTENCE**
    - [`toFile()`](method-tofile)
    - [`explode()`](method-explode)

    Note:
        The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above.
    """
    # Members:
    __textData = None

    # private constructor
    def __init__(self, blob: bytes):
        """Initializes a new Electromage Pattern Export (EPE) object.

        Args:
            blob (bytes): The contents of the Electromage Pattern Export (EPE).

        Note:
            This method is not intended to be called directly; use the static methods `fromBytes()` or `fromFile()` to create and return an Electromage Pattern Export object.
        """
        self.__textData = blob

    # Static methods:
    @staticmethod
    def fromBytes(
            blob: bytes) -> 'EPE':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new Electromage Pattern Export (EPE) whose contents are loaded from a bytes array.

        Args:
            blob (bytes): The data from which to create the Electromage Pattern Export (EPE).

        Returns:
            EPE: A new Electromage Pattern Export (EPE) object.
        """
        return EPE(blob)

    @staticmethod
    def fromFile(
            fileName: str) -> 'EPE':  # 'Quoted' to defer resolution of forward reference; or could use 'from __future__ import annotations'
        """Creates and returns a new portable pattern EPE whose contents are loaded from a file on disk.

        Args:
            fileName (str): The name of the file from which to create the Electromage Pattern Export (EPE).

        Returns:
            EPE: A new Electromage Pattern Export (EPE) object.
        """
        with open(fileName, "r") as file:
            return EPE.fromBytes(file.read())

    # Class properties:
    @property
    def patternId(self) -> str:
        """Returns the patternId of the pattern contained in this Electromage Pattern Export (EPE).

        Returns:
            str: The patternId of the pattern contained in this Electromage Pattern Export (EPE).
        """
        return json.loads(self.__textData)['id']

    @property
    def patternName(self) -> str:
        """Returns the human-readable name of the pattern in this Electromage Pattern Export (EPE).

        Returns:
            str: The human-readable name of the pattern contained in this Electromage Pattern Export (EPE).
        """
        return json.loads(self.__textData)['name']

    @property
    def sourceCode(self) -> str:
        """Returns the source code of the pattern contained in this Electromage Pattern Export (EPE).

        Returns:
            str: The sourceCode of the pattern contained in this Electromage Pattern Export (EPE).
        """
        # if @wizard ever implements code sharing this may need to change (remove ['main']?).
        return json.loads(self.__textData)['sources']['main']

    @property
    def previewImage(self) -> bytes:
        """Returns (as bytes) the preview JPEG of the pattern contained in this Electromage Pattern Export (EPE).

        Returns:
            bytes: The preview JPEG of the pattern contained in this Electromage Pattern Export (EPE).
        """
        return json.loads(self.__textData)['preview']

    # Class methods:
    def toFile(self, fileName: str = None):
        """Saves this Electromage Pattern Export (EPE) to a file on disk.

        Args:
            fileName (str, optional): If provided, a name for the file to be created; otherwise derived from the patternId. Defaults to None.
        """
        if fileName is None:
            fileName = pathlib.Path.cwd().joinpath(self.patternId).with_suffix(".epe")
        with open(fileName, "w") as file:
            file.write(self.__textData)

    def explode(self, path: str):
        """Exports the components of this Electromage Pattern Export (EPE) to separate files.

        Args:
            path (str): If provided, a pathname for the folder in which to export the components; otherwise derived from the patternId. Defaults to None.
        """
        # Get a Path to help with creating filenames.
        if path is None: path = pathlib.Path.cwd().joinpath(self.patternId)
        patternPath = pathlib.Path(path)

        # ...the human-readable name.
        with open(patternPath.with_suffix('.metadata'), 'w') as outfile:
            outfile.write(self.patternName)

        # ...the preview image.
        with open(patternPath.with_suffix('.jpg'), 'wb') as outfile:
            outfile.write(self.previewImage)

        # ...the human-readable source code.
        with open(patternPath.with_suffix('.js'), 'w') as outfile:
            outfile.write(self.sourceCode)


# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
#
#   ██████╗ ███████╗
#   ██╔══██╗██╔════╝
#   ██████╔╝█████╗  
#   ██╔═══╝ ██╔══╝  
#   ██║     ███████╗
#   ╚═╝     ╚══════╝
#   ╔═╗┬─┐ ┬┌─┐┬  ┌┐ ┬  ┌─┐┌─┐┌─┐  ╔═╗┌┐┌┬ ┬┌┬┐┌─┐┬─┐┌─┐┌┬┐┌─┐┬─┐
#   ╠═╝│┌┴┬┘├┤ │  ├┴┐│  ├─┤┌─┘├┤   ║╣ ││││ ││││├┤ ├┬┘├─┤ │ │ │├┬┘
#   ╩  ┴┴ └─└─┘┴─┘└─┘┴─┘┴ ┴└─┘└─┘  ╚═╝┘└┘└─┘┴ ┴└─┘┴└─┴ ┴ ┴ └─┘┴└─
#
class PixelblazeEnumerator:
    """
    Listens on a network to detect available Pixelblazes, which the user can then list
    or open as Pixelblaze objects.  Also provides time synchronization services for
    running synchronized patterns on a network of Pixelblazes.
    """
    PORT = 1889
    SYNC_ID = 890
    BEACON_PACKET = 42
    TIMESYNC_PACKET = 43
    DEVICE_TIMEOUT = 30000
    LIST_CHECK_INTERVAL = 5000

    listTimeoutCheck = 0
    isRunning = False
    threadObj = None
    listener = None
    devices = dict()
    autoSync = False

    def __init__(self, hostIP="0.0.0.0"):
        """
        Create an object that listens continuously for Pixelblaze beacon
        packets, maintains a list of Pixelblazes and supports synchronizing time
        on multiple Pixelblazes to allows them to run patterns simultaneously.
        Takes the IPv4 address of the interface to use for listening on the calling computer.
        Listens on all available interfaces if hostIP is not specified.
        """
        self.start(hostIP)

    def __del__(self):
        self.stop()

    def _time_in_millis(self):
        """
        Utility Method: Returns last 32 bits of the current time in milliseconds
        """
        return int(round(time.time() * 1000)) % 0xFFFFFFFF

    def _unpack_beacon(self, data):
        """
        Utility Method: Unpacks data from a Pixelblaze beacon
        packet, returning a 3 element list which contains
        (packet_type, sender_id, sender_time)
        """
        return struct.unpack("<LLL", data)

    def _pack_timesync(self, now, sender_id, sender_time):
        """
        Utility Method: Builds a Pixelblaze timesync packet from
        supplied data.
        """
        return struct.pack("<LLLLL", self.TIMESYNC_PACKET, self.SYNC_ID,
                           now, sender_id, sender_time)

    def _set_timesync_id(self, id):
        """Utility Method:  Sets the PixelblazeEnumerator object's network
           id for time synchronization. At the moment, any 32 bit value will
           do, and calling this method does (almost) nothing.  In the
           future, the ID might be used to determine priority among multiple time sources.
        """
        self.SYNC_ID = id

    def setDeviceTimeout(self, ms):
        """
        Sets the interval in milliseconds which the enumerator will wait without
        hearing from a device before removing it from the active devices list.

        The default timeout is 30000 (30 seconds).
        """
        self.DEVICE_TIMEOUT = ms

    def enableTimesync(self):
        """
        Instructs the PixelblazeEnumerator object to automatically synchronize
        time on all Pixelblazes. (Note that time synchronization
        is off by default when a new PixelblazeEnumerator is created.)
        """
        self.autoSync = True

    def disableTimesync(self):
        """
        Turns off the time synchronization -- the PixelblazeEnumerator will not
        automatically synchronize Pixelblazes.
        """
        self.autoSync = False

    def start(self, hostIP):
        """
        Open socket for listening to Pixelblaze datagram traffic,
        set appropriate options and bind to specified interface and
        start listener thread.

        Raises:
            OSError: If UDP port 1889 cannot be bound (typically because another
                listener already holds it). See `openBeaconSocket`.
        """
        self.listener = openBeaconSocket(hostIP)
        self.threadObj = threading.Thread(target=self._listen)
        self.isRunning = True
        self.listTimeoutCheck = 0
        self.threadObj.start()
        return True

    def stop(self):
        """
        Stop listening for datagrams, terminate listener thread and close socket.
        """
        if self.listener is None:
            return
        else:
            self.isRunning = False
            self.threadObj.join()
            time.sleep(0.5)
            self.listener.close()
            self.threadObj = None
            self.listener = None

    def _send_timesync(self, now, sender_id, sender_time, addr):
        """
        Utility Method: Composes and sends a timesync packet to a single Pixelblaze
        """
        try:
            self.listener.sendto(self._pack_timesync(now, sender_id, sender_time), addr)

        except socket.error as e:
            print(e)
            self.stop()

    def _listen(self):
        """
        Internal Method: Datagram listener thread handler -- loop and listen.
        """

        while self.isRunning:
            data, addr = self.listener.recvfrom(1024)
            now = self._time_in_millis()
            if len(data) < 12:
                continue  # not a Pixelblaze packet; a beacon is 12 bytes, a timeSync 20

            # check the list periodically,and remove devices we haven't seen in a while
            if (now - self.listTimeoutCheck) >= self.LIST_CHECK_INTERVAL:
                newlist = dict()

                for dev, record in self.devices.items():
                    if (now - record["timestamp"]) <= self.DEVICE_TIMEOUT:
                        newlist[dev] = record

                self.devices = newlist
                self.listTimeoutCheck = now

            # when we receive a beacon packet from a Pixelblaze,
            # update device record and timestamp in our device list
            pkt = self._unpack_beacon(data[:12])
            if pkt[0] == self.BEACON_PACKET:
                # add pixelblaze to list of devices
                self.devices[pkt[1]] = {"address": addr,
                                        "timestamp": now,
                                        "sender_id": pkt[1],
                                        "sender_time": pkt[2]}

                # immediately send timesync if enabled
                if self.autoSync:  # send
                    self._send_timesync(now, pkt[1], pkt[2], addr)

            elif pkt[0] == self.TIMESYNC_PACKET:  # always defer to other time sources
                if self.autoSync:
                    self.disableTimesync()

    def getPixelblazeList(self):
        dev = []
        for record in self.devices.values():
            dev.append(record["address"][0])  # just the ip
        return dev



#
#   ███████╗██████╗ 
#   ██╔════╝██╔══██╗
#   ███████╗██████╔╝
#   ╚════██║██╔═══╝ 
#   ███████║██║     
#   ╚══════╝╚═╝     
#   ╔═╗┌─┐┌┐┌┌─┐┌─┐┬─┐  ╔═╗┌─┐┌─┐┬┌─┌─┐┌┬┐
#   ╚═╗├┤ │││└─┐│ │├┬┘  ╠═╝├─┤│  ├┴┐├┤  │ 
#   ╚═╝└─┘┘└┘└─┘└─┘┴└─  ╩  ┴ ┴└─┘┴ ┴└─┘ ┴ 
#
class SensorPacket:
    """This class builds and parses the UDP datagrams that carry Sensor Expansion Board readings to Pixelblazes.

    A Pixelblaze that leads a sync group broadcasts its Sensor Board readings to
    the group as "expansion board" datagrams on port 1889, and any Pixelblaze
    whose source preference for that reading is `sensorSources.preferRemote`
    uses them in place of its own. Nothing in the packet is specific to real
    hardware, so a host program can synthesize the readings and drive
    sound-reactive patterns with no board attached anywhere on the network.

    This is far cheaper for the Pixelblaze than pushing the same values with
    [`setActiveVariables()`](#method-setactivevariables): one 104-byte datagram
    replaces a websocket frame of JSON that the device has to parse on the
    thread that renders patterns. Updates can run at the board's native ~40Hz
    without costing framerate, and one broadcast reaches every Pixelblaze on the
    network at once.

    **WIRE FORMAT** (little-endian, 104 bytes)

    | Offset | Type       | Field                                       |
    | -----: | ---------- | ------------------------------------------- |
    |      0 | uint32     | packet type (50, "expansion board")         |
    |      4 | uint32     | sender id                                   |
    |      8 | uint32     | sender time, in milliseconds                |
    |     12 | uint8      | expansion type (1, an SB1.0 sensor board)   |
    |     13 | uint8[3]   | padding                                     |
    |     16 | uint16[32] | frequencyData                               |
    |     80 | uint16     | energyAverage                               |
    |     82 | uint16     | maxFrequencyMagnitude                       |
    |     84 | uint16     | maxFrequency, in Hz                         |
    |     86 | int16[3]   | accelerometer                               |
    |     92 | uint16     | light                                       |
    |     94 | uint16[5]  | analogInputs                                |

    Everything from offset 16 on is the sensor board's own SB1.0 serial frame
    with its "SB1.0" and "END" delimiters stripped.

    **SCALING**

    The wire carries integers; patterns see floats. Readings that a pattern
    reads as 0.0-1.0 (`frequencyData`, `energyAverage`, `maxFrequencyMagnitude`,
    `light`, `analogInputs`) are sent as `value * 65536`, clamped to a uint16;
    `accelerometer` is bipolar and is sent as `value * 32768` as an int16.
    `maxFrequency` is not scaled at all -- it is a frequency in Hz.

    Measured on firmware 3.70 by sending known values and reading the pattern's
    globals back with `getVars`: `light` 8192 -> 0.125, `frequencyData[8]` 8192
    -> 0.125, `frequencyData[16]` 16384 -> 0.25, `energyAverage` 16384 -> 0.25,
    `maxFrequency` 1170 -> 1170. So the same reading sent as a datagram or with
    [`setActiveVariables()`](#method-setactivevariables) reaches the pattern as
    the same number.

    **CREATION**
    - [`pack()`](#method-pack)

    **PARSING**
    - [`unpack()`](#method-unpack)
    """

    PORT = 1889
    """The UDP port Pixelblazes listen on for discovery and expansion traffic."""

    PACKET_TYPE = 50
    """The Pixelblaze discovery packet type for expansion board data."""

    EXPANSION_TYPE_SB10 = 1
    """The expansion type identifying an SB1.0 sensor board frame."""

    BIN_COUNT = 32
    """The number of frequency bins in a sensor board frame."""

    FRAME_SIZE = 104
    """The total size, in bytes, of a sensor board datagram."""

    UNIT_SCALE = 65536
    """Multiplier converting a pattern's 0.0-1.0 reading to its uint16 on the wire."""

    ACCEL_SCALE = 32768
    """Multiplier converting a pattern's -1.0-1.0 accelerometer reading to its int16 on the wire."""

    # <type, senderId, senderTime, expansionType, 3 padding bytes>
    _header = struct.Struct("<IIIB3x")
    # The SB1.0 frame: <frequencyData[32], energyAverage, maxFrequencyMagnitude,
    #                   maxFrequency, accelerometer[3], light, analogInputs[5]>
    _body = struct.Struct("<32HHHH3hH5H")

    @staticmethod
    def _packUnit(value: float) -> int:
        """Internal method: converts a 0.0-1.0 reading to the uint16 sent on the wire."""
        return min(65535, max(0, int(round(float(value) * SensorPacket.UNIT_SCALE))))

    @staticmethod
    def _packSigned(value: float) -> int:
        """Internal method: converts a -1.0-1.0 reading to the int16 sent on the wire."""
        return min(32767, max(-32768, int(round(float(value) * SensorPacket.ACCEL_SCALE))))

    @staticmethod
    def _packHertz(value: float) -> int:
        """Internal method: converts a frequency in Hz to the uint16 sent on the wire."""
        return min(65535, max(0, int(round(float(value)))))

    @staticmethod
    def _fixedList(values, length: int, name: str) -> list:
        """Internal method: validates that an optional sequence is the right length."""
        if values is None: return [0.0] * length
        values = list(values)
        if len(values) != length:
            raise ValueError(f"{name} must have exactly {length} elements, got {len(values)}")
        return values

    @classmethod
    def pack(cls, *, frequencyData=None, energyAverage: float = 0.0, maxFrequency: float = 0.0,
             maxFrequencyMagnitude: float = 0.0, accelerometer=None, light: float = 0.0,
             analogInputs=None, senderId: int = 0, senderTime: int = None) -> bytes:
        """Builds a sensor board datagram from pattern-scale readings.

        Every reading is optional; anything omitted is sent as zero, which is
        what a real sensor board reports for a sensor that sees nothing.

        Args:
            frequencyData (optional): 32 frequency bin magnitudes, each 0.0-1.0. Defaults to all zeroes.
            energyAverage (float, optional): Overall loudness, 0.0-1.0. Defaults to 0.
            maxFrequency (float, optional): Frequency of the loudest bin, in Hz. Defaults to 0.
            maxFrequencyMagnitude (float, optional): Magnitude of the loudest bin, 0.0-1.0. Defaults to 0.
            accelerometer (optional): 3 axes, each -1.0-1.0. Defaults to all zeroes.
            light (float, optional): Ambient light level, 0.0-1.0. Defaults to 0.
            analogInputs (optional): 5 analog inputs, each 0.0-1.0. Defaults to all zeroes.
            senderId (int, optional): Identifies this sender to the Pixelblaze. Defaults to 0.
            senderTime (int, optional): Sender timestamp in milliseconds; the current time if omitted.

        Returns:
            bytes: A datagram of `FRAME_SIZE` bytes, ready to send to port `PORT`.
        """
        if senderTime is None: senderTime = int(round(time.time() * 1000)) & 0xFFFFFFFF

        bins = cls._fixedList(frequencyData, cls.BIN_COUNT, "frequencyData")
        accel = cls._fixedList(accelerometer, 3, "accelerometer")
        analog = cls._fixedList(analogInputs, 5, "analogInputs")

        return cls._header.pack(
            cls.PACKET_TYPE, senderId & 0xFFFFFFFF, senderTime & 0xFFFFFFFF, cls.EXPANSION_TYPE_SB10
        ) + cls._body.pack(
            *[cls._packUnit(v) for v in bins],
            cls._packUnit(energyAverage),
            cls._packUnit(maxFrequencyMagnitude),
            cls._packHertz(maxFrequency),
            *[cls._packSigned(v) for v in accel],
            cls._packUnit(light),
            *[cls._packUnit(v) for v in analog],
        )

    @classmethod
    def unpack(cls, data: bytes) -> dict:
        """Parses a sensor board datagram back into pattern-scale readings.

        Args:
            data (bytes): A datagram received on port `PORT`.

        Returns:
            dict: The readings, keyed as they are named in patterns, plus `senderId` and `senderTime`.

        Raises:
            ValueError: If the datagram is not an SB1.0 expansion board packet of the expected size.
        """
        if len(data) != cls.FRAME_SIZE:
            raise ValueError(f"Expected a {cls.FRAME_SIZE}-byte sensor packet, got {len(data)} bytes")

        packetType, senderId, senderTime, expansionType = cls._header.unpack_from(data, 0)
        if packetType != cls.PACKET_TYPE:
            raise ValueError(f"Expected packet type {cls.PACKET_TYPE}, got {packetType}")
        if expansionType != cls.EXPANSION_TYPE_SB10:
            raise ValueError(f"Expected expansion type {cls.EXPANSION_TYPE_SB10}, got {expansionType}")

        fields = cls._body.unpack_from(data, cls._header.size)
        return {
            "senderId": senderId,
            "senderTime": senderTime,
            "frequencyData": [v / cls.UNIT_SCALE for v in fields[0:32]],
            "energyAverage": fields[32] / cls.UNIT_SCALE,
            "maxFrequencyMagnitude": fields[33] / cls.UNIT_SCALE,
            "maxFrequency": float(fields[34]),
            "accelerometer": [v / cls.ACCEL_SCALE for v in fields[35:38]],
            "light": fields[38] / cls.UNIT_SCALE,
            "analogInputs": [v / cls.UNIT_SCALE for v in fields[39:44]],
        }


class SensorSender:
    """This class streams synthesized Sensor Expansion Board readings to one or more Pixelblazes over UDP.

    Example:
        # Feed a spectrum to every Pixelblaze on the network at 40Hz.
        with SensorSender(["255.255.255.255"]) as sender:
            while capturing:
                sender.send(frequencyData=bins, energyAverage=loudness,
                            maxFrequency=peakHz, maxFrequencyMagnitude=peakMagnitude)

    The receiving Pixelblaze only uses these readings if its source preference
    for them is `Pixelblaze.sensorSources.preferRemote` -- see
    [`setSensorSources()`](#method-setsensorsources). The preference is a
    preference, though, not a switch: a Pixelblaze with no local sensor board
    falls back to remote data regardless.

    **The pattern has to be (re)loaded after the frames start arriving.** The
    firmware binds a pattern's sensor globals to their source when the pattern
    loads, so a pattern that was already running when streaming began keeps
    using its own simulated values -- the frames arrive and are ignored, which
    looks exactly like the packets being malformed. Send a few frames, then
    call [`reloadActivePattern()`](#method-reloadactivepattern) once.

    Nothing else is required: unicast and broadcast both work, `senderTime` can
    be anything, the source port doesn't matter, and no sync-group or leader
    relationship is needed. Once bound, a pattern keeps the last frame it was
    sent -- on 3.70 it was still showing it 100 seconds after the stream
    stopped, and reloading the pattern doesn't restore simulation -- so a
    sender that is shutting down should send a frame of zeroes rather than just
    stopping, or the pattern freezes on whatever was playing. Verified against
    firmware 3.70.

    See [`SensorPacket`](#class-sensorpacket) for the datagram itself.
    """

    def __init__(self, targets, *, senderId: int = None, port: int = None, sock=None):
        """Opens a socket for sending sensor data to the given Pixelblazes.

        Args:
            targets: IP addresses (or hostnames) to send to. "255.255.255.255" reaches every Pixelblaze on the network.
            senderId (int, optional): Identifies this sender to the Pixelblazes. A random id is generated if omitted.
            port (int, optional): The destination port. Defaults to `SensorPacket.PORT` (1889).
            sock (optional): An existing datagram socket to send from; one is created (and closed by `close()`) if omitted.

        Raises:
            ValueError: If no targets are given.
        """
        self.targets = [socket.gethostbyname(t) for t in targets]
        if len(self.targets) == 0:
            raise ValueError("SensorSender requires at least one target address")

        self.port = SensorPacket.PORT if port is None else port
        self.senderId = random.getrandbits(32) if senderId is None else senderId
        self.frameCount = 0

        self.ownsSocket = sock is None
        self.socket = sock
        if self.socket is None:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # Needed for 255.255.255.255; harmless for unicast targets.
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    def __enter__(self):
        """Internal class method for resource management.

        Returns:
            SensorSender: This object.
        """
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Internal class method for resource management."""
        self.close()

    def send(self, **readings) -> bytes:
        """Builds a sensor board datagram and sends it to every target.

        Args:
            **readings: Any of the readings accepted by [`SensorPacket.pack()`](#method-pack).

        Returns:
            bytes: The datagram that was sent.
        """
        readings.setdefault("senderId", self.senderId)
        packet = SensorPacket.pack(**readings)
        for target in self.targets:
            self.socket.sendto(packet, (target, self.port))
        self.frameCount += 1
        return packet

    def close(self):
        """Closes the socket, if this object opened it."""
        if self.socket is not None and self.ownsSocket:
            self.socket.close()
        self.socket = None
