#!/usr/bin/env python3
# Import standard library modules.
import os
import subprocess
import sys
import argparse
import fnmatch
import pathlib
import json
import base64
import re
import io

# Install (if necessary) and import 3rd-party modules.
from pixelblaze import *

# ------------------------------------------------

# Callable function for use with zipfile packaging.
def pbbTool():

    def backupToPBB(ipAddress, fileName):
        print(f"Backing up {ipAddress} to {fileName}")
        # Read a Pixelblaze Binary Backup (PBB) from the Pixelblaze at {ipAddress} and write it to {fileName}.
        PBB.fromIpAddress(ipAddress, verbose=args.verbose).toFile(fileName, args.explode)

    def restoreFromPBB(ipAddress, fileName):
        print(f"Restoring {ipAddress} from {fileName}")
        # Read a Pixelblaze Binary Backup (PBB) from {fileName} and write it to the Pixelblaze at {ipAddress}.
        PBB.fromFile(fileName).toIpAddress(ipAddress, verbose=args.verbose)

    def cloneFromPBB(ipAddress, fileName):
        print(f"Cloning {ipAddress} from {fileName}")
        # Read a Pixelblaze Binary Backup (PBB) from {fileName} and write only the patterns to the Pixelblaze at {ipAddress}.
        pbb = PBB.fromFile(fileName)
        pb = Pixelblaze(ipAddress)
        # Work out what to upload first. v4 firmware stores patterns under /x/ in file format 3, earlier
        # firmware under /p/ in format 2, so a pattern from a backup of the other kind is recompiled on the
        # destination's compiler and stored at the destination's path. A pattern that does not convert
        # stops the clone before anything is deleted.
        uploads = []
        failures = []
        for filename in pbb.getFileList(PBB.fileTypes.filePattern | PBB.fileTypes.filePatternSetting):
            contents = pbb.getFile(filename)
            patternId = filename[3:].removesuffix(".c")
            destination = pb.getPatternPath(patternId)
            if filename.endswith(".c"):
                destination += ".c"
            else:
                try:
                    pbp = PBP.fromBytes(patternId, contents)
                    if pbp.needsRecompile(pb): contents = pbp.recompiled(pb).binaryData
                except Exception as e:
                    failures.append(f"{filename} ({e})")
            uploads.append((filename, destination, contents))
        if failures:
            print(f"Clone not started, could not convert {', '.join(failures)}")
            return
        # A clone leaves the playlist on the Pixelblaze as it is. Firmware before 3.70 is soft-bricked by a
        # playlist that names a pattern it cannot load, so every pattern in the playlist has to be in the backup.
        if (pb.getVersionMajor(), pb.getVersionMinor()) < (3, 70):
            patternIds = {destination[3:] for filename, destination, contents in uploads if not destination.endswith(".c")}
            missing = []
            for playlistFile in pb.getFileList(PBB.fileTypes.filePlaylist):
                playlist = pb.getFile(playlistFile)
                if playlist:
                    missing += [str(item.get('id')) for item in json.loads(playlist).get('items', []) if item.get('id') not in patternIds]
            if missing:
                print(f"Clone not started, the playlist on {ipAddress} names patterns that are not in the backup: {', '.join(missing)}")
                return
        # Delete all the patterns that are currently loaded on the Pixelblaze.
        for filename in pb.getFileList(PBB.fileTypes.filePattern | PBB.fileTypes.filePatternSetting):
            if args.verbose: print(f"  Deleting {filename}")
            pb.deleteFile(filename)
        # Upload all the patterns in this PixelBlazeBackup to the Pixelblaze.
        for filename, destination, contents in uploads:
            if args.verbose: print(f"  Uploading {filename} as {destination}")
            pb.putFile(destination, contents)

    def listPBB(pbb:PBB):
        if args.verbose:
            # List all the files on the filesystem by internal name.
            print(f"The backup of '{pbb.deviceName}' contains the following files:")
            fileNames = pbb.getFileList()
            patternFiles = pbb.getFileList(PBB.fileTypes.filePattern | PBB.fileTypes.filePatternSetting)
            for fileName in fileNames:
                realName = ""
                # Patterns live under /p/ (v2, v3) or /x/ (v4). A ".c" file holds a pattern's control values
                # and can outlive its pattern, so only look up the name when the pattern file is present.
                if fileName in patternFiles:
                    if fileName.endswith('.c'):
                        if fileName[:-2] in fileNames:
                            realName = f"({PBP.fromBytes(pathlib.Path(fileName[3:]).stem, pbb.getFile(fileName[:-2])).name} controls)"
                        else:
                            realName = "(controls of a pattern that is not in this backup)"
                    else:
                        realName = f"  ({PBP.fromBytes(pathlib.Path(fileName[3:]).stem, pbb.getFile(fileName)).name})"
                print(f'  {fileName} {realName}')
        else:
            # List the user-friendly Pattern names.
            print(f"The backup of '{pbb.deviceName}' contains the following patterns:")
            patterns = []
            # Only list the friendly names of the pattern files.
            for fileName in pbb.getFileList(PBB.fileTypes.filePattern):
                pbp = PBP.fromBytes(pathlib.Path(fileName).stem, pbb.getFile(fileName))
                patterns.append((fileName, pbp.name))

            # Sort the pattern list by name because the it was originally sorted by ID.
            patterns.sort(key=lambda tup: str.lower(tup[1]))
            for patternName in patterns:
                print(f'  {patternName[1]}')

    def extractFromPBB(pbbFile, patternName):
        print(f"Extracting patterns matching '{patternName} from '{pbbFile}':")
        # Read a Pixelblaze Binary Backup (PBB) from {fileName} and write only the patterns to the Pixelblaze at {ipAddress}.
        pbb = PBB.fromFile(pbbFile)
        # Go through the list of patterns stored in the Pixelblaze Binary Backup...
        for fileName in pbb.getFileList(PBB.fileTypes.filePattern):
            # ...convert them into Pixeblaze Binary Pattern objects...
            pbp = PBP.fromBytes(pathlib.Path(fileName).stem, pbb.getFile(fileName))
            if fnmatch.fnmatch(pbp.name, patternName):
                # ...and export any with matching patternNames as files.
                print(f'  {pbp.name}')
                pbp.toEPE().toFile(pathlib.Path(pbbFile).with_name(pbp.name).with_suffix('.epe'))

# ------------------------------------------------

    # Create the top-level parser.
    parser = argparse.ArgumentParser(prog='pbbTool')
    # Create separate subparsers for the commands.
    subparsers = parser.add_subparsers(required=True, dest='command')
    # Create the subparser for the "backup" command.
    parserBackup = subparsers.add_parser('backup', help='backup --ipAddress=* --pbbFile=*')
    parserBackup.add_argument("--ipAddress", default='*', help="The (wildcard-enabled) IP address of the Pixelblaze to backup FROM; defaults to '*'")
    parserBackup.add_argument("--pbbFile", default='*', help="The (wildcard-enabled) filename of the PixelBlazeBackup (PBB) file to backup TO; defaults to './*'")
    parserBackup.add_argument("--explode", action='store_true', help="Explode the backup file into its components")
    parserBackup.add_argument("--verbose", action='store_true', help="Display debugging output")
    parserBackup.set_defaults(func=backupToPBB)
    # Create the subparser for the "restore" command.
    parserRestore = subparsers.add_parser('restore', help='restore --ipAddress={ipAddress} --pbbFile={pbbFile.pbb}')
    parserRestore.add_argument("--pbbFile", required=True, help="The filename of the PixelBlazeBackup (PBB) file to restore FROM")
    parserRestore.add_argument("--ipAddress", required=True, help="The IP address of the Pixelblaze to restore TO")
    parserRestore.add_argument("--verbose", action='store_true', help="Display debugging output")
    parserRestore.set_defaults(func=restoreFromPBB)
    # Create the subparser for the "clone" command.
    parserClone = subparsers.add_parser('clone', help='clone --fromAddress={ipAddress} --toAddress={ipAddress}')
    parserClone.add_argument("--pbbFile", required=True, help="The filename of the PixelBlazeBackup (PBB) file to clone FROM")
    parserClone.add_argument("--ipAddress", required=True, help="The IP address of the Pixelblaze to clone TO")
    parserClone.add_argument("--verbose", action='store_true', help="Display debugging output")
    parserClone.set_defaults(func=cloneFromPBB)
    # Create the subparser for the "list" command.
    parserList = subparsers.add_parser('list', help='list --ipAddress=* OR --pbbFile=*')
    listGroup = parserList.add_mutually_exclusive_group(required=True)
    listGroup.add_argument("--pbbFile", help="The filename of the PixelBlazeBackup (PBB) file to list")
    listGroup.add_argument("--ipAddress", default='*', help="The (wildcard-enabled) IP address of the Pixelblaze to list")
    parserList.add_argument("--verbose", action='store_true', help="Display debugging output")
    parserList.set_defaults(func=listPBB)
    # Create the subparser for the "extract" command.
    parserExtract = subparsers.add_parser('extract', help='extract --pbbFile={pbbFile.pbb} --patternName=*')
    parserExtract.add_argument("--pbbFile", required=True, help="The filename of the PixelBlazeBackup (PBB) file to extract")
    parserExtract.add_argument("--patternName", required=True, default='*', help="The (wildcard-enabled) name of the pattern(s) to extract")
    parserExtract.add_argument("--verbose", action='store_true', help="Display debugging output")
    parserExtract.set_defaults(func=extractFromPBB)

    # Parse the command line.
    args = parser.parse_args()

    if args.command in ['backup']:
        # Enumerate the available Pixelblazes on the network and see which ones match.
        for ipAddress in Pixelblaze.EnumerateAddresses(timeout=1500):
            if (fnmatch.fnmatch(ipAddress, args.ipAddress)):
                with Pixelblaze(ipAddress) as pixelblaze:
                    # Substitute in the correct device name for any wildcards in the filename.
                    fileName = pathlib.Path(args.pbbFile.replace('*', pixelblaze.getDeviceName())).with_suffix('.pbb')
                    # Call the appropriate routine to backup.
                    args.func(pixelblaze.ipAddress, fileName)

    elif args.command in ['restore', 'clone']:
        # No wildcarding here; because of the potential data loss everything must be specified explicitly.
        # Call the appropriate routine to restore or clone from backup.
        args.func(args.ipAddress, args.pbbFile)

    elif args.command in ['extract']:
        # Call the appropriate routine to export a pattern from the backup.
        args.func(args.pbbFile, args.patternName)

    elif args.command in ['list']:
        if args.pbbFile is not None:
            for fileName in pathlib.Path().glob(args.pbbFile):
                args.func(PBB.fromFile(fileName))
        elif args.ipAddress is not None:
            # Enumerate the available Pixelblazes on the network and see which ones match.
            for ipAddress in Pixelblaze.EnumerateAddresses(timeout=1500):
                if (fnmatch.fnmatch(ipAddress, args.ipAddress)):
                    args.func(PBB.fromIpAddress(ipAddress))
        else:
            parser.print_usage()

# ------------------------------------------------

# Main routine for invoking directly.
if __name__ == "__main__":
    pbbTool()
    exit()

