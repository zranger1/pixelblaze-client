<!-- markdownlint-disable -->

<a href="../pixelblaze/pixelblaze.py#L0"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

# <kbd>module</kbd> `pixelblaze`
A library that provides a simple, synchronous interface for communicating with and controlling Pixelblaze LED controllers. 

This module contains the following classes: 


- [`Pixelblaze`](#class-pixelblaze): an object for controlling Pixelblazes. 


- [`PBB`](#class-pbb): an object for creating and manipulating Pixelblaze Binary Backups. 


- [`PBP`](#class-pbp): an object for creating and manipulating Pixelblaze Binary Patterns. 


- [`EPE`](#class-epe): an object for creating and manipulating Electromage Pattern Exports. 

**Global Variables**
---------------
- **BEACON_PORT**

---

<a href="../pixelblaze/pixelblaze.py#L114"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>function</kbd> `openBeaconSocket`

```python
openBeaconSocket(hostIP: str = '0.0.0.0', timeout: float = None) → socket
```

Open a UDP socket bound to the Pixelblaze discovery port (1889). 

Shared by the two beacon listeners. Sets SO_REUSEADDR and, where the platform has it, SO_REUSEPORT: on macOS and the BSDs SO_REUSEADDR alone does not let two wildcard UDP binders share a port, and beacons are broadcast, so every SO_REUSEPORT socket still receives each one. That is what lets `pb find`, `pb top`, and a Firestorm all listen at once. 



**Args:**
 
 - <b>`hostIP`</b> (str, optional):  Interface address to bind. Defaults to all interfaces. 
 - <b>`timeout`</b> (float, optional):  Socket timeout in seconds; None for blocking. 



**Returns:**
 
 - <b>`socket.socket`</b>:  The bound socket. 



**Raises:**
 
 - <b>`OSError`</b>:  If the port cannot be bound, with a message naming the usual 
 - <b>`cause (another listener already holds UDP`</b>: 1889) and how to check. 
 - <b>`Deliberately not swallowed`</b>:  a listener that silently never binds looks exactly like a network with no Pixelblazes on it. 


---

<a href="../pixelblaze/pixelblaze.py#L157"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>function</kbd> `sendBeaconProbe`

```python
sendBeaconProbe(sock: socket) → str
```

Broadcast one beacon packet from `sock` to solicit timeSync replies. 

A Pixelblaze answers any beacon it hears with a unicast timeSync packet (type 43) carrying its own chipId — including sync-group *followers*, which never broadcast beacons of their own and are otherwise invisible to a passive listener. One broadcast therefore makes every Pixelblaze on the LAN identify itself within a few milliseconds, with no TCP or websocket connection involved. 

Side effect, observed on firmware 3.51: after a few probes in quick succession the device listed this host among its sync-group peers (`getPeers`), and dropped it again within about a minute of the probes stopping. Callers reading peer lists should ignore their own address. 

The packet is a well-formed beacon (type 42, this host's IPv4 as the sender id, low 32 bits of the current time in ms). Devices only adjust their clocks on *timeSync* packets, never on beacons, so it is inert beyond eliciting the reply. 



**Returns:**
 
 - <b>`str`</b>:  This host's IPv4 address, which the caller should ignore as a  sender since the broadcast loops back to our own listener; or ""  if the send failed (no route, no broadcast permission), in which  case the passive listen still works. 


---

<a href="../pixelblaze/pixelblaze.py#L198"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `Pixelblaze`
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

<a href="../pixelblaze/pixelblaze.py#L377"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(ipAddress: str, ignoreOpenFailure: bool = False, proxyUrl: str = None)
```

Initializes an object for communicating with and controlling a Pixelblaze. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1"). 
 - <b>`ignoreOpenFailure`</b> (bool, optional):  If True, the constructor will create the Pixelblaze object and not raise an exception  if connection to the Pixelblaze can't be established. (The connection will be retried on any subsequent  attempts to send to, or receive from, the Pixelblaze.) Defaults to False. 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" 
 - <b>`(for example, "http`</b>: //192.168.0.1:8888"). Defaults to None. 




---

<a href="../pixelblaze/pixelblaze.py#L526"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `EnumerateAddresses`

```python
EnumerateAddresses(
    timeout: int = 1500,
    proxyUrl: str = None,
    hostIP: str = '0.0.0.0',
    probe: bool = False
) → LightweightEnumerator
```

Returns an enumerator that will iterate through all the Pixelblazes on the local network, until {timeout} milliseconds have passed with no new devices appearing. 



**Args:**
 
 - <b>`hostIP`</b> (str, optional):  The network interface on which to listen for Pixelblazes. Defaults to "0.0.0.0" meaning all available interfaces. 
 - <b>`timeout`</b> (int, optional):  The amount of time in milliseconds to listen for a new Pixelblaze to announce itself (They announce themselves once per second). Defaults to 1500. 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 
 - <b>`probe`</b> (bool, optional):  Also broadcast one beacon and count the timeSync replies as discoveries, which finds sync-group followers (they never beacon). Defaults to False. 



**Returns:**
 
 - <b>`LightweightEnumerator`</b>:  A subclassed Python enumerator object that returns (as a string) the IPv4 address of a Pixelblaze, in the usual dotted-quads numeric format. 



**Raises:**
 
 - <b>`OSError`</b>:  If UDP port 1889 cannot be bound, e.g. another listener holds it. 

---

<a href="../pixelblaze/pixelblaze.py#L547"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `EnumerateDevices`

```python
EnumerateDevices(
    timeout: int = 1500,
    proxyUrl: str = None,
    hostIP: str = '0.0.0.0',
    probe: bool = False
) → LightweightEnumerator
```

Returns an enumerator that will iterate through all the Pixelblazes on the local network, until {timeout} milliseconds have passed with no new devices appearing. 



**Args:**
 
 - <b>`hostIP`</b> (str, optional):  The network interface on which to listen for Pixelblazes. Defaults to "0.0.0.0" meaning all available interfaces. 
 - <b>`timeout`</b> (int, optional):  The amount of time in milliseconds to listen for a new Pixelblaze to announce itself (They announce themselves once per second). Defaults to 1500. 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 
 - <b>`probe`</b> (bool, optional):  Also broadcast one beacon and count the timeSync replies as discoveries, which finds sync-group followers (they never beacon). Defaults to False. 



**Returns:**
 
 - <b>`LightweightEnumerator`</b>:  A subclassed Python enumerator object that returns a Pixelblaze object for controlling a discovered Pixelblaze. 



**Raises:**
 
 - <b>`OSError`</b>:  If UDP port 1889 cannot be bound, e.g. another listener holds it. 

---

<a href="../pixelblaze/pixelblaze.py#L1427"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `addToSequencerPlaylist`

```python
addToSequencerPlaylist(
    playlistContents: dict,
    patternId: str,
    duration: int
) → dict
```

Appends a new entry to the specified playlist. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the pattern to be played. 
 - <b>`duration`</b> (int):  The number of milliseconds to play the pattern. 
 - <b>`playlistContents`</b> (dict):  The results of a previous call to `getSequencerPlaylist`. 



**Returns:**
 
 - <b>`dict`</b>:  The updated playlist, which can then be sent back to the Pixelblaze with `setSequencerPlaylist`. 

---

<a href="../pixelblaze/pixelblaze.py#L1990"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `calculate_crc32`

```python
calculate_crc32(data)
```





---

<a href="../pixelblaze/pixelblaze.py#L1636"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `compilePattern`

```python
compilePattern(patternCode: str, allow_cache: bool = False) → bytes
```

Compiles pattern sourcecode into a bytecode blob. 

v2/v3 firmware serves version-specific compiler fragments that this method scrapes, evals, and packs into a bytecode blob in Python. v4+ firmware serves a self-contained compiler bundle whose `window.compile` returns the complete payload; that path does no Python-side packing. 

The compiler is downloaded once and kept in memory for as long as this object finds the same firmware version. 



**Args:**
 
 - <b>`patternCode`</b> (str):  The PBscript sourcecode of the pattern. 
 - <b>`allow_cache`</b> (bool):  If True, also keep the compiler in a file, so that a later run of the program does not download it again. The file is named for the firmware version. Defaults to False. 



**Returns:**
 
 - <b>`bytes`</b>:  a compiled blob of bytecode, ready to send to the Pixelblaze using `sendPatternToRenderer()`. 

---

<a href="../pixelblaze/pixelblaze.py#L3807"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `controlExists`

```python
controlExists(controlName: str, patternId: str = None) → bool
```

Tests whether the named control exists in the specified pattern. If no pattern is specified, the currently active pattern is assumed. 

Note that the active pattern can be undefined on a freshly started Pixelblaze until the pattern has been explicitly set.  This function also will return False if the active pattern is not available. 



**Args:**
 
 - <b>`controlName`</b> (str):  The name of the control. 
 - <b>`patternId`</b> (str, optional):  The pattern in which to test for the presence of the control. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  True if the specified control exists, False otherwise. 

---

<a href="../pixelblaze/pixelblaze.py#L2099"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `createMapData`

```python
createMapData(mapCoordinates: list, mapperFit: mapperFits = None) → bytes
```

Returns binary mapData based on a list of coordinates. 

The coordinates are scaled the same way the Mapper tab of the Pixelblaze webUI scales them. 



**Args:**
 
 - <b>`mapCoordinates`</b> (list):  A list-of-lists containing the map coordinates. A list of numbers is a 1D map. 
 - <b>`mapperFit`</b> (mapperFits, optional):  How to scale the map. Defaults to None, which uses the fit selected on the Mapper tab. 



**Returns:**
 
 - <b>`bytes`</b>:  The binary mapData generated by this function 

---

<a href="../pixelblaze/pixelblaze.py#L1094"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `deleteFile`

```python
deleteFile(fileName: str) → bool
```

Deletes a file from this Pixelblaze using the HTTP API. 



**Args:**
 
 - <b>`fileName`</b> (str):  The pathname (as returned from `getFileList`) of the file to be deleted. 



**Returns:**
 
 - <b>`bool`</b>:  True if the file was successfully stored; False otherwise. 

---

<a href="../pixelblaze/pixelblaze.py#L1526"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `deletePattern`

```python
deletePattern(patternId: str)
```

Delete a pattern saved on the Pixelblaze. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 

---

<a href="../pixelblaze/pixelblaze.py#L3271"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `freshVersion`

```python
freshVersion()
```

`getVersion()` caches in `self.latestVersion`, so after a flash it happily reports the version the device used to run. This re-reads. 

---

<a href="../pixelblaze/pixelblaze.py#L1594"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getActiveControls`

```python
getActiveControls(configSequencer: dict = None) → dict
```

Returns the collection of controls for the pattern currently running on the Pixelblaze. 

If there are no controls or no pattern has been set, returns an empty dictionary. 



**Args:**
 
 - <b>`configSequencer`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`dict`</b>:  A dictionary containing the control names and values, with controlName as the key and controlValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L1582"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getActivePattern`

```python
getActivePattern(configSequencer: dict = None) → str
```

Returns the ID of the pattern currently running on the Pixelblaze. 



**Args:**
 
 - <b>`configSequencer`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  The patternId of the current pattern, if any; otherwise an empty string. 

---

<a href="../pixelblaze/pixelblaze.py#L1549"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getActiveVariables`

```python
getActiveVariables() → dict
```

Gets the names and values of all variables exported by the current pattern. 



**Returns:**
 
 - <b>`dict`</b>:  A dictionary containing all the variables exported by the active pattern, with variableName as the key and variableValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L2653"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getAutoOffEnable`

```python
getAutoOffEnable(configSettings: dict = None) → bool
```

Returns whether the auto-Off timer is enabled. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  A boolean indicating whether the auto-Off timer is enabled. 

---

<a href="../pixelblaze/pixelblaze.py#L2677"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getAutoOffEnd`

```python
getAutoOffEnd(configSettings: dict = None) → str
```

Returns the time, if any, at which the Pixelblaze will turn on the pattern when the auto-Off timer is enabled. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  A Unix time string in "HH:MM" format. 

---

<a href="../pixelblaze/pixelblaze.py#L2665"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getAutoOffStart`

```python
getAutoOffStart(configSettings: dict = None) → str
```

Returns the time, if any, at which the Pixelblaze will turn off the pattern when the auto-Off timer is enabled. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  A Unix time string in "HH:MM" format. 

---

<a href="../pixelblaze/pixelblaze.py#L1201"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getBeat`

```python
getBeat(savedStatistics: dict = None) → dict
```

Returns the tempo the Pixelblaze is currently tracking from sound (v4 firmware). 



**Args:**
 
 - <b>`savedStatistics`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`dict`</b>:  The tempo estimate, with "periodMs", "phaseMs" and "confidence", or None while the Pixelblaze reports no tempo or the firmware has no tempo tracking. 

---

<a href="../pixelblaze/pixelblaze.py#L3665"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getBrandName`

```python
getBrandName(configSettings: dict = None) → str
```

Returns the brand name, if any, of this Pixelblaze (blank unless rebadged by a reseller). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  The brand name. 

---

<a href="../pixelblaze/pixelblaze.py#L2800"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getBrightnessLimit`

```python
getBrightnessLimit(configSettings: dict = None) → int
```

Returns the maximum brightness for the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The maximum brightness, expressed as a percent value between 0 and 100 (yes, it's inconsistent with the 'brightness' settings). 

---

<a href="../pixelblaze/pixelblaze.py#L1242"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getBrightnessSlider`

```python
getBrightnessSlider(configSettings: dict = None) → float
```

Get the value of the UI brightness slider. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`float`</b>:  A floating-point value between 0.0 and 1.0. 

---

<a href="../pixelblaze/pixelblaze.py#L3845"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getColorControlName`

```python
getColorControlName(patternId: str = None) → str
```

Returns the name of the specified pattern's first rgbPicker or hsvPicker control if one exists, or None otherwise. 



**Args:**
 
 - <b>`patternId`</b> (str, optional):  The pattern to search for color controls; or the currently active pattern if not specified. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  The name of the specified pattern's first rgbPicker or hsvPicker control if one exists, or None otherwise. 

---

<a href="../pixelblaze/pixelblaze.py#L3825"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getColorControlNames`

```python
getColorControlNames(patternId: str = None) → list
```

Returns a list of names of the specified pattern's rgbPicker or hsvPicker controls if any exist, None otherwise.  If the pattern argument is not specified, check the currently running pattern 

---

<a href="../pixelblaze/pixelblaze.py#L2841"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getColorOrder`

```python
getColorOrder(configSettings: dict = None) → <enum 'colorOrders'>
```

Returns the color order of the LEDs connected to the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`colorOrders`</b>:  The ordering for the color data sent to the LEDs. 

---

<a href="../pixelblaze/pixelblaze.py#L2478"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getConfigExpander`

```python
getConfigExpander() → dict
```

Retrieves the OutputExpander configuration. 



**Returns:**
 
 - <b>`dict`</b>:  The OutputExpander configuration as a dictionary, with settingName as the key and settingValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L2467"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getConfigSequencer`

```python
getConfigSequencer() → dict
```

Retrieves the Sequencer state. 



**Returns:**
 
 - <b>`dict`</b>:  The sequencer configuration as a dictionary, with settingName as the key and settingValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L2432"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getConfigSettings`

```python
getConfigSettings() → dict
```

Returns the configuration as defined on the Settings tab of the Pixelblaze. 



**Returns:**
 
 - <b>`dict`</b>:  A dictionary containing the configuration settings, with settingName as the key and settingValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L2889"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getCpuSpeed`

```python
getCpuSpeed(configSettings: dict = None) → <enum 'cpuSpeeds'>
```

Returns the CPU speed of the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`cpuSpeeds`</b>:  An enumeration representing the CPU speed. 

---

<a href="../pixelblaze/pixelblaze.py#L2829"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getDataSpeed`

```python
getDataSpeed(configSettings: dict = None) → int
```

Returns the data speed of the LEDs connected to the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The data speed for communicating with the LEDs. 

---

<a href="../pixelblaze/pixelblaze.py#L2616"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getDeviceName`

```python
getDeviceName(configSettings: dict = None) → str
```

Returns the user-friendly name of the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  The user-friendly name of the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L2628"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getDiscovery`

```python
getDiscovery(configSettings: dict = None) → bool
```

Returns a boolean signifying whether the Pixelblaze announces itself to the Electromage Discovery Service. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  A boolean signifying whether the Pixelblaze announces itself to the Electromage Discovery Service. 

---

<a href="../pixelblaze/pixelblaze.py#L2386"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getDmxConfig`

```python
getDmxConfig(configSettings: dict = None) → dict
```

Gets the DMX settings (v4 firmware). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`dict`</b>:  The keys "protocol", "universe", "startChannel", "timeoutMillis" and "personality", as the Pixelblaze reports them, each None on firmware without DMX. 

---

<a href="../pixelblaze/pixelblaze.py#L2422"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getDmxStatus`

```python
getDmxStatus() → dict
```

Returns the DMX receiver status, as shown on the Controls tab (v4 firmware). 



**Returns:**
 
 - <b>`dict`</b>:  The reply, with the status under "dmxStatus", or None if the Pixelblaze did not reply before the timeout. With no DMX protocol on, the status has "active" False. 

---

<a href="../pixelblaze/pixelblaze.py#L1153"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getFPS`

```python
getFPS(savedStatistics: dict = None) → float
```

Return the speed (in Frames per Second) of the pattern rendering. 



**Args:**
 
 - <b>`savedStatistics`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The pattern speed in FPS, as reported in a Pixelblaze statistics message. 

---

<a href="../pixelblaze/pixelblaze.py#L1062"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getFile`

```python
getFile(fileName: str) → bytes
```

Downloads a file from the Pixelblaze using the HTTP API. 



**Args:**
 
 - <b>`fileName`</b> (str):  The pathname (as returned from `getFileList`) of the file to be downloaded. 



**Returns:**
 
 - <b>`bytes`</b>:  The contents of the file. 

---

<a href="../pixelblaze/pixelblaze.py#L971"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getFileList`

```python
getFileList(fileTypes: fileTypes = <fileTypes.fileAll: 63>) → list[str]
```

Returns a list of all the files of a particular type stored on the Pixelblaze's filesystem. 

A file under "/p/" or "/x/" is a pattern, or the settings of a pattern, only when it is named for a pattern ID. Any other file there is a `fileOther`. 

For Pixelblazes running firmware versions lower than 2.29/3.24 (the point at which the necessary API was introduced), the list includes the names of optional configuration files that may or may not exist on a particular Pixelblaze, depending on its setup. 



**Args:**
 
 - <b>`fileTypes`</b> (fileTypes, optional):  A bitmasked enumeration of the fileTypes to be listed. Defaults to fileTypes.fileAll. 



**Returns:**
 
 - <b>`list[str]`</b>:  A list of filenames of the requested fileType. 

---

<a href="../pixelblaze/pixelblaze.py#L2414"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getInputStatus`

```python
getInputStatus() → dict
```

Returns the status of the hardware inputs such as the button, as shown on the Controls tab (v4 firmware). 



**Returns:**
 
 - <b>`dict`</b>:  The reply, with the status under "inputStatus", or None if the Pixelblaze did not reply before the timeout. 

---

<a href="../pixelblaze/pixelblaze.py#L2978"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getLeaderGoneTimeout`

```python
getLeaderGoneTimeout(configSettings: dict = None) → int
```

Gets the leader gone timeout (v3 and later). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The timeout in milliseconds, or None on firmware without group sync. 

---

<a href="../pixelblaze/pixelblaze.py#L2966"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getLeaderId`

```python
getLeaderId(configSettings: dict = None) → int
```

Gets the group sync mode (v3 and later). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  0 for Solo / Leader, the id of the controller being followed, or None on firmware without group sync. 

---

<a href="../pixelblaze/pixelblaze.py#L3689"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getLearningUiMode`

```python
getLearningUiMode(configSettings: dict = None) → bool
```

Returns whether "Learning UI Mode" is enabled. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  A boolean indicating whether "Learning UI Mode" is enabled. 

---

<a href="../pixelblaze/pixelblaze.py#L2812"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getLedType`

```python
getLedType(configSettings: dict = None) → <enum 'ledTypes'>
```

Returns the type of LEDs connected to the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L2176"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getMapCoordinates`

```python
getMapCoordinates(mapData: bytes = None) → list
```

Gets a unit-normalized representation of the pixelMap as an array (1D/2D/3D) of arrays. 

The map does not have to match the pixelCount. As on the Pixelblaze, points beyond the pixelCount are ignored, and a pixel beyond the end of the map is spaced by its index in the first dimension and centered in the others. 



**Args:**
 
 - <b>`mapData`</b> (bytes, optional):  A blob of mapData as returned from getMapData(); if omitted, the mapData will be fetched from the Pixelblaze anew. 



**Returns:**
 
 - <b>`list`</b>:  A list containing one list of floats for each dimension of the map (usually one to three, for X, Y and Z), representing the world coordinates (range 0..1) for each pixel. 

---

<a href="../pixelblaze/pixelblaze.py#L2156"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getMapData`

```python
getMapData() → bytes
```

Gets the binary representation of the pixelMap entered on the 'Mapper' tab. 



**Returns:**
 
 - <b>`bytes`</b>:  The binary mapData as generated by the Mapper tab of the Pixelblaze webUI. 

---

<a href="../pixelblaze/pixelblaze.py#L2040"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getMapFunction`

```python
getMapFunction() → str
```

Returns the mapFunction text used to populate the Mapper tab in the Pixelblaze UI. 



**Returns:**
 
 - <b>`str`</b>:  The text of the mapFunction. 

---

<a href="../pixelblaze/pixelblaze.py#L2224"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getMapOffsets`

```python
getMapOffsets(mapCoordinates: list = None) → list
```

Gets an integer-based representation of the pixelMap as an array (1D/2D/3D) of arrays. 



**Args:**
 
 - <b>`mapCoordinates`</b> (list, optional):  A list of mapCoordinates as returned from getMapCoordinates(); if omitted, the mapCoordinates will be fetched from the Pixelblaze anew. 



**Returns:**
 
 - <b>`list`</b>:  A list containing one to three lists of integers, representing the X, Y and Z indices (range 0..pixelCount) for each pixel. 

---

<a href="../pixelblaze/pixelblaze.py#L2267"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getMapperFit`

```python
getMapperFit(configSettings: dict = None) → <enum 'mapperFits'>
```

Gets the fit selected on the Mapper tab, which `createMapData` uses to scale a map. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`mapperFits`</b>:  The fit, or None on firmware without the setting. 

---

<a href="../pixelblaze/pixelblaze.py#L2902"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getNetworkPowerSave`

```python
getNetworkPowerSave(configSettings: dict = None) → bool
```

Returns whether the "Network Power Saving" mode is enabled (and WiFi is disabled). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  Whether the "Network Power Saving" mode is enabled. 

---

<a href="../pixelblaze/pixelblaze.py#L2954"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getNodeId`

```python
getNodeId(configSettings: dict = None) → int
```

Gets the Node ID (v3 and later). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The Node ID, or None on firmware without group sync. 

---

<a href="../pixelblaze/pixelblaze.py#L2374"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getOscPort`

```python
getOscPort(configSettings: dict = None) → int
```

Gets the OSC port (v4 firmware). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The UDP port, 0 when the OSC server is off, or None on firmware without OSC. 

---

<a href="../pixelblaze/pixelblaze.py#L2318"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPaletteBlendTime`

```python
getPaletteBlendTime(configSettings: dict = None) → int
```

Gets the palette blend duration (v4 firmware). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The palette blend duration in milliseconds, or None on firmware without palettes. 

---

<a href="../pixelblaze/pixelblaze.py#L2306"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPaletteTimer`

```python
getPaletteTimer(configSettings: dict = None) → int
```

Gets the palette cycle interval (v4 firmware). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The palette cycle interval in milliseconds, or None on firmware without palettes. 

---

<a href="../pixelblaze/pixelblaze.py#L1508"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPatternAsEpe`

```python
getPatternAsEpe(patternId: str) → str
```

Convert a stored pattern into an exportable, portable JSON format (which then needs to be saved by the caller). 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 



**Returns:**
 
 - <b>`str`</b>:  The exported pattern as a JSON dictionary. 

---

<a href="../pixelblaze/pixelblaze.py#L1610"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPatternControls`

```python
getPatternControls(patternId: str) → dict
```

Returns the name and value of any UI controls exported by the specified pattern. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the pattern. 



**Returns:**
 
 - <b>`dict`</b>:  A dictionary containing the control names and values, with controlName as the key and controlValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L1452"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPatternList`

```python
getPatternList(forceRefresh: bool = False) → dict
```

Returns a list of all the patterns saved on the Pixelblaze. 

Normally reads from the cached pattern list, which is refreshed every 10 minutes by default. To change the cache refresh interval, call setCacheRefreshTime(seconds). 



**Args:**
 
 - <b>`forceRefresh`</b> (bool, optional):  Forces a refresh of the cached patternList. Defaults to False. 



**Returns:**
 
 - <b>`dict`</b>:  A dictionary of the patterns stored on the Pixelblaze, where the patternId is the key and the patternName is the value. 

---

<a href="../pixelblaze/pixelblaze.py#L1043"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPatternPath`

```python
getPatternPath(patternId: str) → str
```

Returns the filesystem path of a pattern on this Pixelblaze. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 



**Returns:**
 
 - <b>`str`</b>:  "/x/{patternId}" on v4 firmware, "/p/{patternId}" on earlier firmware. 

---

<a href="../pixelblaze/pixelblaze.py#L1623"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPatternSourceCode`

```python
getPatternSourceCode(patternId: str) → str
```

Gets the sourceCode of a saved pattern from the Pixelblaze. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 



**Returns:**
 
 - <b>`str`</b>:  A string representation of a JSON dictionary containing the pattern source code. 

---

<a href="../pixelblaze/pixelblaze.py#L923"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPeers`

```python
getPeers() → list[dict]
```

Returns the sync-group peers this Pixelblaze is aware of. 

In group-sync (leader/follower) setups, follower devices do not broadcast LAN beacons on UDP:1889 — so `EnumerateAddresses` misses them. `getPeers` asks the Pixelblaze for its current view of the sync group, which the firmware maintains via peer-to-peer discovery. 

Confirmed working on firmware v3.51. 



**Returns:**
 
 - <b>`list[dict]`</b>:  One entry per peer, empty list if no peers. Each entry: 
 - <b>`id`</b> (int):  chipId of the peer. 
 - <b>`address`</b> (str):  IPv4 address. 
 - <b>`name`</b> (str):  device name. 
 - <b>`ver`</b> (str):  firmware version. 
 - <b>`isFollowing`</b> (int):  1 if this peer is a follower, 0 if leader/solo. 
 - <b>`nodeId`</b> (int):  sync-group node id. 
 - <b>`followerCount`</b> (int):  number of followers this peer has. 

---

<a href="../pixelblaze/pixelblaze.py#L2817"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPixelCount`

```python
getPixelCount(configSettings: dict = None) → int
```

Returns the number of LEDs connected to the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The number of LEDs connected to the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L1254"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPower`

```python
getPower(configSettings: dict = None) → bool
```

Returns whether the output is on. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  True if the output is on. Firmware that has no power state reports a nonzero brightness as on. 

---

<a href="../pixelblaze/pixelblaze.py#L1135"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPreviewFrame`

```python
getPreviewFrame() → bytes
```

Grab one of the preview frames that Pixelblaze sends after every render cycle. 



**Returns:**
 
 - <b>`bytes`</b>:  a collection of bytes representing `pixelCount` tuples containing the (R, G, B) values for each pixel in the pattern preview. 

---

<a href="../pixelblaze/pixelblaze.py#L1534"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPreviewImage`

```python
getPreviewImage(patternId: str) → bytes
```

Gets the preview image (a JPEG with 150 iterations of the pattern) saved within a pattern. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 



**Returns:**
 
 - <b>`bytes`</b>:  A JPEG image in which each column represents a particular LED and each row represents an iteration of the pattern. 

---

<a href="../pixelblaze/pixelblaze.py#L1054"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getProgramFileVersion`

```python
getProgramFileVersion() → int
```

Returns the pattern file format version this Pixelblaze's firmware stores and loads. 



**Returns:**
 
 - <b>`int`</b>:  3 on v4 firmware, 2 on earlier firmware. 

---

<a href="../pixelblaze/pixelblaze.py#L2406"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getRemoteStatus`

```python
getRemoteStatus() → dict
```

Returns the status of the remotes, as shown on the Controls tab (v4 firmware). 



**Returns:**
 
 - <b>`dict`</b>:  The reply, with the status under "remoteStatus", or None if the Pixelblaze did not reply before the timeout. 

---

<a href="../pixelblaze/pixelblaze.py#L3701"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSavePatternOnButton`

```python
getSavePatternOnButton(configSettings: dict = None) → bool
```

Gets "Save pattern on button press" (v3 and later). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  The setting, or None on firmware without it. 

---

<a href="../pixelblaze/pixelblaze.py#L3002"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSensorSources`

```python
getSensorSources(configSettings: dict = None) → dict
```

Returns all sensor input source preferences. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts values from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`dict`</b>:  Dictionary with keys 'accel', 'light', 'sound', 'analog' mapped to source preference (0=preferRemote, 1=preferLocal). 

---

<a href="../pixelblaze/pixelblaze.py#L1299"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSequencerMode`

```python
getSequencerMode(configSequencer: dict = None) → <enum 'sequencerModes'>
```

Gets the current sequencer mode. 



**Args:**
 
 - <b>`configSequencer`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`sequencerModes`</b>:  The sequencerMode. 

---

<a href="../pixelblaze/pixelblaze.py#L1402"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSequencerPlaylist`

```python
getSequencerPlaylist(playlistId: str = '_defaultplaylist_')
```

Fetches the specified playlist.  At the moment, only the default playlist is supported by the Pixelblaze. 



**Args:**
 
 - <b>`playlistId`</b> (str, optional):  The name of the playlist (for future enhancement; currently only '_defaultplaylist_' is supported). Defaults to "_defaultplaylist_". 



**Returns:**
 
 - <b>`dict`</b>:  The contents of the playlist. 

---

<a href="../pixelblaze/pixelblaze.py#L1376"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSequencerShuffleTime`

```python
getSequencerShuffleTime(configSequencer: dict = None) → int
```

Gets the time the Pixelblaze's sequencer will run each pattern before switching to the next. 



**Args:**
 
 - <b>`configSequencer`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The number of milliseconds to play each pattern. 

---

<a href="../pixelblaze/pixelblaze.py#L1311"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSequencerState`

```python
getSequencerState(configSequencer: dict = None) → bool
```

Gets the current sequencer run state. 



**Args:**
 
 - <b>`configSequencer`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSequencer`; otherwise, fetches the configSequencer from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  True if the sequencer is running; False otherwise. 

---

<a href="../pixelblaze/pixelblaze.py#L3677"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getSimpleUiMode`

```python
getSimpleUiMode(configSettings: dict = None) → bool
```

Returns whether "Simple UI Mode" is enabled. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`bool`</b>:  A boolean indicating whether "Simple UI Mode" is enabled. 

---

<a href="../pixelblaze/pixelblaze.py#L1111"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getStatistics`

```python
getStatistics() → dict
```

Grab one of the statistical packets that Pixelblaze sends every second. 



**Returns:**
 
 - <b>`dict`</b>:  the JSON message received from the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L1189"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getStorageSize`

```python
getStorageSize(savedStatistics: dict = None) → int
```

Return the available Flash storage on the Pixelblaze. 



**Args:**
 
 - <b>`savedStatistics`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The available storage in bytes, as reported in a Pixelblaze statistics message. 

---

<a href="../pixelblaze/pixelblaze.py#L1177"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getStorageUsed`

```python
getStorageUsed(savedStatistics: dict = None) → int
```

Return the amount of Flash storage used on the Pixelblaze. 



**Args:**
 
 - <b>`savedStatistics`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The used storage in bytes, as reported in a Pixelblaze statistics message. 

---

<a href="../pixelblaze/pixelblaze.py#L2641"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getTimezone`

```python
getTimezone(configSettings: dict = None) → str
```

Returns the timezone, if any, for the Pixelblaze. 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`str`</b>:  A standard Unix tzstring. 

---

<a href="../pixelblaze/pixelblaze.py#L1388"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getTransitionDuration`

```python
getTransitionDuration(configSettings: dict = None) → int
```

Gets the transition duration between patterns (v3 and later). 



**Args:**
 
 - <b>`configSettings`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to `getConfigSettings`; otherwise, fetches the configSettings from the Pixelblaze anew. Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The transition duration in milliseconds, or None on firmware without the setting. 

---

<a href="../pixelblaze/pixelblaze.py#L3151"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getUpdateState`

```python
getUpdateState() → <enum 'updateStates'>
```

Returns the updateState of the Pixelblaze. 



**Returns:**
 
 - <b>`updateStates`</b>:  An enumeration describing the updateState of the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L3190"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getUpdateTarget`

```python
getUpdateTarget() → str
```

Returns the version an update would install, which the webUI offers as "Update to v...", once an update check has found a newer one (v4 firmware). 



**Returns:**
 
 - <b>`str`</b>:  The target version, or None if no check has found a newer version, the Pixelblaze did not reply, or the firmware does not report it. 

---

<a href="../pixelblaze/pixelblaze.py#L1165"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getUptime`

```python
getUptime(savedStatistics: dict = None) → int
```

Return the uptime (in seconds) of the Pixelblaze. 



**Args:**
 
 - <b>`savedStatistics`</b> (dict, optional):  If provided, extracts the value from the results of a previous call to 'getStatistics`; otherwise, fetches the statistics from the Pixelblaze anew.  Defaults to None. 



**Returns:**
 
 - <b>`int`</b>:  The uptime in seconds, as reported in a Pixelblaze statistics message. 

---

<a href="../pixelblaze/pixelblaze.py#L950"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getUrl`

```python
getUrl(endpoint: str = None) → str
```

Build the URL to communicate with the Pixelblaze using an HTTP endpoint. 



**Args:**
 
 - <b>`endpoint`</b> (str, optional):  The HTTP endpoint. Defaults to None, which returns the URL of the Pixelblaze webUI. 



**Returns:**
 
 - <b>`str`</b>:  The URL of the HTTP endpoint on the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L3571"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getVersion`

```python
getVersion() → str
```

Returns the firmware version of the Pixelblaze. 



**Returns:**
 
 - <b>`str`</b>:  The firmware version, in major.minor format. 

---

<a href="../pixelblaze/pixelblaze.py#L3581"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getVersionMajor`

```python
getVersionMajor() → int
```

Returns the major version number. 



**Returns:**
 
 - <b>`int`</b>:  A positive integer representing the integer portion of the version number (e.g. for v3.24, returns 3). 

---

<a href="../pixelblaze/pixelblaze.py#L3589"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getVersionMinor`

```python
getVersionMinor() → int
```

Returns the minor version number. 



**Returns:**
 
 - <b>`int`</b>:  A positive integer representing the fractional portion of the version number (e.g. for v3.24, returns 24). 

---

<a href="../pixelblaze/pixelblaze.py#L3075"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getWifiScan`

```python
getWifiScan(
    ipAddress: str,
    timeout: float = 15.0,
    poll_interval: float = 1.0
) → list[dict]
```

Scans for available WiFi access points. 

This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection. Polls until the scan completes. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The IP address of the Pixelblaze. 
 - <b>`timeout`</b> (float):  Maximum time to wait for scan results in seconds. Defaults to 15.0. 
 - <b>`poll_interval`</b> (float):  Time between poll attempts in seconds. Defaults to 1.0. 



**Returns:**
 
 - <b>`list[dict]`</b>:  List of access points, each with keys: rssi (int), ssid (str), bssid (str), channel (int), secure (bool). 

---

<a href="../pixelblaze/pixelblaze.py#L3058"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getWifiStatus`

```python
getWifiStatus(ipAddress: str, timeout: float = 5.0) → dict
```

Returns the current WiFi status of the Pixelblaze. 

This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The IP address of the Pixelblaze. 
 - <b>`timeout`</b> (float):  Request timeout in seconds. Defaults to 5.0. 



**Returns:**
 
 - <b>`dict`</b>:  WiFi status with keys: status (int), ip (str), ssid (str), mac (str). 

---

<a href="../pixelblaze/pixelblaze.py#L3277"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `installFirmwareFile`

```python
installFirmwareFile(
    filePath: str,
    monitor: bool = True,
    callback=None,
    chunkSize: int = 8192,
    timeout: float = 300.0,
    postUploadPollSeconds: float = 5.0,
    minUploadSeconds: float = 20.0,
    quiet: bool = True
) → bool
```

Uploads a local firmware `.stfu` file directly to the device's /update endpoint. 

Mirrors the built-in recovery.html flow (a multipart/form-data POST with field name `update`). Useful for offline recovery when the device is reachable via HTTP (its regular IP or SoftAP at 192.168.4.1) but the online updater can't reach ElectroMage's servers, or when the WebSocket API is unresponsive. 

When `monitor` is True (default), streams the upload in chunks and — in a background thread — polls the same `{"getUpgradeState": true}` WebSocket channel that recovery.html uses. The two signals combine to judge success: the HTTP outcome, the byte count actually written, upload wall-clock time, and any device-reported `updateStates` (inProgress/inProgressAlt/updateError/ updateComplete). 

The primary success signal is an HTTP 200 with body "OK" (per ESPAsyncElegantOTA convention). A `ChunkedEncodingError` or reboot-flavored `ConnectionError` is a safety-net: on some builds or network paths the device restarts before the client finishes reading the response body, and that disconnect is optimistically taken as success unless the WS poller reports otherwise. 

When `monitor` is False, uses a single non-streaming `requests.post(files=...)` with no side channels — fastest possible path, no progress signalling, success is judged solely from the HTTP response. 



**Args:**
 
 - <b>`filePath`</b> (str):  Path to the .stfu firmware file. 
 - <b>`monitor`</b> (bool, optional):  If True (default), stream chunks + poll device  state + apply stricter success heuristics. If False, single-shot POST  and trust the HTTP response only. 
 - <b>`callback`</b> (callable, optional):  When set, receives progress event dicts: 
 - <b>``{'type'`</b>:  'start',  'total': int}` 
 - <b>``{'type'`</b>:  'chunk',  'sent': int, 'total': int}` 
 - <b>``{'type'`</b>:  'device', 'code': int, 'progress': str, 'raw': dict}` 
 - <b>``{'type'`</b>:  'result', 'ok': bool, 'reason': str}` Ignored when `monitor` is False (no events are emitted). 
 - <b>`chunkSize`</b> (int, optional):  Bytes per chunk (progress tick). Defaults to 8192. 
 - <b>`timeout`</b> (float, optional):  HTTP read timeout in seconds. Defaults to 300. 
 - <b>`postUploadPollSeconds`</b> (float, optional):  After upload returns, keep polling  for a final state=6/3 frame for this many seconds. Defaults to 5. 
 - <b>`minUploadSeconds`</b> (float, optional):  If the upload returns faster than this  and no device-side confirmation ever came in, treat as suspicious even  on 200/OK — real flashes take tens of seconds. Defaults to 20. 



**Returns:**
 
 - <b>`bool`</b>:  True if the device appears to have accepted the firmware, False otherwise. Rationale is delivered via the final `'result'` callback event when `callback` is set. 



**Raises:**
 
 - <b>`FileNotFoundError`</b>:  If `filePath` does not exist. 
 - <b>`requests.exceptions.Timeout`</b>:  If the device never responds within `timeout`. 

---

<a href="../pixelblaze/pixelblaze.py#L3171"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `installUpdate`

```python
installUpdate() → <enum 'updateStates'>
```

Installs new Pixelblaze firmware, if the current updateState indicates that an update is available. 



**Returns:**
 
 - <b>`updateStates`</b>:  An enumeration describing the new updateState of the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L1965"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `isPatternId`

```python
isPatternId(id: str)
```





---

<a href="../pixelblaze/pixelblaze.py#L1961"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `makeId`

```python
makeId()
```





---

<a href="../pixelblaze/pixelblaze.py#L1344"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `nextSequencer`

```python
nextSequencer(saveToFlash: bool = False)
```

Mimics the 'Next' button in the UI.  If the sequencerMode is ShuffleAll or Playlist, advances the pattern sequencer to the next pattern. 



**Args:**
 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3784"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `pauseRenderer`

```python
pauseRenderer(doPause: bool)
```

Pause rendering. Lasts until unpaused or the Pixelblaze is reset. 

CAUTION: For advanced users only.  Only used to stop the render engine before sending new bytecode. 

If you don't know exactly why you want to do this, DON'T DO IT. 



**Args:**
 
 - <b>`doPause`</b> (bool):  If True, pause the render engine; if False, resume it. 

---

<a href="../pixelblaze/pixelblaze.py#L1334"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `pauseSequencer`

```python
pauseSequencer(saveToFlash: bool = False)
```

Mimics the 'Pause' button in the UI.  Pauses the pattern sequencer, without changing the current position in the shuffle or playlist. Has no effect if the sequencer is not currently running. 



**Args:**
 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1325"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `playSequencer`

```python
playSequencer(saveToFlash: bool = False)
```

Mimics the 'Play' button in the UI. Starts the pattern sequencer, the consequences of which will vary depending upon the sequencerMode. 



**Args:**
 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1077"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `putFile`

```python
putFile(fileName: str, fileContents: bytes) → bool
```

Uploads a file to the Pixelblaze using the HTTP API. 



**Args:**
 
 - <b>`fileName`</b> (str):  The pathname at which to store the file. 
 - <b>`fileContents`</b> (bytes):  The data to store in the file. 



**Returns:**
 
 - <b>`bool`</b>:  True if the file was successfully stored; False otherwise. 

---

<a href="../pixelblaze/pixelblaze.py#L3205"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `quietForUpdate`

```python
quietForUpdate() → dict
```

Ask the device to do as little as possible while it is being written. 

The firmware's own `recovery.html` opens with `{"sendUpdates":false,"getConfig":true,"getUpgradeState":true}` — it silences the preview/status stream before it does anything else. We did not, so every flash this client attempted ran with the board still rendering and still pushing a frame after every render cycle, over the same websocket it was being flashed through. On a 200-pixel board that was measured at 19-86 fps *during* an OTA. 

Order matters: the sequencer advancing a pattern **unpauses the renderer**, so the sequencer has to stop first or the pause does not hold for the length of an upload. 

Nothing is written to flash (`saveToFlash=False` throughout), so a successful update — which reboots — comes back with the settings it had. `unquietAfterUpdate` puts them back when the update does *not* happen. 



**Returns:**
 
 - <b>`dict`</b>:  the prior state worth restoring, plus which steps took. 

---

<a href="../pixelblaze/pixelblaze.py#L3615"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `reboot`

```python
reboot()
```

Reboots the Pixelblaze. 

This is occasionally necessary, e.g. to force the Pixelblaze to recognize changes to configuration files. 

---

<a href="../pixelblaze/pixelblaze.py#L2944"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `refreshPeerDetail`

```python
refreshPeerDetail()
```

Asks the peers to re-announce themselves instead of waiting out their beacon interval, so the next `getPeers` reply is current (v4 firmware). 

---

<a href="../pixelblaze/pixelblaze.py#L1493"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `reloadActivePattern`

```python
reloadActivePattern()
```

Restarts the pattern that is already running. 

The firmware decides where a pattern's sensor globals (`frequencyData`, `energyAverage`, `light`, ...) come from when the pattern loads. A pattern that started before remote sensor data began arriving keeps using its own simulated values until it is reloaded, so a host streaming sensor data with [`SensorSender`](#class-sensorsender) should call this once the frames are flowing. Verified on firmware 3.70. 

Does nothing if no pattern is active. 

---

<a href="../pixelblaze/pixelblaze.py#L3200"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `repairFirmware`

```python
repairFirmware()
```

Repairs the installed firmware, as the Repair button in the webUI does (v3.18 and later). The Pixelblaze restarts on its own when it is done. Earlier firmware ignores the command. 

---

<a href="../pixelblaze/pixelblaze.py#L3607"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `restoreFromBackup`

```python
restoreFromBackup(fileName: str)
```

Restores the contents of this Pixelblaze from a Pixelblaze Binary Backup file. 



**Args:**
 
 - <b>`fileName`</b> (str):  The desired filename for the Pixelblaze Binary Backup. 

---

<a href="../pixelblaze/pixelblaze.py#L3599"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `saveBackup`

```python
saveBackup(fileName: str)
```

Saves the contents of this Pixelblaze into a Pixelblaze Binary Backup file. 



**Args:**
 
 - <b>`fileName`</b> (str):  The desired filename for the Pixelblaze Binary Backup. 

---

<a href="../pixelblaze/pixelblaze.py#L2011"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `savePattern`

```python
savePattern(
    previewImage: bytes,
    sourceCode: str,
    name: str,
    id: str = None,
    allowCache: bool = False
) → str
```

Saves a new pattern to the Pixelblaze. Mimics the effects of the 'Save' button in the Web UI. 



**Args:**
 
 - <b>`previewImage`</b> (bytes):  A JPEG image preview. 
 - <b>`sourceCode`</b> (str):  The raw pattern source code (e.g. "export function render..."). 
 - <b>`name`</b> (str):  The name of the pattern. 
 - <b>`patternId`</b> (str, optional):  The 17-character ID to use. If None, one will be generated. 

---

<a href="../pixelblaze/pixelblaze.py#L914"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `sendOscPacket`

```python
sendOscPacket(packet: bytes)
```

Sends a prebuilt OSC packet to the Pixelblaze over the websocket (v4 firmware). 



**Args:**
 
 - <b>`packet`</b> (bytes):  A complete OSC packet of 1 to 6144 bytes. The Pixelblaze reads each websocket frame as one whole packet, so a packet cannot be split. 

---

<a href="../pixelblaze/pixelblaze.py#L1993"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `sendPatternToRenderer`

```python
sendPatternToRenderer(bytecode: bytes, controls: dict = {})
```

Sends a blob of bytecode and a JSON dictionary of UI controls to the Renderer. Mimics the actions of the webUI code editor. 



**Args:**
 
 - <b>`bytecode`</b> (bytes):  A valid blob of bytecode as generated by the Editor tab in the Pixelblaze webUI. 
 - <b>`controls`</b> (dict, optional):  a dictionary of UI controls exported by the pattern, with controlName as the key and controlValue as the value. Defaults to {}. 

---

<a href="../pixelblaze/pixelblaze.py#L762"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `sendPing`

```python
sendPing() → Optional[str]
```

Send a Ping message to the Pixelblaze and wait for the Acknowledgement response. 



**Returns:**
 
 - <b>`Union[str, None]`</b>:  The acknowledgement message received from the Pixelblaze, or None if a timeout occurred. 

---

<a href="../pixelblaze/pixelblaze.py#L1567"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setActiveControls`

```python
setActiveControls(dictControls: dict, saveToFlash: bool = False)
```

Sets the value of one or more UI controls exported from the active pattern. 



**Args:**
 
 - <b>`dictControls`</b> (dict):  A dictionary containing the values to be set, with controlName as the key and controlValue as the value. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1480"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setActivePattern`

```python
setActivePattern(patternId: str, saveToFlash: bool = False)
```

Sets the active pattern. 



**Args:**
 
 - <b>`patternId`</b> (str):  The patternId of the desired pattern. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3797"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setActivePatternByName`

```python
setActivePatternByName(patternName: str, saveToFlash: bool = False)
```

Sets the currently running pattern using a text name. 



**Args:**
 
 - <b>`patternName`</b> (str):  The name of the pattern. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1557"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setActiveVariables`

```python
setActiveVariables(dictVariables: dict)
```

Sets the values of one or more variables exported by the current pattern. 

Variables not present in the current pattern are ignored. 



**Args:**
 
 - <b>`dictVariables`</b>:  A dictionary containing the variables to be set, with variableName as the key and variableValue as the value. 

---

<a href="../pixelblaze/pixelblaze.py#L2581"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setAutoOffEnable`

```python
setAutoOffEnable(boolValue: bool, saveToFlash: bool = False)
```

Enables or disables the Pixelblaze's auto-Off scheduler. 



**Args:**
 
 - <b>`boolValue`</b> (bool):  A boolean indicating whether the auto-Off scheduler should be used. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2600"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setAutoOffEnd`

```python
setAutoOffEnd(timeValue: str, saveToFlash: bool = False)
```

Sets the time at which the Pixelblaze will turn on the pattern. 



**Args:**
 
 - <b>`timeValue`</b> (str):  A Unix time string in "HH:MM" format. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2590"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setAutoOffStart`

```python
setAutoOffStart(timeValue: str, saveToFlash: bool = False)
```

Sets the time at which the Pixelblaze will turn off the pattern. 



**Args:**
 
 - <b>`timeValue`</b> (str):  A Unix time string in "HH:MM" format. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3626"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setBrandName`

```python
setBrandName(brandName: str)
```

Sets the brand name of the Pixelblaze (used by VARs to change the brand name that appears on the webUI). 



**Args:**
 
 - <b>`brandName`</b> (str):  The new name. 

---

<a href="../pixelblaze/pixelblaze.py#L2691"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setBrightnessLimit`

```python
setBrightnessLimit(maxBrightness: int, saveToFlash: bool = False)
```

Sets the Pixelblaze's global brightness limit. 



**Args:**
 
 - <b>`maxBrightness`</b> (int):  The maximum brightness, expressed as a percent value between 0 and 100 (yes, it's inconsistent with the 'brightness' settings). 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1215"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setBrightnessSlider`

```python
setBrightnessSlider(brightness: float, saveToFlash: bool = False)
```

Set the value of the UI brightness slider. 



**Args:**
 
 - <b>`brightness`</b> (float):  A floating-point value between 0.0 and 1.0. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3875"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setCacheRefreshTime`

```python
setCacheRefreshTime(seconds: int)
```

Set the interval, in seconds, after which calls to `getPatternList()` clear the pattern cache and fetch a new pattern list from the Pixelblaze. 

The Default is 600 seconds (10 minutes); the maximum allowable value is clamped to a million seconds (about 277 hours, or 11.5 days). Anything else would be excessive. 



**Args:**
 
 - <b>`seconds`</b> (int):  The maximum age of the pattern cache. 

---

<a href="../pixelblaze/pixelblaze.py#L3861"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setColorControl`

```python
setColorControl(controlName: str, color, saveToFlash: bool = False)
```

Sets the 3-element color of the specified HSV or RGB color picker. 



**Args:**
 
 - <b>`controlName`</b> (str):  The name of the color control to change. 
 - <b>`color`</b>:  RGB or HSV colors, with all values in the range 0-1. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2784"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setColorOrder`

```python
setColorOrder(colorOrder: colorOrders, saveToFlash: bool = False)
```

Sets the color order for the LEDs connected to the Pixelblaze. 



**Args:**
 
 - <b>`colorOrder`</b> (colorOrders):  The ordering for the color data sent to the LEDs. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2860"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setCpuSpeed`

```python
setCpuSpeed(cpuSpeed: cpuSpeeds)
```

Sets the CPU speed of the Pixelblaze. 

Note that this setting will not take effect until the Pixelblaze is rebooted (which can be done with the `reboot` function). 



**Args:**
 
 - <b>`cpuSpeed`</b> (cpuSpeeds):  The desired CPU speed. 

---

<a href="../pixelblaze/pixelblaze.py#L2760"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setDataSpeed`

```python
setDataSpeed(speed: int, saveToFlash: bool = False)
```

Sets custom data rate for communicating with the LEDs. 

CAUTION: For advanced users only.  If you don't know exactly why you want to do this, DON'T DO IT. See discussion in this thread on the Pixelblaze forum: https://forum.electromage.com/t/timing-of-a-cheap-strand/739 



**Args:**
 
 - <b>`speed`</b> (int):  The data rate for communicating with the LEDs. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2545"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setDeviceName`

```python
setDeviceName(name: str)
```

Sets the device name of the Pixelblaze. 



**Args:**
 
 - <b>`name`</b> (str):  The human-readable name of the Pixelblaze. 

---

<a href="../pixelblaze/pixelblaze.py#L2553"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setDiscovery`

```python
setDiscovery(enableDiscovery: bool, timezoneName: str = None)
```

Sets whether this Pixelblaze announces its presence to (and gets a clocktime reference from) the Electromage Discovery Service. 



**Args:**
 
 - <b>`enableDiscovery`</b> (bool):  A boolean controlling whether this Pixelblaze announces itself to the Electromage Discovery Service. 
 - <b>`timezoneName`</b> (str, optional):  If present, a Unix tzstring specifying how to adjust the clocktime reference received from the Electromage Discovery Service. Defaults to None. 

---

<a href="../pixelblaze/pixelblaze.py#L2350"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setDmxConfig`

```python
setDmxConfig(
    protocol: dmxProtocols = None,
    universe: int = None,
    startChannel: int = None,
    timeoutMillis: int = None,
    personality: dmxPersonalities = None,
    saveToFlash: bool = False
)
```

Sets the DMX settings (v4 firmware). Only the arguments given are changed. 



**Args:**
 
 - <b>`protocol`</b> (dmxProtocols, optional):  Off, Art-Net or E1.31. 
 - <b>`universe`</b> (int, optional):  The universe (for Art-Net, the 15-bit port address). E1.31 has no universe 0. 
 - <b>`startChannel`</b> (int, optional):  The start channel. 
 - <b>`timeoutMillis`</b> (int, optional):  The timeout in milliseconds. 
 - <b>`personality`</b> (dmxPersonalities, optional):  8 bit or 16 bit. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2935"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setLeaderGoneTimeout`

```python
setLeaderGoneTimeout(nMillis: int, saveToFlash: bool = False)
```

Sets the leader gone timeout: the silence before a following device assumes the leader is gone and returns to its own patterns (v3 and later). The Pixelblaze will not accept less than 60 seconds. 



**Args:**
 
 - <b>`nMillis`</b> (int):  The timeout in milliseconds. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2926"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setLeaderId`

```python
setLeaderId(leaderId: int, saveToFlash: bool = False)
```

Sets the group sync mode (v3 and later): Solo / Leader, or follow another controller to run the patterns it runs. Sensor expansion board data is shared along with them. 



**Args:**
 
 - <b>`leaderId`</b> (int):  0 for Solo / Leader, or the id of the controller to follow, as listed by `getPeers`. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3642"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setLearningUiMode`

```python
setLearningUiMode(doLearningMode: bool)
```

Enables or disables "Learning UI Mode" which has additional UI help for new users. 



**Args:**
 
 - <b>`doLearningMode`</b> (bool):  Whether to enable "Learning UI Mode". 

---

<a href="../pixelblaze/pixelblaze.py#L2724"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setLedType`

```python
setLedType(ledType: ledTypes, dataSpeed: int = None, saveToFlash: bool = False)
```

Defines the type of LEDs connected to the Pixelblaze. 



**Args:**
 
 - <b>`ledType`</b> (ledTypes):  The type of LEDs connected to the Pixelblaze. 
 - <b>`dataSpeed`</b> (int, optional):  If provided, sets a custom data speed for communication with the LEDs; otherwise the defaults from the webUI are used. Defaults to None. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2049"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setMapCoordinates`

```python
setMapCoordinates(mapCoordinates: list) → bool
```

Sets raw coordinates for the map 

Note that setting the coordinates also compiles and updates the mapData used by the Pixelblaze. 



**Args:**
 
 - <b>`mapCoordinates`</b> (list):  A list-of-lists containing the map coordinates 



**Returns:**
 
 - <b>`bool`</b>:  True if the function text was successfully saved; otherwise False. 

---

<a href="../pixelblaze/pixelblaze.py#L2164"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setMapData`

```python
setMapData(mapData: bytes, saveToFlash: bool = True)
```

Sets the binary mapData used by the Pixelblaze. 



**Args:**
 
 - <b>`mapData`</b> (bytes):  a blob of binary mapData as generated by the Mapper tab of the Pixelblaze webUI. 
 - <b>`saveToFlash`</b> (bool, optional):  A boolean indicating whether the mapData should be saved to Flash. Defaults to True. 

---

<a href="../pixelblaze/pixelblaze.py#L2070"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setMapFunction`

```python
setMapFunction(mapFunction: str) → bool
```

Sets the mapFunction text used to populate the Mapper tab in the Pixelblaze UI. 

Note that setting the map function also compiles and updates the mapData used by the Pixelblaze. 



**Args:**
 
 - <b>`mapFunction`</b> (str):  The text of the mapFunction. 



**Returns:**
 
 - <b>`bool`</b>:  True if the function text was successfully saved; otherwise False. 

---

<a href="../pixelblaze/pixelblaze.py#L2873"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setNetworkPowerSave`

```python
setNetworkPowerSave(disableWifi: bool)
```

Enables or disables the WiFi connection on the Pixelblaze, which can significantly reduce power requirements for battery-powered installations. 

Note that this setting will not take effect until the Pixelblaze is rebooted (which can be done with the `reboot` function). 



**Args:**
 
 - <b>`disableWifi`</b> (bool):  A boolean indicating whether to disable Wifi. 

---

<a href="../pixelblaze/pixelblaze.py#L2917"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setNodeId`

```python
setNodeId(nodeId: int, saveToFlash: bool = False)
```

Sets the Node ID: an identifier for this controller within its group, readable from pattern code as nodeId() (v3 and later). 



**Args:**
 
 - <b>`nodeId`</b> (int):  The Node ID. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2332"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setOscPort`

```python
setOscPort(port: int, saveToFlash: bool = False)
```

Sets the OSC port: the UDP port an OSC controller sends to (v4 firmware). 0 turns the OSC server off. 



**Args:**
 
 - <b>`port`</b> (int):  The UDP port, or 0 to turn the OSC server off. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2291"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setPaletteBlendTime`

```python
setPaletteBlendTime(nMillis: int, saveToFlash: bool = False)
```

Sets the palette blend duration: how long a palette change takes to crossfade (v4 firmware). 0 snaps instantly. The Pixelblaze clamps it to 0 to 5000 ms. 



**Args:**
 
 - <b>`nMillis`</b> (int):  The palette blend duration in milliseconds. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2282"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setPaletteTimer`

```python
setPaletteTimer(nMillis: int, saveToFlash: bool = False)
```

Sets the palette cycle interval: how long each palette holds while the override cycles (v4 firmware). The Pixelblaze clamps it to 0.5 to 600 seconds. 



**Args:**
 
 - <b>`nMillis`</b> (int):  The palette cycle interval in milliseconds. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L2748"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setPixelCount`

```python
setPixelCount(nPixels: int, saveToFlash: bool = False)
```

Sets the number of LEDs attached to the Pixelblaze. 

Note that changing the number of pixels does not recalculate the pixelMap. 



**Args:**
 
 - <b>`nPixels`</b> (int):  The number of pixels. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1441"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setPlaylistPosition`

```python
setPlaylistPosition(position: int)
```

Plays the playlist item at the given index, as clicking it in the webUI does. The Pixelblaze has no "previous" command; the webUI steps back by sending the previous index. 



**Args:**
 
 - <b>`position`</b> (int):  The zero-based index of the playlist item to play. 

---

<a href="../pixelblaze/pixelblaze.py#L1224"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setPower`

```python
setPower(powerOn: bool)
```

Turns the output on or off, like the power button in the webUI (v4 firmware). 

The power state is never saved; it is always on after a reboot. Turning on may raise a brightness of zero to a minimum level, and may override the auto-off schedule until its next transition. The Pixelblaze answers with a frame carrying brightness, power and brightnessOverride. 



**Args:**
 
 - <b>`powerOn`</b> (bool):  True for on, False for off. 

---

<a href="../pixelblaze/pixelblaze.py#L3650"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSavePatternOnButton`

```python
setSavePatternOnButton(doSave: bool, saveToFlash: bool = False)
```

Sets "Save pattern on button press" (v3 and later): the button remembers whichever pattern it lands on, so the Pixelblaze starts on it next time. 



**Args:**
 
 - <b>`doSave`</b> (bool):  True to save the pattern on button press. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1122"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSendPreviewFrames`

```python
setSendPreviewFrames(doUpdates: bool)
```

Set whether or not the Pixelblaze sends pattern preview frames. 



**Args:**
 
 - <b>`doUpdates`</b> (bool):  True sends preview frames, False stops. 

---

<a href="../pixelblaze/pixelblaze.py#L3019"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSensorSources`

```python
setSensorSources(
    accel: int = None,
    light: int = None,
    sound: int = None,
    analog: int = None,
    saveToFlash: bool = False
)
```

Sets multiple sensor input source preferences at once. 

Useful for bulk configuration of all sensor inputs in a single command. 



**Args:**
 
 - <b>`accel`</b> (int, optional):  Accelerometer source preference (0=preferRemote, 1=preferLocal). Defaults to None (no change). 
 - <b>`light`</b> (int, optional):  Light sensor source preference. Defaults to None (no change). 
 - <b>`sound`</b> (int, optional):  Audio/sound sensor source preference. Defaults to None (no change). 
 - <b>`analog`</b> (int, optional):  Analog input source preference. Defaults to None (no change). 
 - <b>`saveToFlash`</b> (bool):  If True, saves the settings to persistent flash storage. Defaults to False. 



**Examples:**
 # Prefer remote (OTA) audio sensor data from a host bridge pb.setSensorSources(sound=Pixelblaze.sensorSources.preferRemote, saveToFlash=True) 

# Prefer local hardware for all sensors pb.setSensorSources(accel=1, light=1, sound=1, analog=1) 

---

<a href="../pixelblaze/pixelblaze.py#L1275"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSequencerMode`

```python
setSequencerMode(sequencerMode: sequencerModes, saveToFlash: bool = False)
```

Sets the sequencer mode to one of the available sequencerModes (Off, ShuffleAll, or Playlist). 



**Args:**
 
 - <b>`sequencerMode`</b> (enum):  The desired sequencer mode. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1413"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSequencerPlaylist`

```python
setSequencerPlaylist(
    playlistContents: dict,
    playlistId: str = '_defaultplaylist_',
    saveToFlash: bool = False
)
```

Replaces the entire contents of the specified playlist.  At the moment, only the default playlist is supported by the Pixelblaze. 



**Args:**
 
 - <b>`playlistContents`</b> (dict):  The new playlist contents. 
 - <b>`playlistId`</b> (str, optional):  The name of the playlist (for future enhancement; currently only '_defaultplaylist_' is supported). Defaults to "_defaultplaylist_". 
 - <b>`saveToFlash`</b> (bool, optional):  If True, adds an outer `save: true` so the firmware writes the playlist to `/l/<playlistId>` (persists across reboots). Defaults to False (RAM-only — lost on reboot). 

---

<a href="../pixelblaze/pixelblaze.py#L1352"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSequencerShuffleTime`

```python
setSequencerShuffleTime(nMillis: int, saveToFlash: bool = False)
```

Sets the time the Pixelblaze's sequencer will run each pattern before switching to the next. 



**Args:**
 
 - <b>`nMillis`</b> (int):  The number of milliseconds to play each pattern. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L1284"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSequencerState`

```python
setSequencerState(sequencerState: bool, saveToFlash: bool = False)
```

Set the run state of the sequencer. 



**Args:**
 
 - <b>`sequencerState`</b> (bool):  A boolean value determining whether or not the sequencer should run. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3634"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setSimpleUiMode`

```python
setSimpleUiMode(doSimpleMode: bool)
```

Enables or disables "Simple UI Mode" which makes the UI more suitable for non-technical audiences. 



**Args:**
 
 - <b>`doSimpleMode`</b> (bool):  Whether to enable "Simple UI Mode". 

---

<a href="../pixelblaze/pixelblaze.py#L2567"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setTimezone`

```python
setTimezone(timezoneName: str)
```

Sets the Pixelblaze's timezone, which specifies how to adjust the clocktime reference provided by the Electromage Discovery Service. 

To clear the timezone, pass an empty string. 



**Args:**
 
 - <b>`timezoneName`</b> (str):  A Unix tzstring specifying how to adjust the clocktime reference provided by the Electromage Discovery Service. 

---

<a href="../pixelblaze/pixelblaze.py#L1361"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setTransitionDuration`

```python
setTransitionDuration(nMillis: int, saveToFlash: bool = False)
```

Sets the transition duration between patterns, whatever moved the sequencer on (v3 and later). The webUI labels it "Seconds of crossfade between patterns". 



**Args:**
 
 - <b>`nMillis`</b> (int):  The transition duration in milliseconds. 
 - <b>`saveToFlash`</b> (bool, optional):  If True, the setting is stored in Flash memory; otherwise the value reverts on a reboot. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L3101"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setWifiConfig`

```python
setWifiConfig(
    ipAddress: str,
    mode: str,
    ssid: str = '',
    passphrase: str = '',
    discover: bool = True,
    timeout: float = 5.0
) → dict
```

Sets the WiFi configuration on the Pixelblaze. 

This is an HTTP-only call that works even in ad-hoc/setup mode without a WebSocket connection. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The IP address of the Pixelblaze. 
 - <b>`mode`</b> (str):  WiFi mode — "CLIENT", "AP", or "SETUP". 
 - <b>`ssid`</b> (str):  The SSID of the network to join or create. Defaults to "". 
 - <b>`passphrase`</b> (str):  The password for the network. Defaults to "". 
 - <b>`discover`</b> (bool):  Whether to enable Electromage discovery. Defaults to True. 
 - <b>`timeout`</b> (float):  Request timeout in seconds. Defaults to 5.0. 



**Returns:**
 
 - <b>`dict`</b>:  Response from the Pixelblaze, typically {"ack": 1}. 

---

<a href="../pixelblaze/pixelblaze.py#L3249"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `unquietAfterUpdate`

```python
unquietAfterUpdate(prior: dict) → None
```

Undo `quietForUpdate`. Only needed when the flash did not happen — a device that actually updated has rebooted into its saved settings. 

---

<a href="../pixelblaze/pixelblaze.py#L698"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `wsReceive`

```python
wsReceive(
    binaryMessageType: messageTypes = None,
    textKeys=None,
    timeout: float = None
) → Union[str, bytes, NoneType]
```

Wait for a message of a particular type from the Pixelblaze. 



**Args:**
 
 - <b>`binaryMessageType`</b> (messageTypes, optional):  The type of binary message to wait for. Defaults to None. 
 - <b>`textKeys`</b> (set, optional):  JSON keys, any one of which identifies the text reply to wait for. A sequencer  state frame answers only a wait for "activeProgram". True waits for the next text frame that is not  statistics or sequencer state, and is the default when no binaryMessageType is given either. Defaults to None. 
 - <b>`timeout`</b> (float, optional):  The number of seconds to wait. Defaults to None, which waits for the receive timeout. 



**Returns:**
 
 - <b>`Union[str, bytes, None]`</b>:  The message received from the Pixelblaze (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred. 

---

<a href="../pixelblaze/pixelblaze.py#L839"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `wsSendBinary`

```python
wsSendBinary(
    binaryMessageType: messageTypes,
    blob: bytes,
    expectedResponse: str = None
)
```

Send a binary command to the Pixelblaze, and optionally wait for a suitable response. 



**Args:**
 
 - <b>`binaryMessageType`</b> (messageTypes, optional):  The type of binary message to send. 
 - <b>`blob`</b> (bytes):  The message body to be sent. 
 - <b>`expectedResponse`</b> (str, optional):  If present, a key carried by the JSON response to each chunk (or a messageTypes for a binary response). Defaults to None. 



**Returns:**
 
 - <b>`response`</b>:  The message received from the Pixelblaze for the last chunk (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred. When a chunk gets no JSON response, the chunks after it are not sent. 

---

<a href="../pixelblaze/pixelblaze.py#L789"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `wsSendJson`

```python
wsSendJson(
    command: dict,
    expectedResponse=None,
    waitForAnyResponse=False
) → Union[str, bytes, NoneType]
```

Send a JSON-formatted command to the Pixelblaze, and optionally wait for a suitable response. 



**Args:**
 
 - <b>`command`</b> (dict):  A Python dictionary which will be sent to the Pixelblaze as a JSON command. 
 - <b>`expectedResponse`</b> (str, optional):  If present, a key carried by the JSON reply to the command (or a messageTypes for a binary reply). Defaults to None. 
 - <b>`waitForAnyResponse`</b> (bool, optional):  If True and expectedResponse is None, return the next text frame that is not a statistics or sequencer state frame. That frame is whatever the Pixelblaze sent next, not necessarily a reply to this command. Defaults to False (fire-and-forget). 



**Returns:**
 
 - <b>`Union[str, bytes, None]`</b>:  The message received from the Pixelblaze (of type bytes for binaryMessageTypes, otherwise of type str), or None if a timeout occurred. 


---

<a href="../pixelblaze/pixelblaze.py#L3898"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `PBB`
This class provides methods for importing, exporting, and manipulating the contents of a Pixelblaze Binary Backup, as created from the Settings menu on a Pixelblaze. 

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



**Note:**

> The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above. 

<a href="../pixelblaze/pixelblaze.py#L3926"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(name: str, blob: bytes)
```

Initializes a new Pixelblaze Binary Backup (PBB) object. 



**Args:**
 
 - <b>`id`</b> (str):  The patternId of the pattern. 
 - <b>`blob`</b> (bytes):  The binary contents of the pattern. 



**Note:**

> This method is not intended to be called directly; use the static methods `fromFile()`, `fromIpAddress()` or `fromPixelblaze()` methods to create and return a Pixelblaze Binary Backup (PBB) object. 


---

#### <kbd>property</kbd> deviceName

Gets the user-friendly name of the device from which this PixelBlazeBackup was made. 



**Returns:**
 
 - <b>`str`</b>:  The user-friendly name of the device from which this PixelBlazeBackup was made. 



---

<a href="../pixelblaze/pixelblaze.py#L4087"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `deleteFile`

```python
deleteFile(fileName: str)
```

Removes a particular file from this PixelBlazeBackup. 



**Args:**
 
 - <b>`fileName`</b> (str):  The name of the file to be deleted. 

---

<a href="../pixelblaze/pixelblaze.py#L3940"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromFile`

```python
fromFile(fileName: str) → PBB
```

Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str):  The filename of the Pixelblaze Binary Backup. 



**Returns:**
 
 - <b>`PBB`</b>:  A new Pixelblaze Binary Backup object. 

---

<a href="../pixelblaze/pixelblaze.py#L3953"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromIpAddress`

```python
fromIpAddress(ipAddress: str, proxyUrl: str = None, verbose: bool = False) → PBB
```

Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from a Pixelblaze specified by IP address. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1"). 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 
 - <b>`verbose`</b> (bool, optional):  A boolean specifying whether to print detailed progress statements. Defaults to False. 



**Returns:**
 
 - <b>`PBB`</b>:  A new Pixelblaze Binary Backup object. 

---

<a href="../pixelblaze/pixelblaze.py#L3970"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromPixelblaze`

```python
fromPixelblaze(pb: Pixelblaze, verbose: bool = False) → PBB
```

Creates and returns a new Pixelblaze Binary Backup whose contents are loaded from an existing Pixelblaze object. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  A Pixelblaze object. 
 - <b>`verbose`</b> (bool, optional):  A boolean specifying whether to print detailed progress statements. Defaults to False. 



**Returns:**
 
 - <b>`PBB`</b>:  A new Pixelblaze Binary Backup object. 

---

<a href="../pixelblaze/pixelblaze.py#L4065"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getFile`

```python
getFile(fileName: str) → bytes
```

Returns the contents of a particular file contained in this PixelBlazeBackup. 



**Args:**
 
 - <b>`fileName`</b> (str):  The name of the file to be returned. 



**Returns:**
 
 - <b>`bytes`</b>:  The contents of the requested file. 

---

<a href="../pixelblaze/pixelblaze.py#L4013"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getFileList`

```python
getFileList(fileTypes: fileTypes = <fileTypes.fileAll: 63>) → list[str]
```

Returns a sorted list of the files contained in this PixelBlazeBackup. 

A file under "/p/" or "/x/" is a pattern, or the settings of a pattern, only when it is named for a pattern ID. Any other file there is a `fileOther`. 



**Args:**
 
 - <b>`fileTypes`</b> (fileTypes, optional):  An bitwise enumeration indicating the types of files to list. Defaults to fileTypes.fileAll. 



**Returns:**
 
 - <b>`list[str]`</b>:  A list of filenames. 

---

<a href="../pixelblaze/pixelblaze.py#L4076"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `putFile`

```python
putFile(fileName: str, fileContents: bytes)
```

Inserts or replaces the contents of a particular file into this PixelBlazeBackup. 



**Args:**
 
 - <b>`fileName`</b> (str):  The name of the file to be stored. 
 - <b>`fileContents`</b> (bytes):  The contents of the file to be stored. 

---

<a href="../pixelblaze/pixelblaze.py#L4098"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toFile`

```python
toFile(fileName: str = None, explode: bool = False)
```

Writes this Pixelblaze Binary Backup to a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str, optional):  If specified, the filename of the Pixelblaze Binary Backup to be created; otherwise the originating Pixelblaze name is used. Defaults to None. 
 - <b>`explode`</b> (bool, optional):  If specified, also exports the files within the Pixelblaze Binary Backup to a subdirectory. Defaults to False. 



**Raises:**
 
 - <b>`ValueError`</b>:  If the backup holds a file whose name leads out of that subdirectory. 

---

<a href="../pixelblaze/pixelblaze.py#L4163"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toIpAddress`

```python
toIpAddress(ipAddress: str, proxyUrl: str = None, verbose: bool = False)
```

Restores the contents of this PixelBlazeBackup to a Pixelblaze identified by IP Address. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1"). 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 
 - <b>`verbose`</b> (bool, optional):  A boolean specifying whether to print detailed progress statements. Defaults to False. 

---

<a href="../pixelblaze/pixelblaze.py#L4175"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toPixelblaze`

```python
toPixelblaze(pb: Pixelblaze, verbose: bool = False)
```

Uploads the contents of this PixelBlazeBackup to the destination Pixelblaze. 

v4 firmware stores patterns in a different file format than v2 and v3. A pattern in the other format is recompiled with the destination's compiler. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  A Pixelblaze object. 
 - <b>`verbose`</b> (bool, optional):  A boolean specifying whether to print detailed progress statements. Defaults to False. 



**Raises:**
 
 - <b>`ValueError`</b>:  If a pattern cannot be converted, or if the destination firmware is older than 3.70 and a playlist in the backup names a pattern that the backup does not have. Nothing on the Pixelblaze has been changed. 


---

<a href="../pixelblaze/pixelblaze.py#L4252"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `PBP`
This class represents a Pixelblaze Binary Pattern, as stored on the Pixelblaze filesystem or contained in a Pixelblaze Binary Backup. 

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





**Note:**

> The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above. 

<a href="../pixelblaze/pixelblaze.py#L4295"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(id: str, blob: bytes)
```

Initializes a new Pixelblaze Binary Pattern (PBP) object. 



**Args:**
 
 - <b>`id`</b> (str):  The patternId of the pattern. 
 - <b>`blob`</b> (bytes):  The binary contents of the pattern. 



**Note:**

> This method is not intended to be called directly; use the static methods `fromBytes()`, `fromFile()`, `fromIpAddress()` or `fromPixelblaze()` methods to create and return a PBP object. 


---

#### <kbd>property</kbd> binaryData

Returns (as a collection of bytes) this Pixelblaze Binary Pattern (PBP) as stored on the Pixelblaze. 



**Returns:**
 
 - <b>`bytes`</b>:  The pattern file contents. 

---

#### <kbd>property</kbd> byteCode

Returns (as a collection of bytes) the bytecode of the pattern contained in this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`bytes`</b>:  The bytecode of the pattern contained in this Pixelblaze Binary Pattern (PBP). 

---

#### <kbd>property</kbd> id

Returns the patternId of the pattern contained in this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`str`</b>:  The patternId of the pattern contained in this Pixelblaze Binary Pattern (PBP). 

---

#### <kbd>property</kbd> jpeg

Returns (as a collection of bytes) the preview JPEG of the pattern contained in this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`bytes`</b>:  The preview JPEG of the pattern contained in this Pixelblaze Binary Pattern (PBP). 

---

#### <kbd>property</kbd> name

Returns the (human-readable) name of the pattern contained in this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`str`</b>:  The (human-readable) name of the pattern contained in this Pixelblaze Binary Pattern (PBP). 

---

#### <kbd>property</kbd> sourceCode

Returns the source code of the pattern in this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`str`</b>:  The source code of the pattern as a JSON-encoded string. 

---

#### <kbd>property</kbd> version

Returns the file format version of this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`int`</b>:  2 for v2 and v3 firmware, 3 for v4. 



---

<a href="../pixelblaze/pixelblaze.py#L4593"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `explode`

```python
explode(path: str = None)
```

Exports all the components of this Pixelblaze Binary Pattern (PBP) as separate files. 



**Args:**
 
 - <b>`path`</b> (str, optional):  If provided, a pathname for the folder in which to export the components; otherwise derived from the patternId. Defaults to None. 

---

<a href="../pixelblaze/pixelblaze.py#L4309"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromBytes`

```python
fromBytes(patternId: str, blob: bytes) → PBP
```

Creates and returns a new Pixelblaze Binary Pattern (PBP) whose contents are initialized from a bytes array. 



**Args:**
 
 - <b>`patternId`</b> (str):  A patternId for the Pixelblaze Binary Pattern to be created. 
 - <b>`blob`</b> (bytes):  The binary contents of the Pixelblaze Binary Pattern to be created. 



**Returns:**
 
 - <b>`PBP`</b>:  A new Pixelblaze Binary Pattern object. 

---

<a href="../pixelblaze/pixelblaze.py#L4367"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromComponents`

```python
fromComponents(
    patternId: str,
    name: str,
    previewImage: bytes,
    byteCode: bytes,
    sourceCode: str,
    version: int = 2
) → PBP
```

Creates and returns a new Pixelblaze Binary Pattern (PBP) by building it from individual components. 



**Args:**
 
 - <b>`patternId`</b> (str):  The 17-character pattern ID. 
 - <b>`name`</b> (str):  The human-readable pattern name. 
 - <b>`previewImage`</b> (bytes):  JPEG preview image data. 
 - <b>`byteCode`</b> (bytes):  Compiled bytecode. 
 - <b>`sourceCode`</b> (str):  Pattern js source code (e.g. exported render function...). 
 - <b>`version`</b> (int, optional):  The pattern file format version: 2 for v2 and v3 firmware, 3 for v4. Defaults to 2. 



**Returns:**
 
 - <b>`PBP`</b>:  A new Pixelblaze Binary Pattern object. 

---

<a href="../pixelblaze/pixelblaze.py#L4323"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromFile`

```python
fromFile(fileName: str) → PBP
```

Creates and returns a new Pixelblaze Binary Pattern (PBP) whose contents are loaded from a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str):  The name of the file to be loaded into a Pixelblaze Binary Pattern. 



**Returns:**
 
 - <b>`PBP`</b>:  A new Pixelblaze Binary Pattern object. 

---

<a href="../pixelblaze/pixelblaze.py#L4336"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromIpAddress`

```python
fromIpAddress(ipAddress: str, patternId: str, proxyUrl: str = None) → PBP
```

Creates and returns a new pattern Pixelblaze Binary Pattern (PBP) whose contents are downloaded from a URL. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1"). 
 - <b>`patternId`</b> (str):  The patternId of the Pixelblaze Binary Pattern to be loaded from the Pixelblaze. 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 



**Returns:**
 
 - <b>`PBP`</b>:  A new Pixelblaze Binary Pattern object. 

---

<a href="../pixelblaze/pixelblaze.py#L4353"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromPixelblaze`

```python
fromPixelblaze(pb: Pixelblaze, patternId: str) → PBP
```

Creates and returns a new pattern Pixelblaze Binary Pattern (PBP) whose contents are downloaded from an active Pixelblaze object. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  An active Pixelblaze object. 
 - <b>`patternId`</b> (str):  The patternId of the Pixelblaze Binary Pattern to be loaded from the Pixelblaze. 



**Returns:**
 
 - <b>`PBP`</b>:  A new Pixelblaze Binary Pattern object. 

---

<a href="../pixelblaze/pixelblaze.py#L4547"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `needsRecompile`

```python
needsRecompile(pb: Pixelblaze) → bool
```

Returns whether this pattern's file format differs from the one a Pixelblaze's firmware uses. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  The Pixelblaze the pattern would be sent to. 



**Returns:**
 
 - <b>`bool`</b>:  True if the pattern must be recompiled before that Pixelblaze can load it. 

---

<a href="../pixelblaze/pixelblaze.py#L4558"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `recompiled`

```python
recompiled(pb: Pixelblaze) → PBP
```

Returns a copy of this pattern compiled for a Pixelblaze's firmware, keeping the id, name, preview and source. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  The Pixelblaze whose compiler and file format to use. 



**Returns:**
 
 - <b>`PBP`</b>:  The recompiled pattern. 

---

<a href="../pixelblaze/pixelblaze.py#L4578"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toEPE`

```python
toEPE() → EPE
```

Creates a new Electromage Pattern Export (EPE) and initializes it from the contents of this Pixelblaze Binary Pattern (PBP). 



**Returns:**
 
 - <b>`EPE`</b>:  A new Electromage Pattern Export object. 

---

<a href="../pixelblaze/pixelblaze.py#L4497"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toFile`

```python
toFile(fileName: str = None)
```

Saves this Pixelblaze Binary Pattern (PBP) to a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str, optional):  If provided, A name for the Pixelblaze Binary Pattern file to be created; otherwise, the name is derived from the patternId. Defaults to None. 

---

<a href="../pixelblaze/pixelblaze.py#L4510"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toIpAddress`

```python
toIpAddress(ipAddress: str, proxyUrl: str = None)
```

Uploads this Pixelblaze Binary Pattern (PBP) to a Pixelblaze identified by its IP address. 



**Args:**
 
 - <b>`ipAddress`</b> (str):  The Pixelblaze's IPv4 address in the usual dotted-quads numeric format (for example, "192.168.4.1"). 
 - <b>`proxyUrl`</b> (str, optional):  The url of a proxy, if required, in the format "protocol://ipAddress:port" (for example, "http://192.168.0.1:8888"). Defaults to None. 

---

<a href="../pixelblaze/pixelblaze.py#L4521"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toPixelblaze`

```python
toPixelblaze(pb: Pixelblaze)
```

Uploads this Pixelblaze Binary Pattern (PBP) to an active Pixelblaze object. 



**Args:**
 
 - <b>`pb`</b> (Pixelblaze):  An active Pixelblaze object. 



**Raises:**
 
 - <b>`ValueError`</b>:  If the Pixelblaze refuses the pattern, or if firmware that reports the result of a save (v3.21 and later) does not report it. 


---

<a href="../pixelblaze/pixelblaze.py#L4635"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `EPE`
This class provides methods for importing, exporting, and manipulating the contents of an Electromage Pattern Export (EPE), as exported from the Patterns list on a Pixelblaze. 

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



**Note:**

> The constructor is not intended to be called directly; objects are created and returned from the object creation methods described above. 

<a href="../pixelblaze/pixelblaze.py#L4659"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(blob: bytes)
```

Initializes a new Electromage Pattern Export (EPE) object. 



**Args:**
 
 - <b>`blob`</b> (bytes):  The contents of the Electromage Pattern Export (EPE). 



**Note:**

> This method is not intended to be called directly; use the static methods `fromBytes()` or `fromFile()` to create and return an Electromage Pattern Export object. 


---

#### <kbd>property</kbd> patternId

Returns the patternId of the pattern contained in this Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`str`</b>:  The patternId of the pattern contained in this Electromage Pattern Export (EPE). 

---

#### <kbd>property</kbd> patternName

Returns the human-readable name of the pattern in this Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`str`</b>:  The human-readable name of the pattern contained in this Electromage Pattern Export (EPE). 

---

#### <kbd>property</kbd> previewImage

Returns (as bytes) the preview JPEG of the pattern contained in this Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`bytes`</b>:  The preview JPEG of the pattern contained in this Electromage Pattern Export (EPE). 

---

#### <kbd>property</kbd> sourceCode

Returns the source code of the pattern contained in this Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`str`</b>:  The sourceCode of the pattern contained in this Electromage Pattern Export (EPE). 



---

<a href="../pixelblaze/pixelblaze.py#L4748"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `explode`

```python
explode(path: str)
```

Exports the components of this Electromage Pattern Export (EPE) to separate files. 



**Args:**
 
 - <b>`path`</b> (str):  If provided, a pathname for the folder in which to export the components; otherwise derived from the patternId. Defaults to None. 

---

<a href="../pixelblaze/pixelblaze.py#L4671"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromBytes`

```python
fromBytes(blob: bytes) → EPE
```

Creates and returns a new Electromage Pattern Export (EPE) whose contents are loaded from a bytes array. 



**Args:**
 
 - <b>`blob`</b> (bytes):  The data from which to create the Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`EPE`</b>:  A new Electromage Pattern Export (EPE) object. 

---

<a href="../pixelblaze/pixelblaze.py#L4684"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `fromFile`

```python
fromFile(fileName: str) → EPE
```

Creates and returns a new portable pattern EPE whose contents are loaded from a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str):  The name of the file from which to create the Electromage Pattern Export (EPE). 



**Returns:**
 
 - <b>`EPE`</b>:  A new Electromage Pattern Export (EPE) object. 

---

<a href="../pixelblaze/pixelblaze.py#L4737"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `toFile`

```python
toFile(fileName: str = None)
```

Saves this Electromage Pattern Export (EPE) to a file on disk. 



**Args:**
 
 - <b>`fileName`</b> (str, optional):  If provided, a name for the file to be created; otherwise derived from the patternId. Defaults to None. 


---

<a href="../pixelblaze/pixelblaze.py#L4785"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `PixelblazeEnumerator`
Listens on a network to detect available Pixelblazes, which the user can then list or open as Pixelblaze objects.  Also provides time synchronization services for running synchronized patterns on a network of Pixelblazes. 

<a href="../pixelblaze/pixelblaze.py#L4805"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(hostIP='0.0.0.0')
```

Create an object that listens continuously for Pixelblaze beacon packets, maintains a list of Pixelblazes and supports synchronizing time on multiple Pixelblazes to allows them to run patterns simultaneously. Takes the IPv4 address of the interface to use for listening on the calling computer. Listens on all available interfaces if hostIP is not specified. 




---

<a href="../pixelblaze/pixelblaze.py#L4865"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `disableTimesync`

```python
disableTimesync()
```

Turns off the time synchronization -- the PixelblazeEnumerator will not automatically synchronize Pixelblazes. 

---

<a href="../pixelblaze/pixelblaze.py#L4857"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `enableTimesync`

```python
enableTimesync()
```

Instructs the PixelblazeEnumerator object to automatically synchronize time on all Pixelblazes. (Note that time synchronization is off by default when a new PixelblazeEnumerator is created.) 

---

<a href="../pixelblaze/pixelblaze.py#L4954"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `getPixelblazeList`

```python
getPixelblazeList()
```





---

<a href="../pixelblaze/pixelblaze.py#L4848"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `setDeviceTimeout`

```python
setDeviceTimeout(ms)
```

Sets the interval in milliseconds which the enumerator will wait without hearing from a device before removing it from the active devices list. 

The default timeout is 30000 (30 seconds). 

---

<a href="../pixelblaze/pixelblaze.py#L4872"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `start`

```python
start(hostIP)
```

Open socket for listening to Pixelblaze datagram traffic, set appropriate options and bind to specified interface and start listener thread. 



**Raises:**
 
 - <b>`OSError`</b>:  If UDP port 1889 cannot be bound (typically because another  listener already holds it). See `openBeaconSocket`. 

---

<a href="../pixelblaze/pixelblaze.py#L4889"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `stop`

```python
stop()
```

Stop listening for datagrams, terminate listener thread and close socket. 


---

<a href="../pixelblaze/pixelblaze.py#L4973"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `SensorPacket`
This class builds and parses the UDP datagrams that carry Sensor Expansion Board readings to Pixelblazes. 

A Pixelblaze that leads a sync group broadcasts its Sensor Board readings to the group as "expansion board" datagrams on port 1889, and any Pixelblaze whose source preference for that reading is `sensorSources.preferRemote` uses them in place of its own. Nothing in the packet is specific to real hardware, so a host program can synthesize the readings and drive sound-reactive patterns with no board attached anywhere on the network. 

This is far cheaper for the Pixelblaze than pushing the same values with [`setActiveVariables()`](#method-setactivevariables): one 104-byte datagram replaces a websocket frame of JSON that the device has to parse on the thread that renders patterns. Updates can run at the board's native ~40Hz without costing framerate, and one broadcast reaches every Pixelblaze on the network at once. 

**WIRE FORMAT** (little-endian, 104 bytes) 

| Offset | Type       | Field                                       | | -----: | ---------- | ------------------------------------------- | |      0 | uint32     | packet type (50, "expansion board")         | |      4 | uint32     | sender id                                   | |      8 | uint32     | sender time, in milliseconds                | |     12 | uint8      | expansion type (1, an SB1.0 sensor board)   | |     13 | uint8[3]   | padding                                     | |     16 | uint16[32] | frequencyData                               | |     80 | uint16     | energyAverage                               | |     82 | uint16     | maxFrequencyMagnitude                       | |     84 | uint16     | maxFrequency, in Hz                         | |     86 | int16[3]   | accelerometer                               | |     92 | uint16     | light                                       | |     94 | uint16[5]  | analogInputs                                | 

Everything from offset 16 on is the sensor board's own SB1.0 serial frame with its "SB1.0" and "END" delimiters stripped. 

**SCALING** 

The wire carries integers; patterns see floats. Readings that a pattern reads as 0.0-1.0 (`frequencyData`, `energyAverage`, `maxFrequencyMagnitude`, `light`, `analogInputs`) are sent as `value * 65536`, clamped to a uint16; `accelerometer` is bipolar and is sent as `value * 32768` as an int16. `maxFrequency` is not scaled at all -- it is a frequency in Hz. 

Measured on firmware 3.70 by sending known values and reading the pattern's globals back with `getVars`: `light` 8192 -> 0.125, `frequencyData[8]` 8192 
-> 0.125, `frequencyData[16]` 16384 -> 0.25, `energyAverage` 16384 -> 0.25, `maxFrequency` 1170 -> 1170. So the same reading sent as a datagram or with [`setActiveVariables()`](#method-setactivevariables) reaches the pattern as the same number. 

**CREATION** 
- [`pack()`](#method-pack) 

**PARSING** 
- [`unpack()`](#method-unpack) 




---

<a href="../pixelblaze/pixelblaze.py#L5083"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>classmethod</kbd> `pack`

```python
pack(
    frequencyData=None,
    energyAverage: float = 0.0,
    maxFrequency: float = 0.0,
    maxFrequencyMagnitude: float = 0.0,
    accelerometer=None,
    light: float = 0.0,
    analogInputs=None,
    senderId: int = 0,
    senderTime: int = None
) → bytes
```

Builds a sensor board datagram from pattern-scale readings. 

Every reading is optional; anything omitted is sent as zero, which is what a real sensor board reports for a sensor that sees nothing. 



**Args:**
 
 - <b>`frequencyData`</b> (optional):  32 frequency bin magnitudes, each 0.0-1.0. Defaults to all zeroes. 
 - <b>`energyAverage`</b> (float, optional):  Overall loudness, 0.0-1.0. Defaults to 0. 
 - <b>`maxFrequency`</b> (float, optional):  Frequency of the loudest bin, in Hz. Defaults to 0. 
 - <b>`maxFrequencyMagnitude`</b> (float, optional):  Magnitude of the loudest bin, 0.0-1.0. Defaults to 0. 
 - <b>`accelerometer`</b> (optional):  3 axes, each -1.0-1.0. Defaults to all zeroes. 
 - <b>`light`</b> (float, optional):  Ambient light level, 0.0-1.0. Defaults to 0. 
 - <b>`analogInputs`</b> (optional):  5 analog inputs, each 0.0-1.0. Defaults to all zeroes. 
 - <b>`senderId`</b> (int, optional):  Identifies this sender to the Pixelblaze. Defaults to 0. 
 - <b>`senderTime`</b> (int, optional):  Sender timestamp in milliseconds; the current time if omitted. 



**Returns:**
 
 - <b>`bytes`</b>:  A datagram of `FRAME_SIZE` bytes, ready to send to port `PORT`. 

---

<a href="../pixelblaze/pixelblaze.py#L5124"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>classmethod</kbd> `unpack`

```python
unpack(data: bytes) → dict
```

Parses a sensor board datagram back into pattern-scale readings. 



**Args:**
 
 - <b>`data`</b> (bytes):  A datagram received on port `PORT`. 



**Returns:**
 
 - <b>`dict`</b>:  The readings, keyed as they are named in patterns, plus `senderId` and `senderTime`. 



**Raises:**
 
 - <b>`ValueError`</b>:  If the datagram is not an SB1.0 expansion board packet of the expected size. 


---

<a href="../pixelblaze/pixelblaze.py#L5160"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

## <kbd>class</kbd> `SensorSender`
This class streams synthesized Sensor Expansion Board readings to one or more Pixelblazes over UDP. 



**Example:**
  # Feed a spectrum to every Pixelblaze on the network at 40Hz.  with SensorSender(["255.255.255.255"]) as sender:  while capturing:  sender.send(frequencyData=bins, energyAverage=loudness,  maxFrequency=peakHz, maxFrequencyMagnitude=peakMagnitude) 

The receiving Pixelblaze only uses these readings if its source preference for them is `Pixelblaze.sensorSources.preferRemote` -- see [`setSensorSources()`](#method-setsensorsources). The preference is a preference, though, not a switch: a Pixelblaze with no local sensor board falls back to remote data regardless. 

**The pattern has to be (re)loaded after the frames start arriving.** The firmware binds a pattern's sensor globals to their source when the pattern loads, so a pattern that was already running when streaming began keeps using its own simulated values -- the frames arrive and are ignored, which looks exactly like the packets being malformed. Send a few frames, then call [`reloadActivePattern()`](#method-reloadactivepattern) once. 

Nothing else is required: unicast and broadcast both work, `senderTime` can be anything, the source port doesn't matter, and no sync-group or leader relationship is needed. Once bound, a pattern keeps the last frame it was sent -- on 3.70 it was still showing it 100 seconds after the stream stopped, and reloading the pattern doesn't restore simulation -- so a sender that is shutting down should send a frame of zeroes rather than just stopping, or the pattern freezes on whatever was playing. Verified against firmware 3.70. 

See [`SensorPacket`](#class-sensorpacket) for the datagram itself. 

<a href="../pixelblaze/pixelblaze.py#L5195"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `__init__`

```python
__init__(targets, senderId: int = None, port: int = None, sock=None)
```

Opens a socket for sending sensor data to the given Pixelblazes. 



**Args:**
 
 - <b>`targets`</b>:  IP addresses (or hostnames) to send to. "255.255.255.255" reaches every Pixelblaze on the network. 
 - <b>`senderId`</b> (int, optional):  Identifies this sender to the Pixelblazes. A random id is generated if omitted. 
 - <b>`port`</b> (int, optional):  The destination port. Defaults to `SensorPacket.PORT` (1889). 
 - <b>`sock`</b> (optional):  An existing datagram socket to send from; one is created (and closed by `close()`) if omitted. 



**Raises:**
 
 - <b>`ValueError`</b>:  If no targets are given. 




---

<a href="../pixelblaze/pixelblaze.py#L5250"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `close`

```python
close()
```

Closes the socket, if this object opened it. 

---

<a href="../pixelblaze/pixelblaze.py#L5234"><img align="right" style="float:right;" src="https://img.shields.io/badge/-source-cccccc?style=flat-square"></a>

### <kbd>method</kbd> `send`

```python
send(**readings) → bytes
```

Builds a sensor board datagram and sends it to every target. 



**Args:**
 
 - <b>`**readings`</b>:  Any of the readings accepted by [`SensorPacket.pack()`](#method-pack). 



**Returns:**
 
 - <b>`bytes`</b>:  The datagram that was sent. 




---

_This file was automatically generated via [lazydocs](https://github.com/ml-tooling/lazydocs)._
