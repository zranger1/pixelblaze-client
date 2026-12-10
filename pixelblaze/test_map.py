#!/usr/bin/env python3
"""Unit tests for the pixel map: `createMapData`, `getMapCoordinates` and `getMapperFit`.

No Pixelblaze required. The expected values follow the scaling the Mapper tab does on v3 and v4 firmware:
each dimension is scaled from its own minimum and maximum, a dimension with no range is centered, Contain
keeps the proportions of the map and centers it, and the result is rounded to the nearest integer.

    python3 -m pytest pixelblaze/test_map.py
"""

import struct

import pytest

from pixelblaze.pixelblaze import Pixelblaze

Fill, Contain = Pixelblaze.mapperFits.Fill, Pixelblaze.mapperFits.Contain


class Device(Pixelblaze):
    """A Pixelblaze object that knows its firmware version and pixelCount without a connection."""

    def __init__(self, version="3.71", pixelCount=0):  # no connection
        self.latestVersion = version
        self.pixelCount = pixelCount

    def getPixelCount(self, configSettings=None):
        return self.pixelCount


def mapData(dimensions, *values):
    """A version 2 map: the header, then 16-bit coordinates."""
    return struct.pack(f"<3I{len(values)}H", 2, dimensions, 2 * len(values), *values)


def test_fill_scales_each_dimension_on_its_own():
    assert Device().createMapData([[0, 0], [1, 2]], mapperFit=Fill) == mapData(2, 0, 0, 65535, 65535)


def test_contain_keeps_proportions_and_centers():
    # x has half the range of y, so it takes the middle half of the world.
    assert Device().createMapData([[0, 0], [1, 2]], mapperFit=Contain) == mapData(2, 16384, 0, 49151, 65535)


@pytest.mark.parametrize("mapperFit", [Fill, Contain])
def test_a_dimension_with_no_range_is_centered(mapperFit):
    assert Device().createMapData([[0, 7], [1, 7]], mapperFit=mapperFit) == mapData(2, 0, 32768, 65535, 32768)


def test_negative_coordinates_scale_from_their_minimum():
    assert Device().createMapData([[-3], [-2], [-1]], mapperFit=Fill) == mapData(1, 0, 32768, 65535)


def test_a_list_of_numbers_is_a_1d_map():
    assert Device().createMapData([0, 5, 10], mapperFit=Fill) == mapData(1, 0, 32768, 65535)


def test_a_point_with_fewer_coordinates_gets_zero():
    assert Device().createMapData([[0, 0], [1, 1], [2]], mapperFit=Fill) == mapData(2, 0, 0, 32768, 65535, 65535, 0)


def test_an_empty_map_is_a_header_with_no_data():
    assert Device().createMapData([], mapperFit=Fill) == struct.pack("<3I", 2, 0, 0)


def test_v4_writes_the_same_file_version_as_v3():
    assert Device("4.0h").createMapData([[0, 0], [1, 2]], mapperFit=Fill) == mapData(2, 0, 0, 65535, 65535)


def test_v2_writes_8_bit_coordinates():
    assert Device("2.29").createMapData([[0, 0], [1, 2]], mapperFit=Fill) == struct.pack("<3I4B", 1, 2, 4, 0, 0, 255, 255)


def test_map_coordinates_are_listed_by_dimension():
    assert Device(pixelCount=2).getMapCoordinates(mapData(2, 0, 0, 65535, 65535)) == [[0.0, 1.0], [0.0, 1.0]]


def test_a_pixel_beyond_the_map_is_placed_by_its_index():
    coordinates = Device(pixelCount=4).getMapCoordinates(mapData(2, 0, 0, 65535, 65535))
    assert coordinates == [[0.0, 1.0, 2 / 4, 3 / 4], [0.0, 1.0, 0.5, 0.5]]


def test_points_beyond_the_pixel_count_are_ignored():
    assert Device(pixelCount=1).getMapCoordinates(mapData(1, 0, 32768, 65535)) == [[0.0]]


@pytest.mark.parametrize("pixelCount, expected", [(1, [0.0]), (3, [0.0, 0.5, 1.0])])
def test_an_empty_map_reads_as_evenly_spaced_pixels(pixelCount, expected):
    assert Device(pixelCount=pixelCount).getMapCoordinates(struct.pack("<3I", 2, 0, 0)) == [expected]


def test_mapper_fit_is_read_as_an_enumeration():
    assert Device().getMapperFit({"mapperFit": 1}) is Contain
    assert Device().getMapperFit({"mapperFit": 0}) is Fill
    assert Device().getMapperFit({}) is None  # firmware without the setting
