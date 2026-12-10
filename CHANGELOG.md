# **Change Log** 📜📝

All notable changes to the "**pixelblaze-client**" library will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Changes are categorized into the following types:
- **Added** -- for new features.
- **Changed** -- for changes in existing functionality.
- **Deprecated** -- for soon-to-be removed features.
- **Removed** -- for now removed features.
- **Fixed** -- for any bug fixes.
- **Security** -- in case of vulnerabilities.

---

## Current Version is [**v1.1.8**] - 2026-07-22

## [**Unreleased**]

#### Added

* Pixelblaze v4 firmware support: `/x/` pattern paths and pattern file version 3, the palette, sensor, remotes, routes and inputs config files in file listings and backups, `sendOscPacket()` for sending a prebuilt OSC packet over the websocket, new LED types
* `compilePattern()` supports v4 firmware, which serves one self-contained compiler bundle in its web page
* v4 settings and status accessors: power, palette timer and blend time, OSC port, DMX, remote, input and DMX status, update target, `getBeat()`
* `getPower()` reports a nonzero brightness as on when the firmware has no power setting
* Accessors that were missing for settings and commands that v3 firmware also has: transition duration, save pattern on button, leader and node ids, leader gone timeout, firmware repair (v3.18 and later), playlist position
* Backup restore converts patterns between v3 and v4 formats
* `PBP.version`, `PBP.binaryData`, `PBP.needsRecompile()` and `PBP.recompiled()` for the pattern file format, and a `version` argument for `PBP.fromComponents()`. `getPatternPath()` and `getProgramFileVersion()` give the path and format that a Pixelblaze's firmware uses
* `getMapperFit()` and the `mapperFits` enumeration for the fit selected on the Mapper tab. `createMapData()` takes an optional `mapperFit` argument
* `wsReceive()` takes a `textKeys` argument for the keys of the reply to wait for, and a `timeout` argument
* Unit tests for the receive path, the pixel map and backup restore, which need no Pixelblaze

#### Changed

* Received JSON frames are classified by key presence instead of string prefix because key order is not guaranteed
* A command's reply is matched by a key. No command accepts an arbitrary text frame as its reply, because the Pixelblaze can send any frame at any time. A sequencer state frame is a reply only to a command that waits for `activeProgram`
* Every frame read from the socket is processed, including during send-side buffer maintenance. Chunked messages are assembled across calls, so nothing is dropped
* `getConfigSettings()` completes at the activeProgram that follows the settings JSON on every firmware version, instead of a timeout or a per-version ordering rule
* Firmware versions are read as integer major.minor with an optional suffix ("3.71", "4.0h")
* `getSequencerShuffleTime()` reads the value from the settings dictionary. The `configSequencer` argument keeps its name but now takes the result of `getConfigSettings()`
* Saving a pattern converts the pattern file between v3 and v4 formats when the target firmware differs from the source. It raises `ValueError` when the Pixelblaze refuses the pattern, and on v3.21 and later also when the Pixelblaze does not report the result of the save
* `wsSendBinary()` waits up to 15 seconds for the ack of each chunk, because a write to flash can take 10, and does not send the remaining chunks when one is not acked. On v3 firmware before 3.21, which acks a binary frame twice, it waits for both acks
* `PBP.toPixelblaze()` sends with `wsSendBinary()` again, so each chunk waits for the ack of the one before, as in the webUI. The Pixelblaze drops a chunk that arrives before it has finished with the one before
* Backup restore leaves the Pixelblaze's config.json in place until the backup's copy overwrites it, and no longer uploads the web app files
* Backup restore converts every pattern before it deletes anything, and raises `ValueError` with nothing changed when one does not convert
* Backup restore to firmware before 3.70 raises `ValueError` when a playlist in the backup names a pattern that the backup does not have. That firmware is soft-bricked by such a playlist. Playlists are deleted first and uploaded last
* `getFileList()` lists a file as a pattern or as pattern settings only when it is named for a 17-character pattern ID. The `/p/tmp` file that an unfinished save leaves is now a `fileOther`
* `compilePattern()` keeps the compiler in memory, so a `Pixelblaze` object downloads it again only when the firmware version changes. `allow_cache` controls only the file cache
* The compiler file cache holds only the compiler, the shim that this script depends on is not stored since it might change. The file is now named `<version>.compiler.js`. The `<version>.js` files of earlier releases are not read and not changed, so an earlier release's cache does not conflict
* A wait for a reply gives up after the receive timeout even while unrelated frames keep arriving. It could wait forever under a preview frame stream
* `createMapData()` scales a map the way the Mapper tab of v3 and v4 firmware does. It applies the fit selected on the Mapper tab, centers a dimension that has no range (a dimension that was all zero used to be placed at 0), and rounds to the nearest value instead of down
* `createMapData()` accepts an empty map, a list of numbers as a 1D map, points with different numbers of coordinates, and more than 3 dimensions
* `setMapCoordinates()` writes the coordinates to `/pixelmap.txt` as JSON, so tuples and numpy values give text the Mapper tab can read
* `getMapCoordinates()` accepts a map that does not match the pixelCount, which used to raise `ValueError`. It ignores points beyond the pixelCount and gives a pixel beyond the end of the map the position the Pixelblaze gives it

#### Removed

* `wsSendBinaryChunked()`, which sent chunks without a wait for the Pixelblaze. v4 firmware can drop chunks sent that way, and nothing used it after the change to `PBP.toPixelblaze()`

#### Fixed

* Sequencer shuffle time is converted between the client's milliseconds and the API's seconds. It was sent unconverted
* `getPreviewFrame()` was dropping the first 18 bytes of pixel data from each frame
* `getPreviewImage()` was including the 17-byte pattern id from each chunk in the JPEG data, and could return the image of another pattern that arrived first
* `PBP.toIpAddress()` passed the proxy url as the `ignoreOpenFailure` argument
* `PBB.toFile(explode=True)` and the `pbbTool` list command failed on a backup that holds the `/p/tmp` file of an unfinished save. The export also failed on pattern settings whose pattern is gone
* `PBB.toFile(explode=True)` raises `ValueError` for a file whose name leads out of the export directory
* The compiler file cache is read and written as UTF-8. With another locale encoding, as on Windows, the first compile left an empty cache file and each later compile failed
* The compiler file cache is not used for a firmware version string that is not safe as a file name
* Output expander decoding: startIndex and dataSpeed fields, any channel count, rows grouped by board address
* `getConfigExpander()` returns an empty configuration instead of looping when no expander is configured
* `getPatternAsEpe()` raised `TypeError` because it called `getPatternList()` with a misspelled argument
* `getCpuSpeed()` raised `ValueError` because the Pixelblaze reports the speed as a number and the enum holds strings. `setCpuSpeed()` now sends a number and works on v4
* Opening a connection retries on `ConnectionResetError` like the other connection failures
* `createMapData()` wrote pixel map file version 3 with 3-byte coordinates on v4 firmware, which expects version 2 like v3
* `createMapData()` scaled a dimension wrong when all of its values were negative, and raised `ZeroDivisionError` when all of its values were the same and not zero
* `getMapCoordinates()` raised `ZeroDivisionError` on a map that was saved empty, and on a Pixelblaze with one pixel and no map
* `setMapFunction()` raised an error on a map function that was an arrow function or that ended with a semicolon or a comment
* `setMapCoordinates()` and `setMapFunction()` return True when the map text is saved, as documented. They returned `None`

## [**v1.1.7**] - 2025-12-3

#### Fixed

* Added retry for `WebSocketBadStatusException`
* Fix `savePattern()` functionality and API (add missing PBP feature)
* Various utf-8 / encoding bugs
* PBP putFile path
* Add an integration-ish test!

#### Added

* Created handy `pb` cli
* Implement `waitForAnyResponse` (non-chatty) for WS send
* Cache mini-racer compile eval for speed
* Add and use `PBP.fromComponents()`

## [**v1.1.6**] - 2025-9-2

#### Fixed

* Remove unused re.T import that was causing problems with recent Python versions
* Replaced deprecated py-mini-racer with mini-racer 
* Fixed long-standing bug in output expander board configuration handling

## [**v1.1.5**] - 2025-2-23

#### Fixed

* Added socket timeout to lightweight enumerator
* Various small fixes, improvements and code cleanup

## [**v1.1.4**] - 2024-8-27

#### Fixed

* Update firmware version check for remote pattern compilation
* Added ignoreOpenFailure to Pixelblaze() constructor to allow object creation without immediate connection to Pixelblaze.
* Preview frame image no longer contains unwanted header data

## [**v1.1.3**] - 2024-3-10

* New utility functions added for ledmaps
* Allow object creation if Pixelblaze can't be opened immediately.

### Added

* New method setMapCoordinates()

### Changed

* Refactored createMapData out of setMapFunction
* Call setMapData from setMapFunction and setMapCoordinates
* New argument for Pixelblaze() constructor: "ignoreOpenFailure" (default False). If True, the Pixelblaze object will 
be successfully created even if the Pixelblaze can't be opened immediately. Subsequent attempts to use the Pixelblaze
will automatically retry opening the connection.* 

## [**v1.1.1**] - 2023-2-15

Bug fix - automatic reconnect now works properly on Windows

## [**v1.1.0**] - 2022-12-25

New utility functions.

### Added

* new methods setMapFunction() and compilePattern() for compiling pixelmaps and patterns.



## [**v1.0.2**] - 2022-11-06

Minor fixes and new utility functions.

### Added

* new methods getMapCoordinates() and getMapOffsets() for retrieving spatial location of pixels.

### Fixed

* Fixed websocket parser state machine to better handle unsolicited packets.


## [**v1.0.1**] - 2022-11-04

Minor bug fixes and various adjustments to the compatibility & helper functions.

### Added

* **simple.py** example (in the /examples folder) shows basic Pixelblaze control features: how to set a pattern, change color and change brightness.

### Fixed

* **getActiveVariables** now (correctly) returns a dictionary of variables and values instead of a nested dictionary under the single key "vars"

* **setActivePatternByName** works again


## [**v1.0.0**] - 2022-10-01

This is a major refactoring and enhancement of the **pixelblaze-client** library with many significant changes. The API surface is completely new, but compatibility stubs have been provided for most existing methods to assist in transitioning to the new API.

### Added

* new PBB class for reading, writing and manipulating Pixelblaze Binary Backups for backup/restore of Pixelblaze configurations and patterns.
* new PBP class for reading, writing and manipulating Pixelblaze Binary Patterns as stored within Pixelblaze Binary Backups.
* new EPE class for reading, writing and manipulating Encapsulated Pattern Expressions as imported/exported from the Pixelblaze pattern editor.
* new methods to provide access to all of the features exposed by the Pixelblaze webUI. See the API documentation for more details.
* new example programs to demonstrate the new API.

### Changed

* Many existing methods renamed to give common names to related functions.  See the API documentation for more details.

### Deprecated

* Some existing methods deprecated.  Compatibility stubs have been provided to maintain functionality; warning messages are emitted to encourage movement to the new API.

### Removed

* Some internal methods (names beginning with "_") were removed where no longer required.


## [**v0.9.6**] - 2022-07-19

### Fixed

- Adjusted internal timeout in GetPatternList() to allow more time for slower 
responding Pixelblazes.  

## [**v0.9.5**] - 2022-07-16

### Changed

- Changed ws_recv() to take an optional packetType parameter so that it can receive
arbitrary binary packets.  This will allow callers to read data from things like
the Pixelblaze's new 1000 pixel preview frames. Fun!  Thanks, @pixie!

## [**v0.9.4**] - 2022-02-07

### Added
- Documented getPixelCount/setPixelCount(), which lets you get and set the number of LEDs attached to your Pixelblaze.
- added the pause() and unpause() commands. 

### Changed

- Behavior changes around writes to flash, pattern caching, a few new commands...
- getPatternList() is now cached, for greatly improved performance. The cache timeout can be set by calling setCacheRefreshTime(seconds). The default is 600 seconds, or 10 minutes.
- Reduced unneccessary flash writes - setActivePattern(), setActivePatternId() and setBrightness() now take an optional saveFlash parameter, which is False by default, and uses the enable_flash_save() safety mechanism (described in the API documentation) to prevent inadvertent flash saves.

## [**v0.9.3**] - 2021-06-19

### Fixed
- fixed endian-ness related bug in the enumerator, and changed Pixelblaze.waitforEmptyQueue() to actually do what
it says in the documentation.  (It was throwing an exception on timeouts, rather than returning False
as described.  Thanks to [Nick_W](https://github.com/NickWaterton) for finding the bug and suggesting a fix!)

## [**v0.9.2**] - 2021-01-16

### Added
- Added support for Pixelblaze's updated internal pattern sequencer, starting the sequencer in either playlist or shuffle mode, and pausing and unpausing. See API docs for startSequencer(), pauseSequencer() and playSequencer below.

## [**v0.9.1**] - 2020-12-17

### Added
- Added support for pypi.  You can now install pixelblaze-client with pip.  Once installed, simply `import pixelblaze` in your python programs!

## [**v0.9.0**] - 2020-12-07

### Added 
- New **PixelblazeEnumerator** class that listens continuously for Pixelblaze beacon
packets, maintains a list of visible Pixelblazes and supports synchronizing time
on multiple Pixelblazes to allow them to run patterns simultaneously. 

## [**v0.0.3**] - 2020-12-03

### Added
- Added the ability to handle patterns with multiple color controls. 
- added getColorControlNames() - returns a complete list of all rgb and hsv color controls associated with a pattern

### Changed
- getColorControlName() now explicitly returns the name of the pattern's first color control. (It always did this, but now it's officially defined that way.)

## [**v0.0.2**] - 2020-12-01

### Added
- controlExists(ctl_name, pattern) - returns True if specified control exists in the specified pattern, False otherwise
- getColorControlName() - returns name of rgb or hsv color picker if the pattern has one, None otherwise
- setColorControl(name,color) - allows you to set a color picker control to a 3 element array of color values
- variableExists(var_name) - returns True if specified variable is exported by the current pattern
- If you omit the pattern name argument from getControls() or controlExists(), control data is retrieved for the current pattern if available.

## [**v0.0.1**] - 2020-12-01
Initial release.
