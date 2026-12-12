# pixelblaze-client
A Python library that presents a simple, synchronous interface for communicating with and
controlling one or more Pixelblaze LED controllers. 

## Requirements
- Python 3.9 or newer
- websocket-client (installable via `pip install websocket-client`, or from https://github.com/websocket-client/websocket-client)
- requests (installable via `pip install requests`, or from https://github.com/psf/requests)
- pytz (installable via `pip install pytz`, or from https://github.com/stub42/pytz)
- mini-racer (installable via `pip install mini-racer`

## Installation
Install pixelblaze-client with all required packages using pip:

```pip install pixelblaze-client```

Or, if you prefer, drop a copy of [pixelblaze.py](pixelblaze/pixelblaze.py) into your project directory and reference it within your project:

```from pixelblaze import *```

## <a name="documentation"></a>Documentation

API and other documention is available in [Markdown](docs/index.md) and [HTML](https://zranger1.github.io/pixelblaze-client/).

Sample code illustrating usage is provided in the [examples directory](examples/).

**Please note that version 1.0.0 was a major refactoring and enhancement of the library, with many new features and significant changes.** The API surface is completely new. See the the [API documentation](#documentation) for details.  

## Current Version is [**v1.2.0**] - 2026-12-10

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

### Older Versions

See [CHANGELOG.md](CHANGELOG.md) for complete version history.

## Known Issues
- Check our github repo; if you find something, [let us know](/../../issues/new/choose)!
