"""Sun position for Patna (same formula as web/env.js), in this repo's frame.

    el, az = sun.position(D)            # radians; az from North, clockwise
    v = sun.direction(D)               # unit vector TOWARD the sun, Blender frame
                                       # (+X = North, +Y = West, +Z = up)
"""
from __future__ import annotations

import datetime as dt
import math


def position(D):
    lat, lon, tz = D.meta.latitude, D.meta.longitude, D.meta.utc_offset_hours
    y, m, d = map(int, D.sun.date.split("-"))
    hh, mm = map(int, D.sun.time.split(":"))
    local = dt.datetime(y, m, d, hh, mm, tzinfo=dt.timezone(dt.timedelta(hours=tz)))
    utc = local.astimezone(dt.timezone.utc)
    epoch = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
    days = (utc - epoch).total_seconds() / 86400 + 2440587.5 - 2451545.0
    r = math.radians
    g = r((357.529 + 0.98560028 * days) % 360)
    q = (280.459 + 0.98564736 * days) % 360
    L = r(q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    e = r(23.439 - 0.00000036 * days)
    ra = math.atan2(math.cos(e) * math.sin(L), math.cos(L))
    dec = math.asin(math.sin(e) * math.sin(L))
    gmst = ((18.697374558 + 24.06570982441908 * days) % 24 + 24) % 24
    H = r(gmst * 15 + lon) - ra
    la = r(lat)
    el = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(H))
    az = math.atan2(-math.sin(H) * math.cos(dec), math.sin(dec) * math.cos(la) - math.cos(dec) * math.sin(la) * math.cos(H))
    return el, az % (2 * math.pi)


def direction(D):
    el, az = position(D)
    north, east, up = math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)
    return (north, -east, up)       # +Y is West
