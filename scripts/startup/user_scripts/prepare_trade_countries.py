import csv
import importlib.util
import math
import os

import bpy

# One-step setup of the "Geo Countries" collection for FAOSTAT trade data,
# meant to be re-run any time the wireframes, the CSV or the data change.
# Replaces running assign_csv_country_attributes.py + collection_to_lists.py
# by hand. Steps, in order:
#
#   1. Fill in missing geo_m49 codes. Natural Earth codes France and Norway
#      as ISO -99, so country_wireframes.py leaves them blank.
#   2. Build "special" partner objects for FAO codes that aren't a single
#      present-day country, so their trade isn't silently dropped:
#        - historical unions (USSR, Yugoslav SFR, Czechoslovakia, ...): one
#          object whose outline is all member countries' outlines joined.
#          The curve endpoint lands on the biggest member (Biggest Island).
#        - territories with no outline of their own at this map scale
#          (French Guiana, Reunion, Svalbard, Wake Island, ...): a small
#          ring at the territory's own lon/lat.
#      Both are hidden in viewport and render; Geometry Nodes still reads
#      them through Collection Children / Object Info.
#   3. Stamp each object with partner_country_code / partner_countries (the
#      FAO code and name) from the CSV, matched by M49.
#   4. Regenerate the list node groups (Country Code List, Country List)
#      from the collection, in Blender's own Collection Children order.
#   5. Verify that order against the actual Collection Children node.
#   6. Optionally: report every partner/reporter code in the raw data that
#      still has no object, so nothing goes missing without you knowing.
#
# FAO aggregate codes (>= 5000: World, Africa, EU, LDCs, ...) are ignored:
# FAOSTAT's detailed trade matrix never uses them as partners.

DESCRIPTION = (
    "Set up Geo Countries for FAO trade data: fix M49 codes, add historical "
    "unions and territories, stamp FAO codes, rebuild and verify the list node groups."
)

PARAMS = {
    "target_collection": {
        "type": "COLLECTION",
        "default": None,
        "name": "Countries Collection",
        "description": "Collection of country wireframes (defaults to 'Geo Countries')",
    },
    "csv_path": {
        "type": "FILE_PATH",
        "default": "//Trade_DetailedTradeMatrix_E_PartnerCountries.csv",
        "name": "FAO Country CSV",
        "description": "FAOSTAT country list with 'Partner Country Code', 'M49 Code' and 'Partner Countries' columns",
    },
    "list_node_groups": {
        "type": "STRING",
        "default": "Country Code List, Country List",
        "name": "List Node Groups",
        "description": "Comma-separated node groups to regenerate from the collection (existing outputs keep their links)",
    },
    "raw_data_object": {
        "type": "OBJECT",
        "default": None,
        "name": "Raw Data Object (optional)",
        "description": "Trade data curves object; if set, report any partner/reporter codes in it that have no country object",
    },
    "partner_attribute": {
        "type": "STRING",
        "default": "Partner Country Code",
        "name": "Partner Attribute",
        "description": "POINT attribute on the raw data holding FAO partner codes",
    },
    "reporter_attribute": {
        "type": "STRING",
        "default": "m49",
        "name": "Reporter Attribute",
        "description": "CURVE attribute on the raw data holding reporter M49 codes",
    },
}

CSV_CODE = "Partner Country Code"
CSV_M49 = "M49 Code"
CSV_NAME = "Partner Countries"
AGGREGATE_MIN_CODE = 5000

# Object name -> M49, for countries Natural Earth gives no ISO code.
M49_OVERRIDES = {
    "CountryWF_France": "250",
    "CountryWF_Norway": "578",
}

# FAO code -> member countries, as object geo_m49 codes or geo_name values
# (Kosovo and Baikonur have no M49). First member is the dominant one; its
# lon/lat and continent are used for the union.
HISTORICAL_UNIONS = {
    228: ["643", "804", "112", "498", "233", "428", "440", "268", "051", "031",
          "398", "417", "762", "795", "860", "Baikonur"],  # USSR
    248: ["688", "191", "070", "705", "807", "499", "Kosovo"],  # Yugoslav SFR
    186: ["688", "499", "Kosovo"],  # Serbia and Montenegro
    51: ["203", "703"],  # Czechoslovakia
    15: ["056", "442"],  # Belgium-Luxembourg
    206: ["729", "728"],  # Sudan (former)
    62: ["231", "232"],  # Ethiopia PDR
}

# FAO code -> (lon, lat, continent) for territories with no outline of
# their own in the wireframes.
TERRITORIES = {
    69: (-53.1, 3.9, "South America"),  # French Guiana
    87: (-61.55, 16.25, "North America"),  # Guadeloupe
    135: (-61.0, 14.65, "North America"),  # Martinique
    182: (55.5, -21.1, "Africa"),  # Reunion
    260: (16.0, 78.5, "Europe"),  # Svalbard and Jan Mayen Islands
    31: (3.4, -54.4, "Seven seas (open ocean)"),  # Bouvet Island
    218: (-171.85, -9.2, "Oceania"),  # Tokelau
    111: (-169.53, 16.73, "Oceania"),  # Johnston Island
    139: (-177.37, 28.21, "Oceania"),  # Midway Island
    242: (166.62, 19.29, "Oceania"),  # Wake Island
    34: (-171.72, -2.83, "Oceania"),  # Canton and Enderbury Islands
}

SPECIAL_TAG = "trade_special"
MARKER_RADIUS_DEG = 0.6
OBJECT_PREFIX = "CountryWF_"


def _load_sibling(relative_path, module_name):
    path = os.path.join(os.path.dirname(__file__), relative_path)
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _m49(value):
    digits = str(value).strip().lstrip("'").strip()
    if not digits or not digits.lstrip("-").isdigit() or int(digits) < 0:
        return ""
    return f"{int(digits):03d}"


def _read_csv(path):
    rows = {}
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = int(row[CSV_CODE])
            rows[code] = {"m49": _m49(row[CSV_M49]), "name": row[CSV_NAME].strip()}
    return rows


def _latlon_to_xyz(lat_deg, lon_deg, radius):
    # Same convention as avl_geoviz.geo_coord.latlon_to_xyz.
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    return (radius * math.cos(lat) * math.cos(lon),
            radius * math.cos(lat) * math.sin(lon),
            radius * math.sin(lat))


def _globe_radius(reference):
    """Radius the outlines sit at, read off an existing outline. None if the
    outlines aren't on a sphere (flat map)."""
    norms = [v.co.length for v in reference.data.vertices]
    if not norms:
        return None
    mean = sum(norms) / len(norms)
    if mean <= 0 or (max(norms) - min(norms)) / mean > 0.01:
        return None
    return mean


def _set_point_attr(mesh, name, dtype, values):
    attr = mesh.attributes.get(name)
    if attr is not None and (attr.data_type != dtype or attr.domain != "POINT"):
        mesh.attributes.remove(attr)
        attr = None
    if attr is None:
        attr = mesh.attributes.new(name, dtype, "POINT")
    attr.data.foreach_set("value", values)


def _replace_mesh(obj, mesh):
    old = obj.data
    obj.data = mesh
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)


def _union_mesh(name, members, target_matrix_inv, region_m49):
    verts, edges, lons, lats = [], [], [], []
    for member in members:
        to_target = target_matrix_inv @ member.matrix_world
        offset = len(verts)
        verts.extend(tuple(to_target @ v.co) for v in member.data.vertices)
        edges.extend((a + offset, b + offset) for a, b in (e.vertices for e in member.data.edges))
        for attr_name, out in (("geo_lon", lons), ("geo_lat", lats)):
            attr = member.data.attributes.get(attr_name)
            if attr is not None and attr.domain == "POINT":
                out.extend(d.value for d in attr.data)
            else:
                out.extend([0.0] * len(member.data.vertices))
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(verts, edges, [])
    mesh.update()
    _set_point_attr(mesh, "geo_m49", "INT", [int(region_m49) if region_m49 else -1] * len(verts))
    _set_point_attr(mesh, "geo_lon", "FLOAT", lons)
    _set_point_attr(mesh, "geo_lat", "FLOAT", lats)
    return mesh


def _marker_mesh(name, lon, lat, radius, region_m49, segments=16):
    verts, lons, lats = [], [], []
    for i in range(segments):
        t = 2.0 * math.pi * i / segments
        p_lat = lat + MARKER_RADIUS_DEG * math.sin(t)
        p_lon = lon + MARKER_RADIUS_DEG * math.cos(t) / max(math.cos(math.radians(lat)), 0.1)
        verts.append(_latlon_to_xyz(p_lat, p_lon, radius))
        lons.append(p_lon)
        lats.append(p_lat)
    edges = [(i, (i + 1) % segments) for i in range(segments)]
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(verts, edges, [])
    mesh.update()
    _set_point_attr(mesh, "geo_m49", "INT", [int(region_m49) if region_m49 else -1] * segments)
    _set_point_attr(mesh, "geo_lon", "FLOAT", lons)
    _set_point_attr(mesh, "geo_lat", "FLOAT", lats)
    return mesh


def _get_special_object(collection, name, reference):
    obj = bpy.data.objects.get(name)
    if obj is not None and not obj.get(SPECIAL_TAG):
        raise ValueError(f"'{name}' already exists and isn't one this script made; rename it first")
    if obj is None:
        obj = bpy.data.objects.new(name, bpy.data.meshes.new(f"{name}_Mesh"))
    if collection not in obj.users_collection:
        collection.objects.link(obj)
    # Same parent/transform as the real outlines, so local coordinates match.
    obj.parent = reference.parent
    obj.matrix_parent_inverse = reference.matrix_parent_inverse.copy()
    obj.matrix_basis = reference.matrix_basis.copy()
    for key in ("geo_lonlat_flat", "geo_lonlat_scale", "geo_lonlat_offset"):
        if key in reference:
            obj[key] = reference[key]
    obj.data.materials.clear()
    for mat in reference.data.materials:
        obj.data.materials.append(mat)
    obj[SPECIAL_TAG] = True
    return obj


def _hide(obj, log):
    obj.hide_render = True
    try:
        obj.hide_set(True)
    except RuntimeError:
        log.append(f"could not hide '{obj.name}' in the viewport (not in the active view layer)")


def _build_specials(collection, fao_rows, log):
    countries = [o for o in collection.objects if o.type == "MESH" and not o.get(SPECIAL_TAG)]
    by_m49 = {}
    by_name = {}
    for obj in countries:
        if obj.get("geo_m49"):
            by_m49.setdefault(_m49(obj["geo_m49"]), obj)
        by_name[str(obj.get("geo_name", "")).lower()] = obj

    reference = next((o for o in countries if len(o.data.vertices)), None)
    if reference is None:
        raise ValueError(f"'{collection.name}' has no country outlines to build from")
    radius = _globe_radius(reference)

    built = set()
    for code, members_spec in HISTORICAL_UNIONS.items():
        row = fao_rows.get(code)
        if row is None:
            log.append(f"FAO code {code} not in the CSV; skipping that union")
            continue
        members, missing = [], []
        for spec in members_spec:
            obj = by_m49.get(spec) if spec.isdigit() else by_name.get(spec.lower())
            (members if obj is not None else missing).append(obj if obj is not None else spec)
        if missing:
            log.append(f"{row['name']}: members not found, left out: {missing}")
        if not members:
            continue
        name = OBJECT_PREFIX + row["name"]
        obj = _get_special_object(collection, name, members[0])
        # obj copies members[0]'s parent and transform, but its own
        # matrix_world isn't refreshed until the next depsgraph update.
        _replace_mesh(obj, _union_mesh(name, members, members[0].matrix_world.inverted(), row["m49"]))
        _stamp_identity(obj, "historical_union", row, members[0].get("geo_continent", ""),
                        members[0].get("geo_lon", 0.0), members[0].get("geo_lat", 0.0))
        obj["trade_members"] = ", ".join(m.name[len(OBJECT_PREFIX):] for m in members)
        _hide(obj, log)
        built.add(name)

    for code, (lon, lat, continent) in TERRITORIES.items():
        row = fao_rows.get(code)
        if row is None:
            log.append(f"FAO code {code} not in the CSV; skipping that territory")
            continue
        if row["m49"] and row["m49"] in by_m49:
            continue  # the wireframes already have it as a real country
        if radius is None:
            log.append(f"{row['name']}: outlines aren't on a globe; territory markers only support globe mode")
            continue
        name = OBJECT_PREFIX + row["name"]
        obj = _get_special_object(collection, name, reference)
        _replace_mesh(obj, _marker_mesh(name, lon, lat, radius, row["m49"]))
        _stamp_identity(obj, "territory", row, continent, lon, lat)
        _hide(obj, log)
        built.add(name)

    # Drop specials from earlier runs that are no longer in the tables.
    for obj in list(collection.objects):
        if obj.get(SPECIAL_TAG) and obj.name not in built:
            log.append(f"removing obsolete special object '{obj.name}'")
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh is not None and mesh.users == 0:
                bpy.data.meshes.remove(mesh)
    return built


def _stamp_identity(obj, kind, row, continent, lon, lat):
    obj["d3_key"] = row["name"]
    obj["geo_kind"] = kind
    obj["geo_name"] = row["name"]
    obj["geo_continent"] = continent
    obj["geo_iso2"] = ""
    obj["geo_iso3"] = ""
    obj["geo_m49"] = row["m49"]
    obj["geo_lon"] = float(lon)
    obj["geo_lat"] = float(lat)
    obj["geo_lonlat_flat"] = float(obj.get("geo_lonlat_flat", 0.0))


def _stamp_fao_codes(collection, fao_rows, log):
    by_m49 = {r["m49"]: (code, r) for code, r in fao_rows.items()
              if code < AGGREGATE_MIN_CODE and r["m49"]}
    stamped = 0
    for obj in collection.objects:
        hit = by_m49.get(_m49(obj.get("geo_m49", "")))
        if hit is None:
            for key in ("partner_country_code", "partner_countries"):
                if key in obj:
                    del obj[key]
            continue
        code, row = hit
        obj["partner_country_code"] = code
        obj["partner_countries"] = row["name"]
        stamped += 1
    return stamped


def _report_coverage(raw_obj, collection, fao_rows, partner_attr, reporter_attr, log):
    import numpy as np

    depsgraph = bpy.context.evaluated_depsgraph_get()
    data = raw_obj.evaluated_get(depsgraph).data
    have_fao = {int(o["partner_country_code"]) for o in collection.objects if "partner_country_code" in o}
    have_m49 = {_m49(o.get("geo_m49", "")) for o in collection.objects} - {""}

    def unique_ints(name, domain):
        attr = data.attributes.get(name)
        if attr is None or attr.domain != domain:
            log.append(f"raw data has no {domain} attribute '{name}'; skipped that check")
            return None
        values = np.empty(len(attr.data), dtype=np.int64)
        try:
            attr.data.foreach_get("value", values)
        except (TypeError, RuntimeError):
            values = np.array([int(float(d.value)) for d in attr.data], dtype=np.int64)
        return np.unique(values)

    m49_names = {r["m49"]: r["name"] for r in fao_rows.values() if r["m49"]}
    partners = unique_ints(partner_attr, "POINT")
    if partners is not None:
        missing = [int(c) for c in partners if int(c) not in have_fao]
        print(f"[prepare_trade_countries] {len(partners)} partner codes in the data, "
              f"{len(missing)} without an object: "
              f"{[(c, fao_rows.get(c, {}).get('name', '?')) for c in missing]}")
    reporters = unique_ints(reporter_attr, "CURVE")
    if reporters is not None:
        missing = [_m49(c) for c in reporters if _m49(c) not in have_m49]
        print(f"[prepare_trade_countries] {len(reporters)} reporter codes in the data, "
              f"{len(missing)} without an object: {[(c, m49_names.get(c, '?')) for c in missing]}")


def execute(context, params):
    collection = params["target_collection"] or bpy.data.collections.get("Geo Countries")
    if collection is None:
        raise ValueError("No target collection given, and no 'Geo Countries' collection found")
    fao_rows = _read_csv(bpy.path.abspath(params["csv_path"]))
    log = []

    # 1. Missing M49 codes.
    for name, code in M49_OVERRIDES.items():
        obj = collection.objects.get(name)
        if obj is not None and not _m49(obj.get("geo_m49", "")):
            obj["geo_m49"] = code
            if "geo_m49" in obj.data.attributes:
                _set_point_attr(obj.data, "geo_m49", "INT", [int(code)] * len(obj.data.vertices))
            log.append(f"set {name} geo_m49 = {code}")

    # 2. Historical unions and territories.
    built = _build_specials(collection, fao_rows, log)

    # 3. FAO codes.
    stamped = _stamp_fao_codes(collection, fao_rows, log)
    unmatched = sorted(
        r["name"] for code, r in fao_rows.items()
        if code < AGGREGATE_MIN_CODE
        and not any(o.get("partner_country_code") == code for o in collection.objects)
    )

    # 4. List node groups, in Collection Children order.
    shared = _load_sibling(os.path.join("..", "_collection_to_lists_shared.py"), "_collection_to_lists_shared")
    to_lists = _load_sibling("collection_to_lists.py", "collection_to_lists")
    groups = [g.strip() for g in params["list_node_groups"].split(",") if g.strip()]
    for group in groups:
        to_lists.execute(context, {
            "input_collection": collection, "node_group_name": group,
            "include_children": False, "shared_only": False, "placeholder": "", "debug": False,
        })

    # 5. Verify the order against the node itself.
    expected = [o.name for o in shared.order_collection_objects(collection)]
    actual = shared.probe_collection_children_order(collection)
    mismatched = [(i, e, a) for i, (e, a) in enumerate(zip(expected, actual)) if a is not None and e != a]
    unknown = sum(1 for a in actual if a is None)

    print(f"[prepare_trade_countries] {len(collection.objects)} objects; "
          f"{len(built)} special (historical unions + territories); "
          f"{stamped} stamped with FAO codes; lists rebuilt: {groups}")
    for line in log:
        print(f"[prepare_trade_countries]   {line}")
    print(f"[prepare_trade_countries] FAO countries in the CSV with no object: {unmatched}")

    if params.get("raw_data_object") is not None:
        _report_coverage(params["raw_data_object"], collection, fao_rows,
                         params["partner_attribute"].strip(), params["reporter_attribute"].strip(), log)

    if mismatched:
        raise RuntimeError(
            f"List order does NOT match the Collection Children node at {len(mismatched)} "
            f"positions, e.g. {mismatched[:5]} - indices into these lists would point at "
            f"the wrong objects. The sort in _collection_to_lists_shared.py needs updating "
            f"for this Blender version."
        )
    print(f"[prepare_trade_countries] order verified against Collection Children "
          f"({unknown} objects with indistinguishable geometry not checked)")
    return {"FINISHED"}
