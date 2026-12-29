# Running this repo fully headless (no Blender GUI, no real Blender install)

`bpy` (the standalone PyPI build of Blender) is a real dependency of this repo's
`pyproject.toml` - added and verified in place, not a separate project. This document is the
"zero to full" story: what actually works, what had to be fixed to get there, and the real
limitations to keep in mind.

## Quick start

```bash
cd ~/.config/blender/blender-config   # or wherever you've cloned this repo
uv sync
uv run python cli/geojson_export.py
```

That's it - `uv sync` installs `bpy` alongside every other dependency this repo already
uses (`databpy`, `nodebpy`, `geopandas`, `scipy`, `yt`, `rasterio`, `osmnx`, `cmyt`, ...), all
resolved together in one lockfile, no splitting into separate environments. The first run of
`geojson_export.py` with no config file yet will write you a template and tell you to fill it
in - see `cli/geojson_export.py`'s own docstring for the config fields.

Any new `cli/` tool should follow the same two pieces: `cli/_startup_loader.py` (loads
`scripts/startup/` as a package named `blender_config_startup` and registers it, then loads
AVL GeoViz's `geo_coord` and `country_wireframes` modules - the GeoJSON importer lives in that
extension now - as a stub package `avl_geoviz_cli`, without running the extension's own
`__init__`; no real Blender launch needed) and a JSON config file in the current working directory instead of CLI
arguments (see `cli/geojson_export.py`'s docstring for why - `blender -P` doesn't pass
arguments through the way you'd expect).

## What had to be fixed to make this work

**`bmesh` isn't in the pip `bpy` wheel.** The installed package has one compiled extension
(`bpy/__init__.so`) plus Blender's pure-Python scripts, and there's no `bmesh` on PyPI. The
GIS modules that used it (`country_wireframes.py`, `flat_gis_importer.py`, `gpx_import.py`)
were changed to build primitives with `bpy.ops.mesh.primitive_*_add` and take the mesh, and
have since moved to the AVL GeoViz extension (`~/dev/blender-avl-geoviz`), which has no
`import bmesh`. Nothing in this repo imports `bmesh`. If you add a bmesh call, it will work in
real Blender but break under headless `bpy`; use the primitive-operator pattern or
`bpy.data.meshes.new()` + `from_pydata()` instead.

**`_startup_loader.py`'s "already loaded" check was silently broken.** It used to check
`hasattr(bpy.ops.object, "import_geojson_wireframes")` - but `bpy.ops.<category>` attribute
access is fully dynamic and returns a truthy-looking callable for *any* name, real or made
up (`hasattr(bpy.ops.object, "totally_made_up_xyz")` is also `True`). That meant the loader
always believed everything was already registered and never actually loaded anything. Fixed
to check `hasattr(bpy.types, "OBJECT_OT_import_geojson_wireframes")` instead - `bpy.types` is
the real registration target `bpy.utils.register_class` populates, so this actually reflects
whether the package has been loaded.

**A genuine `country_wireframes.py` bug (now in AVL GeoViz), found via real use (not headless-specific):**
`OverflowError` assigning a large GeoJSON integer property (US Census `ALAND`/`AWATER`, land/
water area in square meters, routinely exceeds 32-bit int range) as a Blender custom
property. Fixed with a range check that falls back to `str()` only for out-of-range ints. See
[[geojson-cli-export-2026-09]] memory for the full story - unrelated to bpy vs. real Blender,
would have hit either way.

## What's still a real limitation

**Version mismatch.** The pip `bpy` wheel tracks stable/LTS Blender releases (5.2.2 LTS as
of this investigation); your interactive Blender install can legitimately be a different
version (an alpha/dev build in particular, which will never have a matching pip wheel at
all). RNA properties, operator names, and enum values can differ between versions. Everything
in this document was verified against `bpy==5.2.2` specifically - if your real Blender is a
meaningfully different version and something breaks, that's the first thing to suspect.
`chezmoi_sync.py` assigns the Cycles device type directly rather than pre-checking the enum
(which reads as empty under headless `bpy`), and it never saves preferences in background or
`--factory-startup` sessions - most of the rest of this repo's operator/property surface hasn't been exhaustively
checked against 5.2.2 the way the GeoJSON import path has.

**Coverage under headless `bpy`.** `cli/geojson_export.py`'s path (GeoJSON import, custom
properties, UV-sphere marker creation, STL/Alembic/FBX/USD export, round-tripped back into
bpy) is verified. In this repo, every `user_scripts/` and `node_scripts/` file loads and
every node script builds with nodebpy 530.0.3 (checked 2026-12), as does
`node_group_scripts/great_circle.py`. The OSM, Blue Marble and constant-mass generator tools
are in AVL GeoViz now; its own `tests/run_smoke.sh` covers them.
