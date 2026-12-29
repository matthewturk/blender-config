import bpy
import addon_utils
import json
import os
import shutil
import site
import subprocess
import threading
import sys
from bpy.app.handlers import persistent

# Global tracking state for the background thread
UV_STATUS = "CHECKING"

# The uv environment is checked once per Blender session (the first file
# load), not on every load_post: `uv sync --check` is a blocking subprocess.
_UV_CHECKED = False
_UV_MISSING_WARNED = False
_UV_SYNC_THREAD = None
_UV_CHECK_TIMEOUT = 60  # seconds
_UV_SYNC_TIMEOUT = 1800  # seconds


def _save_userpref():
    """Save preferences to disk, except in background or --factory-startup
    sessions: those are throwaway (CLI runs, tests), and saving there would
    overwrite the user's real userpref.blend with a factory-based one. The
    settings are still applied in memory."""
    if bpy.app.background or bpy.app.factory_startup:
        print("[Chezmoi/Preferences] Background/factory-startup session: not saving preferences.")
        return
    bpy.ops.wm.save_userpref()


def draw_popup(self, context):
    global UV_STATUS
    layout = self.layout
    if UV_STATUS == "NEEDS_SYNC":
        layout.label(
            text="Blender environment is out of sync with uv.lock!", icon="ERROR"
        )
        layout.label(
            text="Running 'uv sync' automatically in the background...", icon="INFO"
        )
    elif UV_STATUS == "SYNC_COMPLETE":
        layout.label(text="Environment Sync Completed Successfully!", icon="CHECKMARK")
    elif UV_STATUS == "ERROR":
        layout.label(
            text="Background uv sync failed. Check system console.", icon="CANCEL"
        )


def safe_ui_refresh():
    """This callback runs safely on Blender's main thread to refresh the UI."""
    # Tag all visible areas to redraw themselves cleanly
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            area.tag_redraw()
    return None  # Returning None tells Blender to run the timer exactly once and stop


def run_background_sync(uv_bin, project_dir):
    """Worker thread body. It only sets UV_STATUS: it must not touch bpy
    (timers.register included), which isn't thread-safe. _poll_uv_sync, a
    timer registered from the main thread, notices when it finishes."""
    global UV_STATUS
    try:
        # Executes 'uv sync' natively using the workspace files in project_dir
        subprocess.run(
            [uv_bin, "sync"], cwd=project_dir, check=True, timeout=_UV_SYNC_TIMEOUT
        )
        UV_STATUS = "SYNC_COMPLETE"
        print("[Chezmoi/uv] Background sync completed successfully.")
    except Exception as e:
        UV_STATUS = "ERROR"
        print(f"[Chezmoi/uv Error] Background uv sync failed: {e}")


def _poll_uv_sync():
    """Main-thread timer: redraw once the background uv sync has finished."""
    if _UV_SYNC_THREAD is not None and _UV_SYNC_THREAD.is_alive():
        return 1.0
    if not bpy.app.background:
        safe_ui_refresh()
    return None


def _attach_venv(project_dir):
    """Put the repo venv's site-packages first on sys.path (needs no uv)."""
    # Dynamically attach venv path matching active Python major.minor version.
    # Inserted at index 0, not appended: a real, confirmed conflict exists
    # between this venv's own polars[rtcompat]/databpy and older copies of both that the "CSV
    # Importer" extension bundles into Blender's own shared
    # extensions/.local/.../site-packages pool and puts on sys.path too -
    # appending left it to load order, nondeterministically, which one won.
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    uv_venv = os.path.join(
        project_dir, ".venv", "lib", f"python{py_version}", "site-packages"
    )
    if os.path.exists(uv_venv) and sys.path[:1] != [uv_venv]:
        if uv_venv in sys.path:
            sys.path.remove(uv_venv)
        sys.path.insert(0, uv_venv)
        print(
            f"[Chezmoi/uv] Dynamically attached venv environment for Python "
            f"{py_version} (priority): {uv_venv}"
        )
    # A bare sys.path entry skips .pth processing, which is how uv editable
    # installs (__editable__.*.pth finder hooks) get onto the import path.
    # addsitedir() runs them without re-appending the already-present dir, and
    # is idempotent - kept outside the guard above because this dir may
    # already have been put first by an earlier call.
    if os.path.exists(uv_venv):
        site.addsitedir(uv_venv)


def _check_uv_environment(project_dir):
    """Once per session: compare the venv with uv.lock and, if it's out of
    date, start a single background `uv sync`. A missing uv is warned about
    once and skips only this step."""
    global UV_STATUS, _UV_CHECKED, _UV_MISSING_WARNED, _UV_SYNC_THREAD
    if _UV_CHECKED:
        return
    if _UV_SYNC_THREAD is not None and _UV_SYNC_THREAD.is_alive():
        return

    uv_bin = _find_uv()
    if not uv_bin:
        if not _UV_MISSING_WARNED:
            print(
                "[Chezmoi/uv Error] Could not find 'uv' in system PATH or common "
                "local fallback; skipping the environment check. The rest of the "
                "config is still applied."
            )
            _UV_MISSING_WARNED = True
        return

    _UV_CHECKED = True
    try:
        check = subprocess.run(
            [uv_bin, "sync", "--check"], cwd=project_dir, capture_output=True,
            timeout=_UV_CHECK_TIMEOUT,
        )

        if check.returncode != 0:
            UV_STATUS = "NEEDS_SYNC"

            # Display a quick non-blocking native alert popup box
            if not bpy.app.background:
                bpy.context.window_manager.popup_menu(
                    draw_popup, title="Environment Sync", icon="URL"
                )

            # Spin up background process so the viewport doesn't freeze
            _UV_SYNC_THREAD = threading.Thread(
                target=run_background_sync, args=(uv_bin, project_dir), daemon=True
            )
            _UV_SYNC_THREAD.start()
            bpy.app.timers.register(_poll_uv_sync, first_interval=1.0)
        else:
            UV_STATUS = "OK"
            print("[Chezmoi/uv] Local packages match lockfile definitions perfectly.")

    except subprocess.TimeoutExpired:
        print(
            f"[Chezmoi/uv Error] 'uv sync --check' took over {_UV_CHECK_TIMEOUT}s; "
            "skipped for this session."
        )
    except Exception as e:
        print(
            f"[Chezmoi/uv Error] Failed during dependency environment verification: {e}"
        )


def _module_matches_package(module_name, pkg_id):
    """Accept classic add-ons (node_wrangler) and extension modules (bl_ext.<repo>.<pkg>)."""
    return module_name == pkg_id or module_name.endswith(f".{pkg_id}")


def _extension_installed(pkg_id):
    """Whether pkg_id is installed in any enabled extension repository.
    Theme extensions never appear among add-ons, so this checks for the
    package's folder (<repo dir>/<pkg_id>) instead."""
    return any(
        repo.enabled and os.path.isdir(os.path.join(repo.directory, pkg_id))
        for repo in bpy.context.preferences.extensions.repos
    )


def _ensure_script_runner_folders(project_dir):
    """Point the Script Runner extension at this repo's user_scripts/ and
    node_scripts/, adding whichever entry is missing from its folder list
    (which starts empty on every fresh install)."""
    module = next(
        (name for name in bpy.context.preferences.addons.keys()
         if _module_matches_package(name, "script_runner")),
        None,
    )
    if module is None:
        return
    folders = bpy.context.preferences.addons[module].preferences.folders
    startup_dir = os.path.join(project_dir, "scripts", "startup")
    added = False
    for subdir, kind in (("user_scripts", "SCRIPTS"), ("node_scripts", "NODES")):
        path = os.path.join(startup_dir, subdir)
        if not os.path.isdir(path):
            continue
        if any(
            entry.kind == kind and entry.path
            and os.path.realpath(bpy.path.abspath(entry.path)) == os.path.realpath(path)
            for entry in folders
        ):
            continue
        entry = folders.add()
        entry.path = path
        entry.kind = kind
        added = True
        print(f"[Chezmoi/Extensions] Added Script Runner folder ({kind}): {path}")
    if added:
        _save_userpref()


def _ensure_extension_repos(entries):
    """Add each remote extension repository that isn't configured yet, matched
    by URL. Entries are URLs or {"name": ..., "url": ...}; without a name, the
    URL's last folder is used (.../avl-blender-extensions/index.json ->
    avl-blender-extensions)."""
    repos = bpy.context.preferences.extensions.repos
    added = False
    for entry in entries:
        if isinstance(entry, str):
            entry = {"url": entry}
        url = entry.get("url")
        if not url:
            print(f"[Chezmoi/Extensions Warning] Repository entry without a url: {entry}")
            continue
        if any(repo.remote_url == url for repo in repos):
            continue
        name = entry.get("name") or url.rstrip("/").rsplit("/", 2)[-2]
        try:
            bpy.ops.preferences.extension_repo_add(
                name=name, remote_url=url, use_sync_on_startup=True, type="REMOTE"
            )
            added = True
            print(f"[Chezmoi/Extensions] Added extension repository: {name} -> {url}")
        except Exception as e:
            print(f"[Chezmoi/Extensions Error] Failed to add repository {url}: {e}")
    if added:
        _save_userpref()


def _remote_repo_index_for(pkg_id):
    """Index of the first enabled remote repository whose synced listing
    (<repo dir>/.blender_ext/index.json, written by repo_sync) has pkg_id."""
    for index, repo in enumerate(bpy.context.preferences.extensions.repos):
        if not (repo.enabled and repo.use_remote_url):
            continue
        listing = os.path.join(repo.directory, ".blender_ext", "index.json")
        try:
            with open(listing) as f:
                packages = json.load(f).get("data", [])
        except (OSError, ValueError):
            continue
        if any(pkg.get("id") == pkg_id for pkg in packages):
            return index
    return None


def _apply_property_map(target, values, label):
    """Apply a dict of properties onto a Blender RNA object defensively."""
    if not isinstance(values, dict):
        print(f"[Chezmoi/Preferences Warning] {label} must be an object/dict.")
        return 0

    applied = 0
    for key, value in values.items():
        if not hasattr(target, key):
            print(f"[Chezmoi/Preferences Warning] Unknown property '{key}' in {label}.")
            continue
        try:
            setattr(target, key, value)
            applied += 1
        except Exception as e:
            print(f"[Chezmoi/Preferences Warning] Failed to set {label}.{key}: {e}")
    return applied


def _apply_render_device_type(cprefs, device_type):
    """Validate and apply the Cycles compute device type defensively.

    Does NOT pre-check the value against cprefs.bl_rna.properties[
    "compute_device_type"].enum_items - that's a static/class-level RNA
    introspection path, and compute_device_type is a DYNAMIC enum (its
    valid values are computed by a callback based on which compute
    backends - CUDA/OPTIX/HIP/etc. - are actually detected). Confirmed
    directly: that introspection path returns an EMPTY list in a
    background/headless Blender session (both under the standalone pip
    `bpy` package and under a real Blender install's `--background` mode
    - this isn't a pip-bpy-specific quirk, it's a background-mode-specific
    one), even with real GPUs present and even after calling
    cprefs.get_devices() first - while actually ASSIGNING a real value
    like "OPTIX" directly to cprefs.compute_device_type works completely
    correctly in that same session (it evaluates the real dynamic
    callback, not the static introspection path). Pre-validating against
    that empty list was a false negative: it rejected genuinely valid
    values as "invalid" purely because the validation method itself
    doesn't work in headless mode, not because the value was wrong -
    this is exactly why "OPTIX" (this repo's own real config value) kept
    getting reported as invalid with "(expected one of [])" in headless/
    background runs.

    Fixed 2026-09 by just trying the real assignment and catching
    whatever Blender's own runtime validation raises - that path DOES
    correctly evaluate the dynamic callback in every mode (interactive
    and headless alike), and its own exception message already reports
    the real valid-values list for whatever backends are actually
    available on this machine.
    """
    if not isinstance(device_type, str):
        print(
            f"[Chezmoi/Preferences Warning] render_device_type must be a string, got: {device_type!r}; skipping."
        )
        return

    normalized = device_type.strip().upper()

    try:
        cprefs.compute_device_type = normalized
        if normalized != "NONE":
            cprefs.get_devices()
            for device in cprefs.devices:
                device.use = True
        print(f"[Chezmoi/Preferences] Applied render device type: {normalized}")
    except TypeError as e:
        # Blender's own enum-assignment error already reports the real,
        # dynamically-evaluated valid-values list for this machine.
        print(
            f"[Chezmoi/Preferences Warning] Invalid render_device_type "
            f"'{device_type}': {e}; skipping."
        )
    except Exception as e:
        print(
            f"[Chezmoi/Preferences Warning] Failed to set render_device_type '{normalized}': {e}"
        )


def _apply_theme_preset(theme_name):
    """Apply a bundled or user interface theme preset by its display name -
    the same name Preferences > Themes > Presets shows in its dropdown,
    e.g. "Blender Dark" or "Gruvbox Dark".

    Matches by computing bpy.path.display_name() on every *.xml file found
    across bpy.utils.preset_paths("interface_theme") and comparing
    case-insensitively. Both of those choices were verified necessary, not
    stylistic - this function's previous version built
    `<name>.lower().replace(" ", "_") + ".py"` and could never match
    anything, on any machine, ever:

    - Every interface theme preset Blender ships or accepts turned out to
      be .xml, never .py - checked directly: the two themes bundled with
      the application itself (Blender_Dark.xml, Blender_Light.xml) and a
      real theme installed from a downloaded extension
      (Gruvbox_Dark.xml). USERPREF_MT_interface_theme_presets (the exact
      menu this function drives via execute_preset) declares
      `preset_type = 'XML'` in Blender's own source - there was never a
      .py variant to find.
    - Real preset filenames keep their original case
      (Blender_Dark.xml, not blender_dark.xml) - the old `.lower()` call
      on the CONSTRUCTED filename would have kept missing even a
      correctly-.xml-suffixed guess. bpy.path.display_name() is Blender's
      own filename<->display-name convention (verified:
      display_name("Blender_Dark.xml") == "Blender Dark"), so matching
      through it rather than re-deriving a filename by hand can't drift
      from whatever convention Blender itself actually uses.
    """
    if not theme_name:
        return
    theme_name_lower = theme_name.strip().lower()
    # Theme extensions keep their .xml in <repo dir>/<package id>/, which
    # preset_paths() doesn't include.
    theme_dirs = list(bpy.utils.preset_paths("interface_theme"))
    for repo in bpy.context.preferences.extensions.repos:
        if repo.enabled and os.path.isdir(repo.directory):
            theme_dirs += sorted(
                entry.path for entry in os.scandir(repo.directory)
                if entry.is_dir() and not entry.name.startswith(".")
            )
    for preset_dir in theme_dirs:
        try:
            filenames = sorted(os.listdir(preset_dir))
        except OSError:
            continue
        for filename in filenames:
            if not filename.lower().endswith(".xml"):
                continue
            if bpy.path.display_name(filename).lower() != theme_name_lower:
                continue
            filepath = os.path.join(preset_dir, filename)
            try:
                bpy.ops.script.execute_preset(
                    filepath=filepath,
                    menu_idname="USERPREF_MT_interface_theme_presets",
                )
                print(f"[Chezmoi/Preferences] Applied theme preset: {theme_name}")
            except Exception as e:
                print(f"[Chezmoi/Preferences Error] Failed to apply theme '{theme_name}': {e}")
            return
    print(f"[Chezmoi/Preferences Warning] Theme preset not found: {theme_name}")


def _sync_repo_theme_presets(project_dir):
    """Copy every *.xml theme preset checked into config/themes/ (this
    repo's own git-tracked copies) into this machine's real interface
    theme presets directory, so a bare theme .xml - one with no
    blender_manifest.toml, and therefore one that can NEVER become a real
    Extensions-platform package with its own ID (Blender's own
    "Install Theme..." button does exactly this same copy, into this same
    folder - a raw file drop is the entire mechanism, no ID involved
    either way) - only needs to be placed here once, in git, rather than
    re-installed by hand on every machine.

    Runs unconditionally, not gated on config.json existing or a "theme"
    key being set: keeping this folder's checked-in themes present and
    current is independent of which theme happens to be ACTIVE this
    session - a theme picked by hand afterward in Preferences should
    still find the git-tracked variant already sitting there.

    Only copies when the destination is missing or its bytes differ from
    the checked-in version, so this doesn't touch the presets directory
    (or print anything) on every single Blender launch once already in
    sync.
    """
    themes_dir = os.path.join(project_dir, "config", "themes")
    if not os.path.isdir(themes_dir):
        return

    dest_dir = bpy.utils.user_resource(
        "SCRIPTS", path=os.path.join("presets", "interface_theme"), create=True
    )
    if not dest_dir:
        print(
            "[Chezmoi/Preferences Warning] Could not resolve the user "
            "interface_theme presets directory - skipping config/themes/ sync"
        )
        return

    for filename in sorted(os.listdir(themes_dir)):
        if not filename.lower().endswith(".xml"):
            continue
        src = os.path.join(themes_dir, filename)
        dst = os.path.join(dest_dir, filename)
        try:
            with open(src, "rb") as f:
                src_bytes = f.read()
            if os.path.exists(dst):
                with open(dst, "rb") as f:
                    if f.read() == src_bytes:
                        continue
            shutil.copyfile(src, dst)
            print(f"[Chezmoi/Preferences] Synced theme preset from repo: {filename}")
        except OSError as e:
            print(
                f"[Chezmoi/Preferences Warning] Failed to sync theme "
                f"preset '{filename}': {e}"
            )


def _resolve_addon_module(addons_by_name, addon_key):
    """Resolve configured add-on key to an enabled add-on module name."""
    if addon_key in addons_by_name:
        return addon_key
    return next(
        (name for name in addons_by_name if _module_matches_package(name, addon_key)),
        None,
    )


@persistent
def load_and_sync_chezmoi(dummy=None):
    global UV_STATUS
    config = {}
    prefs = bpy.context.preferences

    # project_dir resolved relative to this file's own location (config/
    # chezmoi_sync.py -> repo root is one level up) rather than a
    # hardcoded absolute path, so this repo can live anywhere.
    # realpath, not plain __file__: this module is only ever actually
    # loaded via scripts/startup/_chezmoi_sync_shim.py, whose own fix
    # (2026-09-18) already passes a resolved, non-symlinked path into
    # spec_from_file_location() here - so __file__ should already be real
    # by the time this line runs. realpath() is applied anyway, defensively,
    # in case this module is ever loaded some other way in the future.
    # config_path is intentionally NOT relative to the repo - the actual
    # rendered preferences file lives outside it entirely, at a fixed
    # location under the user's Blender config dir (chezmoi renders
    # config/config.json.tmpl to there, it's never read from inside this
    # repo directly).
    project_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
    config_path = os.path.expanduser("~/.config/blender/config.json")

    # Runs before, and independently of, config.json below - see
    # _sync_repo_theme_presets's own docstring for why this isn't gated on
    # a "theme" key being set.
    _sync_repo_theme_presets(project_dir)

    # -------------------------------------------------------------------------
    # PART 1: Apply Plain-Text Preferences (UI Scale, Render Devices)
    # -------------------------------------------------------------------------
    if os.path.exists(config_path):
        try:
            with open(config_path, "r") as f:
                config = json.load(f)

            # 1. Set Interface Scale
            if "interface_scale" in config:
                prefs.view.ui_scale = config["interface_scale"]

            # 2. Configure Compute/Render Devices (Cycles)
            if "render_device_type" in config and "cycles" in prefs.addons:
                cprefs = prefs.addons["cycles"].preferences
                _apply_render_device_type(cprefs, config["render_device_type"])

            # 3. Apply Interface Theme Preset
            if "theme" in config:
                _apply_theme_preset(config["theme"])

            print("[Chezmoi/Preferences] Applied hardware configurations successfully.")
        except Exception as e:
            print(f"[Chezmoi/Preferences Error] Failed to parse config.json: {e}")
    else:
        print(f"[Chezmoi/Preferences] No config.json found at {config_path}")

    # -------------------------------------------------------------------------
    # PART 2: Attach the repo venv, then (once per session) verify it via uv
    # -------------------------------------------------------------------------
    _attach_venv(project_dir)
    _check_uv_environment(project_dir)

    # 3.1 Configure Input, Navigation, and External Tools preferences
    if "input" in config:
        applied = _apply_property_map(prefs.inputs, config["input"], "input")
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} input preference(s).")

    if "filepaths" in config:
        applied = _apply_property_map(prefs.filepaths, config["filepaths"], "filepaths")
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} filepath preference(s).")

    if "view" in config:
        applied = _apply_property_map(prefs.view, config["view"], "view")
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} view preference(s).")

    if "edit" in config:
        applied = _apply_property_map(prefs.edit, config["edit"], "edit")
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} edit preference(s).")

    if "system" in config:
        applied = _apply_property_map(prefs.system, config["system"], "system")
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} system preference(s).")

    if "experimental" in config:
        applied = _apply_property_map(
            prefs.experimental, config["experimental"], "experimental"
        )
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} experimental preference(s).")

    if "external_tools" in config and isinstance(config["external_tools"], dict):
        external_tools = config["external_tools"]
        mapped = {
            "text_editor": "text_editor",
            "image_editor": "image_editor",
            "animation_player": "animation_player",
        }
        applied = 0
        for config_key, blender_key in mapped.items():
            if config_key not in external_tools:
                continue
            tool_path = os.path.expanduser(str(external_tools[config_key]))
            if hasattr(prefs.filepaths, blender_key):
                setattr(prefs.filepaths, blender_key, tool_path)
                applied += 1
            else:
                print(
                    f"[Chezmoi/Preferences Warning] External tool setting unsupported: {blender_key}"
                )
        if applied:
            print(f"[Chezmoi/Preferences] Applied {applied} external tool path(s).")

    # 3.2 Configure enabled add-on preferences
    if "addon_preferences" in config:
        addon_prefs_cfg = config["addon_preferences"]
        if isinstance(addon_prefs_cfg, dict):
            addons_by_name = prefs.addons
            total_applied = 0
            for addon_key, values in addon_prefs_cfg.items():
                module_name = _resolve_addon_module(addons_by_name, addon_key)
                if not module_name:
                    print(
                        f"[Chezmoi/Preferences Warning] Add-on '{addon_key}' is not enabled; cannot apply preferences."
                    )
                    continue

                addon_entry = addons_by_name.get(module_name)
                addon_prefs = getattr(addon_entry, "preferences", None)
                if addon_prefs is None:
                    print(
                        f"[Chezmoi/Preferences Warning] Add-on '{module_name}' has no configurable preferences."
                    )
                    continue

                applied = _apply_property_map(
                    addon_prefs,
                    values,
                    f"addon_preferences.{module_name}",
                )
                total_applied += applied

            if total_applied:
                print(
                    f"[Chezmoi/Preferences] Applied {total_applied} add-on preference value(s)."
                )
        else:
            print(
                "[Chezmoi/Preferences Warning] 'addon_preferences' must be an object/dict."
            )

    # 3.3 Configure Asset Libraries (Idempotent Guard with Path Updates)
    if "asset_libraries" in config:
        filepath_prefs = prefs.filepaths

        for index, lib_cfg in enumerate(config["asset_libraries"]):
            entry_label = (
                lib_cfg.get("name", f"#{index}")
                if isinstance(lib_cfg, dict)
                else f"#{index}"
            )
            try:
                target_name = lib_cfg["name"]
                target_path = os.path.expanduser(lib_cfg["path"])
                target_method = lib_cfg.get("import_method", "LINK").upper()

                if not os.path.exists(target_path):
                    print(
                        f"[Chezmoi/Preferences Warning] Skipping asset library '{target_name}'; path does not exist: {target_path}"
                    )
                    continue

                # Search for an existing library matching this exact name
                existing_lib = next(
                    (
                        lib
                        for lib in filepath_prefs.asset_libraries
                        if lib.name == target_name
                    ),
                    None,
                )

                if existing_lib:
                    # Name match found! Check if the path or method needs to be synchronized
                    updated = False

                    # Normalize paths to avoid false mismatches from trailing slashes
                    if os.path.normpath(existing_lib.path) != os.path.normpath(target_path):
                        existing_lib.path = target_path
                        updated = True
                        print(
                            f"[Chezmoi/Preferences] Remapped path for asset library '{target_name}' -> {target_path}"
                        )

                    if existing_lib.import_method != target_method:
                        if target_method in {"LINK", "APPEND", "APPEND_REUSE"}:
                            existing_lib.import_method = target_method
                            updated = True
                            print(
                                f"[Chezmoi/Preferences] Updated import method for '{target_name}' -> {target_method}"
                            )
                        else:
                            print(
                                f"[Chezmoi/Preferences Warning] Invalid import_method '{target_method}' for asset library '{target_name}'; skipping method update."
                            )

                    if not updated:
                        print(
                            f"[Chezmoi/Preferences] Asset library '{target_name}' is already up-to-date."
                        )
                    continue

                # If the name doesn't exist at all, check if the path is duplicated under a different name
                if any(
                    os.path.normpath(lib.path) == os.path.normpath(target_path)
                    for lib in filepath_prefs.asset_libraries
                ):
                    print(
                        f"[Chezmoi/Preferences Warning] Path '{target_path}' is already registered under a different library name. Skipping."
                    )
                    continue

                # Safe to add a brand new library entry
                try:
                    bpy.ops.preferences.asset_library_add(directory=target_path)
                    new_lib = filepath_prefs.asset_libraries[-1]
                    new_lib.name = target_name
                    if target_method in {"LINK", "APPEND", "APPEND_REUSE"}:
                        new_lib.import_method = target_method
                    print(
                        f"[Chezmoi/Preferences] Successfully attached asset library: {target_name} -> {target_path} ({target_method})"
                    )
                except Exception as e:
                    print(
                        f"[Chezmoi/Preferences Error] Failed to register asset library: {e}"
                    )
            except Exception as e:
                print(
                    f"[Chezmoi/Preferences Warning] Failed to process asset library entry '{entry_label}': {e}"
                )
                continue
    # -------------------------------------------------------------------------
    # PART 4: Automated Extension/Add-on Synchronization (Blender 4.2+)
    # -------------------------------------------------------------------------
    if config.get("extension_repositories"):
        _ensure_extension_repos(config["extension_repositories"])

    if "extensions" in config and config["extensions"]:
        enabled_addons = set(bpy.context.preferences.addons.keys())
        available_modules = {mod.__name__ for mod in addon_utils.modules()}
        missing_extensions = []

        for pkg_id in config["extensions"]:
            # Idempotent check: treat classic add-ons and extensions as equivalent package IDs.
            if any(_module_matches_package(name, pkg_id) for name in enabled_addons):
                continue

            # If present but disabled, enable instead of reinstalling.
            disabled_match = next(
                (
                    name
                    for name in available_modules
                    if _module_matches_package(name, pkg_id)
                ),
                None,
            )
            if disabled_match:
                try:
                    bpy.ops.preferences.addon_enable(module=disabled_match)
                    print(
                        f"[Chezmoi/Extensions] Enabled installed add-on/extension: {disabled_match}"
                    )
                    enabled_addons.add(disabled_match)
                    continue
                except Exception as e:
                    print(
                        f"[Chezmoi/Extensions Warning] Could not enable '{disabled_match}': {e}"
                    )

            # Truly missing package, queue for installation from extension repos.
            # Theme extensions aren't add-ons, so they only show up as a folder.
            if not disabled_match and not _extension_installed(pkg_id):
                missing_extensions.append(pkg_id)

        if missing_extensions and not bpy.app.online_access:
            print(
                f"[Chezmoi/Extensions Warning] Can't install {', '.join(missing_extensions)}: "
                "online access is off (Preferences > System > Network > Allow Online Access)."
            )
        elif missing_extensions:
            print(
                f"[Chezmoi/Extensions] Found {len(missing_extensions)} missing extensions. Synchronizing repositories..."
            )
            try:
                # 1. Force Blender to refresh its remote repository cache indices
                bpy.ops.extensions.repo_sync_all()

                # 2. Download each missing package from the first remote repository that lists it
                for pkg_id in missing_extensions:
                    repo_index = _remote_repo_index_for(pkg_id)
                    if repo_index is None:
                        print(
                            f"[Chezmoi/Extensions Warning] No enabled remote repository lists: {pkg_id}"
                        )
                        continue
                    repo = bpy.context.preferences.extensions.repos[repo_index]
                    print(
                        f"[Chezmoi/Extensions] Downloading and enabling extension: {pkg_id} (from {repo.name})"
                    )
                    try:
                        bpy.ops.extensions.package_install(
                            repo_directory=repo.directory,
                            repo_index=repo_index,
                            pkg_id=pkg_id,
                            enable_on_install=True,
                        )
                    except Exception as e:
                        print(
                            f"[Chezmoi/Extensions Error] Failed to install {pkg_id}: {e}"
                        )
                        continue

                    # Validate install/enable result to avoid silent repeated reinstall attempts.
                    available_modules = {mod.__name__ for mod in addon_utils.modules()}
                    enabled_addons = set(bpy.context.preferences.addons.keys())
                    if not _extension_installed(pkg_id) and not any(
                        _module_matches_package(name, pkg_id)
                        for name in available_modules | enabled_addons
                    ):
                        print(
                            f"[Chezmoi/Extensions Warning] Package was requested but still unavailable: {pkg_id}"
                        )

                # 3. The theme was applied before any theme extension was
                # installed, so apply it again in case it just arrived.
                if config.get("theme"):
                    _apply_theme_preset(config["theme"])

                # 4. Commit preferences changes to disk persistently
                _save_userpref()
                print("[Chezmoi/Extensions] All extensions synchronized successfully.")
            except Exception as e:
                print(f"[Chezmoi/Extensions Error] Network installation failed: {e}")
        else:
            print(
                "[Chezmoi/Extensions] All specified extensions are already installed and active."
            )

    _ensure_script_runner_folders(project_dir)


def _find_uv():
    # GUI Application Fallback (if Steam clears your shell variables)
    uv_bin = shutil.which("uv")
    fallback = os.path.expanduser("~/.local/bin/uv")
    if not uv_bin and os.path.exists(fallback):
        uv_bin = fallback
    return uv_bin


def _ensure_polars_compat_runtime():
    """For CPUs without AVX2 etc. ("polars_runtime": "compat" in config.json).

    Extensions such as CSV Importer bundle polars with its standard runtime
    into extensions/.local, and import it while add-ons register - before
    load_post attaches the repo venv. polars prefers _polars_runtime_compat
    whenever one of the same version is importable, but Blender deletes
    anything in .local that no extension bundled. So the matching
    polars-runtime-compat is kept in <Blender user dir>/polars_compat/<version>
    and put on sys.path here, at startup, before add-ons load. A new polars
    version (an extension update) installs a new one with uv.
    """
    config_path = os.path.expanduser("~/.config/blender/config.json")
    try:
        with open(config_path) as f:
            runtime = json.load(f).get("polars_runtime")
    except (OSError, ValueError):
        return
    if runtime != "compat":
        return

    import importlib.metadata

    # Blender adds this to sys.path only after startup scripts run, so the
    # polars version is read from it directly.
    wheels_dir = os.path.join(
        bpy.utils.user_resource("EXTENSIONS", path=".local"),
        "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "site-packages",
    )
    dist = next(importlib.metadata.distributions(name="polars", path=[wheels_dir]), None)
    if dist is None:
        return  # no extension bundles polars, so nothing to do
    version = dist.version

    target = os.path.join(bpy.utils.resource_path("USER"), "polars_compat", version)
    if not os.path.isdir(os.path.join(target, "_polars_runtime_compat")):
        uv_bin = _find_uv()
        if not uv_bin:
            print("[Chezmoi/polars Error] Can't install polars-runtime-compat: uv not found.")
            return
        print(f"[Chezmoi/polars] Installing polars-runtime-compat {version} into {target}...")
        staging = target + ".partial"
        shutil.rmtree(staging, ignore_errors=True)
        result = subprocess.run(
            [uv_bin, "pip", "install", "--quiet", "--no-deps", "--target", staging,
             "--python", sys.executable, f"polars-runtime-compat=={version}"],
            capture_output=True, text=True, timeout=600,
        )
        if result.returncode != 0:
            print(f"[Chezmoi/polars Error] uv failed: {result.stderr.strip()}")
            shutil.rmtree(staging, ignore_errors=True)
            return
        shutil.rmtree(target, ignore_errors=True)
        os.rename(staging, target)

    if target not in sys.path:
        sys.path.append(target)
    print(f"[Chezmoi/polars] Using polars-runtime-compat {version}: {target}")


def _remove_handlers():
    """Remove every copy of load_and_sync_chezmoi from load_post, matched by name and source
    file rather than identity: loading this repo's startup package twice
    (e.g. a CLI run with the real startup copy already registered) executes
    this module twice, giving distinct function objects."""
    for h in list(bpy.app.handlers.load_post):
        code = getattr(h, "__code__", None)
        if (getattr(h, "__name__", None) == "load_and_sync_chezmoi" and code is not None
                and os.path.realpath(code.co_filename) == os.path.realpath(__file__)):
            bpy.app.handlers.load_post.remove(h)


def register():
    try:
        _ensure_polars_compat_runtime()
    except Exception as e:
        print(f"[Chezmoi/polars Error] {e}")
    # Hook directly into the post-load routine so context variables exist safely.
    # Any earlier copy is replaced, so the sync never runs twice per file load.
    _remove_handlers()
    bpy.app.handlers.load_post.append(load_and_sync_chezmoi)


def unregister():
    _remove_handlers()


if __name__ == "__main__":
    # We only register the handler hook.
    # Because it lives in a nested directory, Blender automatically discovers and runs it on boot.
    register()
