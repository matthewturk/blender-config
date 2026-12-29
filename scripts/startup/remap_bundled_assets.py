"""Re-point linked libraries from Blender's bundled asset libraries
(Essentials node groups, brushes, ...) at the running Blender's own copy.

Files store an absolute path into whichever install linked the asset
(e.g. .../steamapps/common/Blender/5.1/datafiles/assets/brushes/...).
On another machine or Steam library location that path is missing; only
such missing paths are re-pointed.
"""
import os
import re

import bpy
from bpy.app.handlers import persistent

_MARKER = ("datafiles", "assets")
_VERSION_DIR = re.compile(r"^\d+\.\d+$")


def _bundled_tail(path):
    """Return the part after <X.Y>/datafiles/assets/, or None.

    Requiring the Blender version directory keeps unrelated user folders
    that happen to be called datafiles/assets from being remapped.
    """
    parts = os.path.normpath(path).replace("\\", "/").split("/")
    for i in range(len(parts) - 1, 1, -1):
        if (parts[i - 1], parts[i]) == _MARKER and _VERSION_DIR.match(parts[i - 2]):
            return parts[i + 1:] or None
    return None


@persistent
def remap_bundled_asset_libraries(_dummy=None):
    local_root = bpy.utils.system_resource("DATAFILES", path="assets")
    if not local_root:
        return
    for lib in bpy.data.libraries:
        if lib.packed_file is not None:
            continue
        current = os.path.normpath(bpy.path.abspath(lib.filepath))
        # A link that still resolves (e.g. to another Blender version kept
        # side by side in the same Steam folder) is left alone: only missing
        # paths are fixed, so a datablock renamed between versions can't
        # go missing because of the remap.
        if os.path.exists(current):
            continue
        tail = _bundled_tail(current)
        if tail is None:
            continue
        target = os.path.normpath(os.path.join(local_root, *tail))
        if not os.path.exists(target):
            continue
        old = lib.filepath
        print(f"remap_bundled_assets: {current} -> {target}")
        try:
            lib.filepath = target
            lib.reload()
        except Exception as e:
            # Keep going with the other libraries.
            print(f"remap_bundled_assets: failed to remap {lib.name}: {e}")
            try:
                lib.filepath = old
            except Exception:
                pass


def _remove_handlers():
    """Remove every copy of remap_bundled_asset_libraries from load_post, matched by name and source
    file rather than identity: loading this repo's startup package twice
    (e.g. a CLI run with the real startup copy already registered) executes
    this module twice, giving distinct function objects."""
    for h in list(bpy.app.handlers.load_post):
        code = getattr(h, "__code__", None)
        if (getattr(h, "__name__", None) == "remap_bundled_asset_libraries" and code is not None
                and os.path.realpath(code.co_filename) == os.path.realpath(__file__)):
            bpy.app.handlers.load_post.remove(h)


def register():
    _remove_handlers()
    bpy.app.handlers.load_post.append(remap_bundled_asset_libraries)


def unregister():
    _remove_handlers()
