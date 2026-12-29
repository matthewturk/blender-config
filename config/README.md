# Config

This directory holds the config-sync system: `chezmoi_sync.py` (the implementation, real and
live - this is what actually runs) and three **non-live reference copies** documenting the
schema it reads: `config.json.tmpl`, `example.config.json`, and
`run_onchange_after_configure-blender-paths.sh.tmpl`.

This is a config-management concern, not a Blender feature or plugin - it's kept separate
from `scripts/startup/`, which holds the Blender-side pieces (the bundled-asset remap
handler, shared helpers, and the script folders the Script Runner extension loads; the GIS
tools now live in the AVL GeoViz extension and the script runner in its own extension). `scripts/startup/_chezmoi_sync_shim.py` is the only link between the
two: a thin re-export so Blender's real startup-scan (which only looks inside
`scripts/startup/`) still finds a registration entry point, while the real logic lives here.

## IMPORTANT: the *.tmpl files here are reference copies, not the live ones

Confirmed by direct comparison (2026-09): chezmoi does NOT read `config.json.tmpl` or
`run_onchange_after_configure-blender-paths.sh.tmpl` from this repo at all. The versions that
actually run live in chezmoi's own *source* directory (`chezmoi source-path`, typically
`~/.local/share/chezmoi/`) as an entirely separate set of files:

- Real, live template: `~/.local/share/chezmoi/dot_config/blender/config.json.tmpl`
- Real, live hook: `~/.local/share/chezmoi/run_onchange_after_configure-blender-paths.sh.tmpl`

This repo is itself pulled into place by chezmoi as a `git-repo` external (see
`.chezmoiexternal.toml` in that source directory) - it's the *destination* of that external,
not the *source* of anything chezmoi templates. (2026-12-29: `config.json.tmpl` was re-copied
verbatim from the live one, and the hook's logic matched apart from its header comment.) The two `.tmpl` files here have previously been
found to have DRIFTED from the real ones (different templating logic entirely, not just a
formatting difference) - don't trust them as ground truth for what a given machine will
actually get, and don't expect editing them here to change any real machine's behavior.
They're kept only because a couple of this repo's own Python files cite them by name as
documentation (see `_chezmoi_sync_shim.py`, `cli/_startup_loader.py`) - if you change the
real chezmoi-managed versions, update these to match by hand; there is no automation keeping
them in sync.

## How the rendered config actually reaches Blender (the real path)

1. The REAL `config.json.tmpl` (in chezmoi's source directory, not here) is chezmoi's source
   template - per-host values (device type, interface scale, asset library path, ...) are
   filled in via chezmoi's templating when you run `chezmoi apply` on a given machine.
2. Chezmoi renders it out to `~/.config/blender/config.json` - **outside this repo entirely**,
   a sibling of wherever this repo itself is checked out. `chezmoi_sync.py` only ever reads
   that rendered file, never any `.tmpl` file directly (from this repo or chezmoi's source).
3. `chezmoi_sync.py`'s `load_and_sync_chezmoi()` (registered on Blender's `load_post` handler)
   reads that file and applies each section to `bpy.context.preferences`.
4. Everything fails soft: a missing `config.json` prints an informational message and does
   nothing (not an error - a machine with no chezmoi setup at all works fine, just without
   any preference sync); an invalid value in one section (an unrecognized device type, a
   missing theme preset, a malformed asset-library entry) prints a warning and skips just
   that section, without blocking the rest of the file from applying. A missing `uv` only
   skips the venv check (warned once); the venv is still attached and every other section is
   still applied. `uv sync --check` runs once per session (60 s timeout), and at most one
   background `uv sync` runs at a time.
5. Preferences are saved to disk (`save_userpref`) only in normal interactive sessions. In
   `--background` or `--factory-startup` runs the settings are applied in memory but never
   saved, so CLI and test runs can't overwrite your real `userpref.blend`.

`example.config.json` (here, genuinely just a reference file - there's no separate "real"
copy of this one anywhere) is a plain JSON copy of the same shape, with no chezmoi template
syntax - useful for seeing what a fully-rendered config actually looks like, or as a starting
point on a machine that isn't using chezmoi at all (just copy it to
`~/.config/blender/config.json` and edit the values directly).

## Schema

Every top-level key is optional - omit anything you don't want managed.

| Key | Applies to | Notes |
|---|---|---|
| `interface_scale` | `preferences.view.ui_scale` | Applied separately from the rest of `view` below. |
| `render_device_type` | `preferences.addons['cycles'].preferences.compute_device_type` | One of Blender's real enum values: `NONE`, `CUDA`, `OPTIX`, `HIP`, `METAL`, `ONEAPI` - **all caps**, no mixed-case variants. Not pre-validated (the enum is dynamic and reads as empty in background sessions); the value is assigned directly and Blender's own error, which lists the valid values for this machine, is printed as a warning and the key skipped (doesn't block anything else). |
| `theme` | `preferences.themes` | A bundled or user interface theme preset, matched by display name (e.g. `"Blender Dark"`, `"Gruvbox Dark"`) against every `*.xml` under `bpy.utils.preset_paths("interface_theme")`, via `bpy.path.display_name()` on each filename. Theme extensions (e.g. `gruvbox_dark` from extensions.blender.org, listed under `extensions`) are found in their extension folders too; after one is first installed, the theme is applied again. Missing preset warns and skips. See `themes/README.md` for checking a bare theme `.xml` (no `blender_manifest.toml`, so it can never be a real Extensions-platform package) into this repo so it's available on every machine without a manual install step. |
| `input` | `preferences.inputs` | e.g. `select_mouse`, `view_rotate_method`, `use_zoom_to_mouse`. NDOF/3D-mouse settings (`ndof_sensitivity`, `ndof_deadzone`, every other `ndof_*` property) live on this same object and work exactly the same way - see "NDOF/3D-mouse settings" below before copying property names from anywhere other than your own Blender. |
| `filepaths` | `preferences.filepaths` | Direct passthrough - e.g. `font_directory` (verified: "the default directory to search for loading fonts", i.e. where the Open Font file browser starts). For fonts you want always available without a manual per-machine install step: have chezmoi download them (its own `.chezmoiexternal.toml` file/archive externals - not something this repo's own `config/` module touches, same as `config.json.tmpl` itself per the note above) into one stable directory, then point `font_directory` at it here. No Blender-side "install" concept exists for fonts at all - confirmed `bpy.utils.user_resource('FONTS', ...)` isn't even a valid resource type; a font is just referenced by plain path wherever it lives. `preferences.view.font_path_ui`/`font_path_ui_mono` (Blender's own interface/monospace font, under the `view` key below) work the same way. |
| `view` | `preferences.view` | e.g. `show_developer_ui`, `show_tooltips_python`. |
| `edit` | `preferences.edit` | e.g. `undo_steps`, `undo_memory_limit`. |
| `system` | `preferences.system` | e.g. `memory_cache_limit`, `gpu_backend` (`"OPENGL"`/`"VULKAN"`/`"METAL"` on macOS - requires an app restart). |
| `experimental` | `preferences.experimental` | Direct passthrough of feature-flag booleans. |
| `external_tools` | `preferences.filepaths.*` | Convenience aliases: `text_editor`, `image_editor`, `animation_player`. |
| `addon_preferences` | per-add-on preferences | Keyed by add-on module/key. |
| `asset_libraries` | `preferences.filepaths.asset_libraries` | List of `{"name": ..., "path": ..., "import_method": "LINK"\|"APPEND"\|"APPEND_REUSE"}` (the last is optional). Existing libraries are updated in place by name; new ones are added. |
| `polars_runtime` | `sys.path` at startup | Empty or absent does nothing (the default). `"compat"` on machines whose CPU lacks AVX2/FMA/BMI2 (polars otherwise crashes Blender). At startup, before add-ons load, the `polars-runtime-compat` matching the polars an extension bundled (e.g. CSV Importer's, in `extensions/.local`) is installed with uv into `<Blender user dir>/polars_compat/<version>/` and put on `sys.path`; polars prefers it automatically. It lives outside `extensions/.local` because Blender deletes anything there that no extension bundled. A new polars version is picked up on the next start. |
| `extension_repositories` | `preferences.extensions.repos` | List of remote extension repository URLs, or `{"name": ..., "url": ...}` objects, e.g. `"https://matthewturk.github.io/avl-blender-extensions/index.json"`. Each URL not already configured is added (with Check for Updates on Startup on); the name defaults to the URL's last folder. Existing repositories are left as they are. |
| `extensions` | installed/enabled add-ons | List of extension/add-on package IDs, theme extensions included (e.g. `"blender_id"`, a classic add-on module name, or a Blender 4.2+ extension package ID - both are treated as equivalent). Anything listed that's installed-but-disabled gets enabled; anything not installed at all is downloaded from the first enabled remote repository that lists it (extensions.blender.org or one from `extension_repositories`), which needs Allow Online Access on. `scripts/startup/get_extension_keys.py` is a small helper that harvests the currently-enabled extension keys from a running Blender session into exactly this list's format, via the clipboard - handy for populating this key from a machine that's already set up the way you want. |

`interface_scale`/`render_device_type`/`theme` are flat top-level keys (not nested); every
other row above is a nested object.

No key needed: when the Script Runner extension is enabled, sync adds this repo's
`scripts/startup/user_scripts` (Scripts) and `scripts/startup/node_scripts` (Node Scripts) to
its folder list if they're missing, since that list starts empty on every fresh install.
Folders you add by hand are left alone.

## NDOF/3D-mouse settings

`_apply_property_map()` (what `chezmoi_sync.py` uses for `input`, among other sections) is a
fully generic `setattr` passthrough - it applies whatever keys you put under `input` directly
onto `preferences.inputs`, with no curated allow-list. Since every NDOF/3D-mouse setting
(`ndof_sensitivity`, `ndof_deadzone`, `ndof_lock_horizon`, `ndof_fly_helicopter`, ...) also
lives on `preferences.inputs`, they already work under `input` with no code changes needed -
this was true before anyone had asked for it, it just wasn't documented.

The exact property names aren't given here as a fixed list: this repo's own headless `bpy`
(used to verify everything else in this file) was built **without** NDOF support compiled in
(`bpy.app.build_options.input_ndof` is `False` in it) - checked directly, not assumed - so
there was no way to confirm spellings against it the way every other row above was confirmed.
Rather than copy names from memory into a config file whose whole point is being a trustworthy
example, generate the real list directly from a Blender that actually has NDOF support (your
own machine, with a 3D mouse driver installed) - Scripting tab, or the Python console:

```python
import json
inputs = bpy.context.preferences.inputs
ndof = {p.identifier: getattr(inputs, p.identifier)
        for p in inputs.bl_rna.properties if p.identifier.startswith("ndof_")}
print(json.dumps(ndof, indent=2))
```

That prints every `ndof_*` property this Blender build actually has, with your current
values - trim it to whichever ones you actually want managed and paste the result straight
into `config.json`'s `input` section.

## Known gaps (as of 2026-12)

- No config key currently maps onto Cycles render *engine* settings beyond the device type
  (samples, denoising, etc.) - only what's listed above is implemented.

## Fixed 2026-09-18: `theme` never actually matched anything

`_apply_theme_preset()` used to build `<name>.lower().replace(" ", "_") + ".py"` and look
for that exact file. Verified directly against a real Blender install: every interface
theme preset that exists - the two bundled with the application itself
(`Blender_Dark.xml`, `Blender_Light.xml`) and a real theme installed from a downloaded
extension (`Gruvbox_Dark.xml`) - is `.xml`, never `.py` (`USERPREF_MT_interface_theme_presets`
declares `preset_type = 'XML'` in Blender's own source), and keeps its original case
(`Blender_Dark.xml`, not `blender_dark.xml`). Both of those made the old lookup fail
every time, on every machine, silently (`os.path.exists()` on the constructed filename
was always `False`, so it fell straight through to "Theme preset not found" - the kind of
failure this sync system's own "fails soft" design specifically doesn't surface as an
error). Fixed to match via `bpy.path.display_name()` on every real `.xml` file found,
case-insensitively - Blender's own filename<->display-name convention, not a hand-rolled
guess at it.
