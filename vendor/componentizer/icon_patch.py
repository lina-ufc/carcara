"""Write a GH_IO drawing-bitmap icon without System.Drawing (Carcara local addition).

Upstream builders call ``System.Drawing.Bitmap.FromStream(png)`` +
``chunk.SetDrawingBitmap("IconOverride", bmp)``. System.Drawing only works on
Windows (.NET Framework / GDI+); on macOS Rhino's System.Drawing is a CoreGraphics
port that crashes outside a running Rhino. So the icon is stored on every OS as a
byte array and the item's type code is flipped to drawing-bitmap afterwards.

GH_IO binary item layout: 7-bit-length name, int32 index (-1 = none), int32 type,
data. ByteArray (type 20) and DrawingBitmap (type 37) share the same data layout:
int32 length + bytes (PNG for a bitmap). ``Serialize_Binary()`` output is a raw
deflate stream (wbits -15), so: inflate, flip the type code, deflate.

Usage:
    chunk.SetByteArray(ICON_ITEM, png_bytes)
    ...
    root.SetByteArray("Object", bitmap_icon_blob(chunk.Serialize_Binary()))
"""

import zlib

ICON_ITEM = "IconOverride"
_GH_BYTEARRAY = 20
_GH_DRAWING_BITMAP = 37


def _needle(type_code):
    name = ICON_ITEM.encode("ascii")
    return bytes([len(name)]) + name + b"\xff\xff\xff\xff" + type_code.to_bytes(4, "little")


def bitmap_icon_blob(serialized):
    """Return ``serialized`` (a chunk's Serialize_Binary bytes) with IconOverride
    re-typed from ByteArray to DrawingBitmap."""
    raw = zlib.decompress(bytes(serialized), -15)
    old, new = _needle(_GH_BYTEARRAY), _needle(_GH_DRAWING_BITMAP)
    count = raw.count(old)
    if count != 1:
        raise ValueError(f"expected exactly one {ICON_ITEM} byte-array item, found {count}")
    raw = raw.replace(old, new)
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    return comp.compress(raw) + comp.flush()
