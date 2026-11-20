# Shared logic behind user_scripts/collection_to_lists.py and
# node_scripts/collection_to_lists.py - same underlying tool (turn a
# collection's objects' custom properties into name-sorted, per-object
# lists of string values) wired into two different registries. Import this
# via the repo's usual "_load_sibling" pattern (see
# user_scripts/constant_mass_emission_times.py) rather than a package-
# relative import: user_scripts/ and node_scripts/ files are loaded one at
# a time by the Script Runner extension via importlib.util.spec_from_file_
# location, with no parent package context, so `from . import x` doesn't
# work from inside them.
#
# Kept out of user_scripts/ and node_scripts/ themselves (one directory up,
# in scripts/startup/) so the Script Runner extension's directory scans (which
# only look for a PARAMS+execute pair or a build() function) never mistake
# this for a runnable script/node-tree entry of its own.


def _isdigit(b):
    return 48 <= b <= 57


def _lower(b):
    return b + 32 if 65 <= b <= 90 else b


def _left_number_cmp(s1, i1, s2, i2):
    """Port of blenlib's left_number_strcmp. Returns (cmp, zero_tiebreak)."""
    z1 = z2 = 0
    while i1 < len(s1) and s1[i1] == 48:
        i1 += 1
        z1 += 1
    while i2 < len(s2) and s2[i2] == 48:
        i2 += 1
        z2 += 1
    n = 0
    while True:
        d1 = i1 + n < len(s1) and _isdigit(s1[i1 + n])
        d2 = i2 + n < len(s2) and _isdigit(s2[i2 + n])
        if d1 and d2:
            n += 1
            continue
        if d1:
            return 1, 0
        if d2:
            return -1, 0
        break
    a, b = s1[i1:i1 + n], s2[i2:i2 + n]
    if a != b:
        return (-1 if a < b else 1), 0
    return 0, (1 if z1 > z2 else -1 if z1 < z2 else 0)


def blender_strcasecmp_natural(name1, name2):
    """Port of Blender's BLI_strcasecmp_natural, the comparator the
    Collection Info (Separate Children) and Collection Children nodes use to
    order a collection's objects.

    Python approximations of it (lowercase + digit-chunk keys) get most
    names right but not all. Two confirmed differences:
      - '.' sorts before every other character, so "St. Kitts" comes before
        "St-Barthelemy" even though '-' < '.' in ASCII.
      - Comparison is byte-wise on UTF-8 with ASCII-only case folding, so
        "Cote" < "Czechia" < "Côte" and "Åland" sorts after "Zimbabwe".
    Any mismatch silently shifts every Get List Item index after it, so this
    mirrors the C code instead of approximating it.
    """
    s1 = name1.encode("utf-8")
    s2 = name2.encode("utf-8")
    d1 = d2 = 0
    tiebreak = 0
    while True:
        if d1 < len(s1) and d2 < len(s2) and _isdigit(s1[d1]) and _isdigit(s2[d2]):
            cmp, tb = _left_number_cmp(s1, d1, s2, d2)
            if cmp:
                return cmp
            if not tiebreak:
                tiebreak = tb
            d1 += 1
            while d1 < len(s1) and _isdigit(s1[d1]):
                d1 += 1
            d2 += 1
            while d2 < len(s2) and _isdigit(s2[d2]):
                d2 += 1
        if d1 >= len(s1) or d2 >= len(s2):
            break
        c1 = _lower(s1[d1])
        c2 = _lower(s2[d2])
        if c1 != c2:
            if c1 == 46:  # '.'
                return -1
            if c2 == 46:
                return 1
            return -1 if c1 < c2 else 1
        d1 += 1
        d2 += 1
    if tiebreak:
        return tiebreak
    # Same up to case/leading zeros (or one is a prefix): plain strcmp.
    return (s1 > s2) - (s1 < s2)


def natural_sort_key(name):
    """Sort key giving exactly Blender's Collection Info / Collection
    Children order - see blender_strcasecmp_natural. Plain sorted() is
    case-sensitive ('Z' < 'a') and the earlier lowercase+digit-chunk key
    still disagreed with Blender on '.' vs '-' and non-ASCII names; either
    one desynchronizes these lists from the node's children order.
    """
    import functools

    return functools.cmp_to_key(blender_strcasecmp_natural)(name)


def order_collection_objects(collection, include_children=False):
    """Collection's objects, sorted with natural_sort_key - NOT
    collection.objects' own iteration order (link order, unrelated to
    name), and NOT plain sorted()/o.name either (case-sensitive, see
    natural_sort_key's docstring for the real bug that caused). Geometry
    Nodes' Collection Info node (with Separate Children checked) always
    outputs its children in Blender's own case-insensitive natural sort
    order - documented, fixed behavior on that side, not something this
    tool can change. If these lists are meant to be indexed with the same
    index Collection Info/Get List Item produces, they need the SAME order
    GN uses, or every index silently points at the wrong object.

    With include_children, objects in nested collections are included too
    (collection.all_objects), in the same name order. Collection Info lists
    a child collection as one instance rather than its objects, so those
    indices no longer line up with Collection Info's children.
    """
    objects = collection.all_objects if include_children else collection.objects
    return sorted(objects, key=lambda o: natural_sort_key(o.name))


def probe_collection_children_order(collection):
    """Ask Geometry Nodes for the real Collection Children order, so the
    sort above can be checked against what the node actually outputs in
    this Blender version (it's Blender's internal behavior, not ours).

    Builds a throwaway object + node tree (Collection Children -> Get List
    Item -> Object Info), evaluates it once per index, and identifies each
    object by its evaluated geometry's fingerprint. Everything it creates is
    removed afterwards. Returns a list of object names, with None where the
    geometry couldn't be told apart from another object's.
    """
    import bpy

    objects = list(collection.objects)

    def fingerprint(mesh):
        n = len(mesh.vertices)
        if not n:
            return (0,)
        pick = (0, n // 2, n - 1)
        return (n,) + tuple(round(c, 4) for i in pick for c in mesh.vertices[i].co)

    by_print = {}
    for obj in objects:
        if obj.type == "MESH":
            by_print.setdefault(fingerprint(obj.data), []).append(obj.name)

    scene = bpy.context.scene
    mesh = bpy.data.meshes.new("_order_probe")
    probe = bpy.data.objects.new("_order_probe", mesh)
    scene.collection.objects.link(probe)
    tree = bpy.data.node_groups.new("_order_probe", "GeometryNodeTree")
    try:
        tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        children = tree.nodes.new("GeometryNodeCollectionChildren")
        children.inputs["Collection"].default_value = collection
        if "Recursive" in children.inputs:
            children.inputs["Recursive"].default_value = False
        get_item = tree.nodes.new("GeometryNodeListGetItem")
        get_item.socket_type = "OBJECT"
        info = tree.nodes.new("GeometryNodeObjectInfo")
        info.transform_space = "ORIGINAL"
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(children.outputs["Objects"], get_item.inputs["List"])
        tree.links.new(get_item.outputs["Value"], info.inputs["Object"])
        tree.links.new(info.outputs["Geometry"], out.inputs[0])
        modifier = probe.modifiers.new("probe", "NODES")
        modifier.node_group = tree

        order = []
        for i in range(len(objects)):
            get_item.inputs["Index"].default_value = i
            depsgraph = bpy.context.evaluated_depsgraph_get()
            depsgraph.update()
            names = by_print.get(fingerprint(probe.evaluated_get(depsgraph).data), [])
            order.append(names[0] if len(names) == 1 else None)
        return order
    finally:
        bpy.data.objects.remove(probe, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        bpy.data.node_groups.remove(tree)


def gather_property_lists(collection, debug=False, log_prefix="[collection_to_lists]",
                          include_children=False, shared_only=False, placeholder=""):
    """Walk `collection`'s objects (in `order_collection_objects` order) and
    gather their custom properties into name-sorted, per-object-ordered
    lists of stringified values.

    Keys starting with "_" are skipped - Blender stores id-property UI
    metadata (e.g. "_RNA_UI") as a custom property key right alongside real
    ones, and its value is a stringified dict repr, not real data; keeping
    it would pollute every output list with that noise.

    Returns (ordered_objects, string_values) where string_values is
    {property_name: [str(value) for each object in ordered_objects]},
    keyed in sorted (deterministic) order - NOT a plain set()'s iteration
    order, which varies run to run.

    By default every property any object has gets a list, with
    `placeholder` for objects that lack it; shared_only keeps just the
    properties every object has. include_children: see
    order_collection_objects.
    """
    ordered_objects = order_collection_objects(collection, include_children)

    key_sets = [
        {key for key in obj.keys() if not key.startswith("_")} for obj in ordered_objects
    ]
    if shared_only:
        all_keys = set.intersection(*key_sets) if key_sets else set()
    else:
        all_keys = set().union(*key_sets)

    string_values = {key: [] for key in sorted(all_keys)}
    for obj in ordered_objects:
        for key in string_values:
            string_values[key].append(str(obj[key]) if key in obj else placeholder)
        if debug:
            print(f"{log_prefix} {obj.name}: " + ", ".join(
                f"{key}={obj.get(key, placeholder)!r}" for key in string_values
            ))

    return ordered_objects, string_values
