# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10,<14"]
# ///
"""
Deterministic Tiled JSON map generator for TownSquare's compact, lush 52x38
Sunlit Coastal Village & Campus using the CC0 Ninja Adventure asset family.

All tall / 3D world objects (trees, cottages, walls, tables, benches, plants,
lanterns, bookshelves, well) are emitted in a Tiled `props` objectgroup layer
with explicit baseline `sortY` so Phaser Y-sorts them cleanly against avatars
with zero depth-slicing glitches.
"""

from __future__ import annotations

import argparse
import json
import os
import random
from pathlib import Path
from PIL import Image

W = 52
H = 38
TILE = 16

TILESET_SPECS = [
    ("floor", "floor.png", 22, 26),
    ("water", "water.png", 28, 17),
    ("nature", "nature.png", 16, 21),
    ("house", "house.png", 33, 23),
    ("elements", "elements.png", 16, 15),
    ("floor_detail", "floor_detail.png", 16, 5),
    ("interior_floor", "interior_floor.png", 22, 17),
]

FIRST_GIDS: dict[str, int] = {}
COLS_BY_NAME: dict[str, int] = {}
_cursor = 1
for _name, _file, _cols, _rows in TILESET_SPECS:
    FIRST_GIDS[_name] = _cursor
    COLS_BY_NAME[_name] = _cols
    _cursor += _cols * _rows


def tid(sheet: str, c: int, r: int) -> int:
    return FIRST_GIDS[sheet] + r * COLS_BY_NAME[sheet] + c


class Grid:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.data = [0] * (w * h)

    def set(self, x: int, y: int, gid: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.data[y * self.w + x] = gid

    def get(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.data[y * self.w + x]
        return 0

    def fill(self, x: int, y: int, w: int, h: int, gid: int) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, gid)

    def box_3x3(self, x: int, y: int, w: int, h: int, sheet: str, c0: int, r0: int) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                dc = 0 if xx == x else (2 if xx == x + w - 1 else 1)
                dr = 0 if yy == y else (2 if yy == y + h - 1 else 1)
                self.set(xx, yy, tid(sheet, c0 + dc, r0 + dr))


def build_map() -> dict:
    rng = random.Random(108)

    ground = Grid(W, H)
    decor = Grid(W, H)
    collision = Grid(W, H)
    props: list[dict] = []
    next_obj_id = 1

    def add_prop(
        name: str,
        sheet: str,
        tile_x: int,
        tile_y: int,
        cells: list[list[tuple[int, int] | None]],
        solid_cells: list[tuple[int, int]] | None = None,
        sort_y_offset_px: int = 0,
        offset_x_px: int = 0,
        offset_y_px: int = 0,
        under_player: bool = False,
    ) -> None:
        """
        Emit a multi-tile prop anchored at top-left (tile_x, tile_y).
        Walkable seats set under_player=True so avatars always sit cleanly on top of them.
        """
        nonlocal next_obj_id
        rows = len(cells)
        cols = max((len(r) for r in cells), default=0)
        solid_rects: list[dict] = []
        if solid_cells:
            if offset_x_px == 0 and offset_y_px == 0:
                for dx, dy in solid_cells:
                    collision.set(tile_x + dx, tile_y + dy, 1)
            else:
                for dx, dy in solid_cells:
                    solid_rects.append(
                        {
                            "x": (tile_x + dx) * TILE + offset_x_px,
                            "y": (tile_y + dy) * TILE + offset_y_px,
                            "w": TILE,
                            "h": TILE,
                        }
                    )

        sort_y = -1 if under_player else (tile_y + rows) * TILE + offset_y_px + sort_y_offset_px
        prop_entries = [
            {"name": "sheet", "type": "string", "value": sheet},
            {"name": "sortY", "type": "int", "value": sort_y},
            {"name": "cells", "type": "string", "value": json.dumps(cells, separators=(",", ":"))},
        ]
        if solid_rects:
            prop_entries.append(
                {"name": "solidRects", "type": "string", "value": json.dumps(solid_rects, separators=(",", ":"))}
            )
        props.append(
            {
                "id": next_obj_id,
                "name": name,
                "type": "prop",
                "x": tile_x * TILE + offset_x_px,
                "y": tile_y * TILE + offset_y_px,
                "width": cols * TILE,
                "height": rows * TILE,
                "properties": prop_entries,
            }
        )
        next_obj_id += 1

    def place_big_tree(cx: int, base_y: int, variant: str = "green") -> None:
        """3x3 richly shaded tree anchored so trunk sits at (cx, base_y)."""
        c0 = {"sakura": 0, "green": 3, "autumn": 9}[variant]
        cells = [[(c0 + dc, 18 + dr) for dc in range(3)] for dr in range(3)]
        # Trunk is at relative (1, 2)
        add_prop(f"tree-{variant}", "nature", cx - 1, base_y - 2, cells, solid_cells=[(1, 2)], sort_y_offset_px=-2)

    def place_med_tree(lx: int, base_y: int, variant: str = "pine") -> None:
        """2x2 shaded tree anchored at (lx..lx+1, base_y-1..base_y)."""
        c0 = {"green": 0, "pine": 2, "sakura": 14}[variant]
        cells = [[(c0 + dc, dr) for dc in range(2)] for dr in range(2)]
        add_prop(f"med-tree-{variant}", "nature", lx, base_y - 1, cells, solid_cells=[(0, 1), (1, 1)], sort_y_offset_px=-2)

    def place_cottage(tx: int, ty: int, c0: int) -> None:
        """4x3 cozy village cottage from house.png rows 0..2."""
        cells = [[(c0 + dc, dr) for dc in range(4)] for dr in range(3)]
        solids = [(dc, dr) for dr in (1, 2) for dc in range(4)]
        add_prop("cottage", "house", tx, ty, cells, solid_cells=solids, sort_y_offset_px=-2)

    def place_plant(x: int, y: int) -> None:
        add_prop("plant", "elements", x, y - 1, [[(0, 7)], [(0, 8)]], solid_cells=[(0, 1)], sort_y_offset_px=-2)

    def place_lantern(x: int, y: int) -> None:
        add_prop("lantern", "elements", x, y - 1, [[(6, 3)], [(6, 4)]], solid_cells=[(0, 1)], sort_y_offset_px=-2)

    def place_bookshelf(x: int, y: int, wide: bool = False) -> None:
        if wide:
            add_prop(
                "bookshelf-wide",
                "elements",
                x,
                y - 1,
                [[(8, 7), (9, 7)], [(8, 8), (9, 8)]],
                solid_cells=[(0, 1), (1, 1)],
                sort_y_offset_px=-2,
            )
        else:
            add_prop(
                "bookshelf",
                "elements",
                x,
                y - 1,
                [[(3, 7)], [(3, 8)]],
                solid_cells=[(0, 1)],
                sort_y_offset_px=-2,
            )

    def place_table_and_benches(tx: int, ty: int, width: int = 3, with_benches: bool = True) -> None:
        """
        Clean shaded wooden table from house.png (17..19, 18) with symmetrical
        complete wooden benches (31..32, 19) above and below at equal visual spacing!
        """
        if width == 2:
            table_cells = [[(17, 18), (19, 18)]]
            solid_t = [(0, 0), (1, 0)]
        else:
            table_cells = [[(17, 18)] + [(18, 18)] * (width - 2) + [(19, 18)]]
            solid_t = [(i, 0) for i in range(width)]
        add_prop("table", "house", tx, ty, table_cells, solid_cells=solid_t, sort_y_offset_px=-3)

        if with_benches:
            # Dead-center the 2-tile bench under either 2-tile (ox=0) or 3-tile (ox=8px) tables,
            # rendered cleanly under avatars (under_player=True) so sitting never Z-glitches.
            ox = ((width - 2) * TILE) // 2
            add_prop("bench-top", "house", tx, ty - 1, [[(31, 19), (32, 19)]], solid_cells=None, offset_x_px=ox, offset_y_px=-1, under_player=True)
            add_prop("bench-bot", "house", tx, ty + 1, [[(31, 19), (32, 19)]], solid_cells=None, offset_x_px=ox, offset_y_px=1, under_player=True)

    def place_outdoor_walls(
        x: int,
        y: int,
        w: int,
        h: int,
        style: str,
        openings: list[tuple[int, int]],
    ) -> None:
        """
        Clean transparent-background walls & railings from house.png (ZERO black edges!).
        styles:
          - 'stone': rows 8..9, cols 8..12 (sunlit tan brick wall)
          - 'timber': rows 4..5, cols 8..12 (warm wooden wall)
          - 'rail': rows 6..7, cols 8..12 (airy wooden courtyard railing)
        """
        row_top, row_bot = {"timber": (4, 5), "rail": (6, 7), "stone": (8, 9)}[style]
        open_set = set(openings)

        for xx in range(x, x + w):
            if (xx, y) not in open_set:
                cell = (8, row_top) if xx == x else ((9, row_top) if xx == x + w - 1 else (11, row_bot))
                add_prop(f"wall-{style}", "house", xx, y, [[cell]], solid_cells=[(0, 0)], sort_y_offset_px=-2)
            if (xx, y + h - 1) not in open_set:
                cell = (8, row_bot) if xx == x else ((9, row_bot) if xx == x + w - 1 else (11, row_bot))
                add_prop(f"wall-{style}", "house", xx, y + h - 1, [[cell]], solid_cells=[(0, 0)], sort_y_offset_px=-2)

        for yy in range(y + 1, y + h - 1):
            if (x, yy) not in open_set:
                add_prop(f"wall-{style}", "house", x, yy, [[(11, row_top)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)
            if (x + w - 1, yy) not in open_set:
                add_prop(f"wall-{style}", "house", x + w - 1, yy, [[(11, row_top)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)

    # ============================================================
    # 1. BASE LUSH GRASS WITH NATURAL TEXTURE VARIATION
    # ============================================================
    grass_tiles = [
        tid("floor", 0, 12),
        tid("floor", 0, 12),
        tid("floor", 1, 12),
        tid("floor", 2, 12),
        tid("floor", 3, 12),
    ]
    for y in range(H):
        for x in range(W):
            ground.set(x, y, rng.choice(grass_tiles))
            if rng.random() < 0.08:
                decor.set(x, y, tid("floor_detail", rng.randint(0, 7), 2))

    # ============================================================
    # 2. SOUTHEASTERN GOLDEN SAND BEACH & TURQUOISE OCEAN
    # ============================================================
    ground.box_3x3(34, 21, 18, 17, "floor", 0, 0)
    for y in range(22, 37):
        for x in range(35, 51):
            decor.set(x, y, tid("floor_detail", rng.choice([2, 3, 4]), 0) if rng.random() < 0.10 else 0)

    # Turquoise coastal ocean with rounded sand-foam shoreline (x: 39..51, y: 26..37)
    ground.box_3x3(39, 26, 13, 12, "water", 0, 0)
    for y in range(26, H):
        for x in range(39, W):
            collision.set(x, y, 1)
            decor.set(x, y, 0)
    decor.set(49, 28, tid("water", 11, 2))
    decor.set(41, 35, tid("water", 11, 4))
    decor.set(49, 35, tid("water", 11, 3))
    decor.set(47, 27, tid("water", 11, 1))

    # ============================================================
    # 3. CONNECTING SEAMLESS DIRT TRAILS & SYMMETRICAL STONE WALKWAYS
    # ============================================================
    # Build a unified dirt mask (Campfire Grove + vertical trail + horizontal connector to Plaza)
    # so the T-junction blends seamlessly with zero overlapping seam edges!
    dirt_mask: set[tuple[int, int]] = set()
    for y in range(8, 14):
        for x in range(8, 15):
            dirt_mask.add((x, y))
    for y in range(13, 24):
        for x in range(10, 13):
            dirt_mask.add((x, y))
    for y in range(18, 21):
        for x in range(10, 19):
            dirt_mask.add((x, y))

    for x, y in dirt_mask:
        n = (x, y - 1) in dirt_mask
        s = (x, y + 1) in dirt_mask
        w_n = (x - 1, y) in dirt_mask
        e_n = (x + 1, y) in dirt_mask

        if n and s and w_n and e_n:
            # Check diagonal neighbors for concave inner-corner grass tufts (cols 5..6, rows 8..9)
            ne = (x + 1, y - 1) in dirt_mask
            nw = (x - 1, y - 1) in dirt_mask
            se = (x + 1, y + 1) in dirt_mask
            sw = (x - 1, y + 1) in dirt_mask
            if not ne:
                c, r = 5, 9
            elif not nw:
                c, r = 6, 9
            elif not se:
                c, r = 5, 8
            elif not sw:
                c, r = 6, 8
            else:
                c, r = 1, 8
        else:
            c = 1 if (w_n and e_n) else (0 if not w_n else 2)
            r = 8 if (n and s) else (7 if not n else 9)

        ground.set(x, y, tid("floor", c, r))
        decor.set(x, y, 0)

    # Symmetrical North & South cobblestone walkways dead-centered on Town Plaza (x: 24..27)
    ground.box_3x3(24, 10, 4, 17, "interior_floor", 0, 12)
    # East cobblestone walkway from Plaza to Conference Hall & Beach
    ground.box_3x3(33, 18, 11, 4, "interior_floor", 0, 12)
    for y in range(10, 27):
        for x in range(24, 28):
            decor.set(x, y, 0)
    for y in range(18, 22):
        for x in range(33, 44):
            decor.set(x, y, 0)

    # ============================================================
    # 4. CENTRAL TOWN PLAZA (x: 18..33, y: 14..24)
    # ============================================================
    ground.box_3x3(18, 14, 16, 11, "interior_floor", 0, 0)
    for y in range(14, 25):
        for x in range(18, 34):
            decor.set(x, y, 0)

    # Clean Stone Wishing-Well Fountain in center of Plaza (ZERO grass discontinuity!)
    decor.box_3x3(24, 17, 4, 3, "interior_floor", 0, 12)  # cobblestone surround
    add_prop("plaza-well", "elements", 25, 17, [[(7, 1)], [(7, 2)]], solid_cells=[(0, 1)], sort_y_offset_px=-2)
    add_prop("plaza-basin", "elements", 26, 18, [[(5, 0)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)

    # Town Notice Board at (25, 15) + Welcome Signpost at (26, 15)
    add_prop("notice-board", "elements", 25, 15, [[(1, 2)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)
    add_prop("signpost", "elements", 26, 15, [[(0, 2)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)

    # Complete 2-tile wooden Plaza benches (under_player=True so sitting never Z-glitches)
    add_prop("plaza-bench-nw", "house", 20, 16, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)
    add_prop("plaza-bench-ne", "house", 30, 16, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)
    add_prop("plaza-bench-sw", "house", 20, 22, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)
    add_prop("plaza-bench-se", "house", 30, 22, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)

    for lx, ly in [(19, 15), (32, 15), (19, 23), (32, 23)]:
        place_lantern(lx, ly)
    for px, py in [(22, 15), (29, 15), (22, 23), (29, 23)]:
        place_plant(px, py)

    # ============================================================
    # 5. SAKURA BOTANICAL PARK & CAMPFIRE GROVE (NW: x 1..18, y 1..16)
    # ============================================================
    # Scenic Rounded Park Pond (in grass, so grass-banked water blends 100% seamlessly!)
    decor.box_3x3(2, 2, 5, 4, "water", 0, 6)
    for py in range(2, 6):
        for px in range(2, 7):
            collision.set(px, py, 1)
    decor.set(3, 3, tid("water", 11, 3))
    decor.set(5, 4, tid("water", 11, 4))

    # Campfire Grove Private Zone (bounds: x 8..14, y 8..13 - dirt already autotiled above)
    add_prop("campfire", "elements", 11, 11, [[(4, 1)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)
    # Symmetrical tree-stump seats around the campfire (under_player=True so sitting never glitches)
    for sx, sy in [(9, 11), (13, 11), (11, 9), (11, 13)]:
        add_prop("stump-seat", "nature", sx, sy, [[(4, 8)]], solid_cells=None, under_player=True)
    add_prop("firewood", "nature", 13, 9, [[(5, 8)]], solid_cells=[(0, 0)], sort_y_offset_px=-2)

    # Lush Sakura, Emerald & Autumn 3x3 trees framing the park
    place_big_tree(9, 4, "sakura")
    place_big_tree(15, 5, "green")
    place_big_tree(4, 10, "sakura")
    place_big_tree(4, 15, "autumn")
    place_med_tree(16, 10, "pine")
    place_med_tree(1, 19, "green")

    # Wildflowers
    for fx, fy, fc in [
        (7, 5, 0), (8, 6, 6), (6, 8, 3), (7, 12, 1), (15, 13, 0),
        (16, 7, 3), (3, 7, 6), (13, 6, 1), (6, 16, 0),
    ]:
        decor.set(fx, fy, tid("nature", fc, 11))

    # ============================================================
    # 5B. GARDEN LIBRARY & COWORKING PAVILION (North-Center: x 20..31, y 2..10)
    #     Replaces decorative-only houses; directly connected by the centered North walkway!
    # ============================================================
    ground.box_3x3(20, 2, 12, 9, "interior_floor", 0, 6)  # warm timber study floor
    for y in range(2, 11):
        for x in range(20, 32):
            decor.set(x, y, 0)
    library_openings = [(x, 10) for x in range(24, 28)]  # wide symmetrical entrance aligned with North path
    place_outdoor_walls(20, 2, 12, 9, "timber", library_openings)
    # Cozy quiet reading rug (Private Zone: x 21..30, y 3..9)
    decor.box_3x3(22, 4, 8, 5, "interior_floor", 11, 0)
    # Center study/coworking table + symmetrical benches
    place_table_and_benches(24, 6, width=4, with_benches=True)
    # Wall bookshelves, plants & warm lanterns
    place_bookshelf(22, 3, wide=True)
    place_bookshelf(28, 3, wide=True)
    place_plant(21, 9)
    place_plant(30, 9)
    place_lantern(23, 11)
    place_lantern(28, 11)
    # Framing sakura tree cleanly to the left of the pavilion (never blocking the path!)
    place_big_tree(18, 6, "sakura")

    # ============================================================
    # 6. THE CONFERENCE HALL & STUDIO (NE: x 33..50, y 2..18)
    # ============================================================
    ground.box_3x3(33, 2, 18, 17, "interior_floor", 0, 0)
    for y in range(2, 19):
        for x in range(33, 51):
            decor.set(x, y, 0)

    # Clean sunlit stone brick walls (ZERO black outer edges!)
    studio_openings = [(x, 18) for x in range(40, 44)]
    place_outdoor_walls(33, 2, 18, 17, "stone", studio_openings)

    # Main Stage Podium Broadcast Zone (bounds: x 38..45, y 4..7)
    decor.box_3x3(38, 4, 8, 4, "interior_floor", 11, 0)
    add_prop("podium-desk", "elements", 41, 5, [[(10, 0)]], solid_cells=[(0, 0)], offset_x_px=8, sort_y_offset_px=-2)
    place_plant(38, 4)
    place_plant(45, 4)

    # Whiteboard / Sketch station centered at (40..42, 8) + symmetrical audience benches
    add_prop("studio-board", "elements", 40, 8, [[(11, 1), (12, 1), (13, 1)]], solid_cells=[(0, 0), (1, 0), (2, 0)], offset_x_px=8, sort_y_offset_px=-2)
    add_prop("aud-bench-l", "house", 38, 10, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)
    add_prop("aud-bench-r", "house", 44, 10, [[(31, 19), (32, 19)]], solid_cells=None, under_player=True)

    # Breakout Room A (Private Zone: x 34..39, y 12..16)
    decor.box_3x3(34, 12, 6, 5, "interior_floor", 11, 6)
    place_table_and_benches(36, 14, width=2, with_benches=True)
    place_bookshelf(34, 13, wide=False)

    # Breakout Room B (Private Zone: x 44..49, y 12..16 - mirrored cleanly to right wall)
    decor.box_3x3(44, 12, 6, 5, "interior_floor", 11, 6)
    place_table_and_benches(46, 14, width=2, with_benches=True)
    place_bookshelf(49, 13, wide=False)

    # Studio wall bookshelves (mirrored left & right)
    place_bookshelf(35, 5, wide=True)
    place_bookshelf(47, 5, wide=True)

    # ============================================================
    # 7. COZY CORNER CAFE & SUNLIT PATIO (SW: x 2..21, y 22..36)
    # ============================================================
    ground.box_3x3(3, 23, 15, 13, "interior_floor", 0, 6)
    for y in range(23, 36):
        for x in range(3, 18):
            decor.set(x, y, 0)

    # Warm timber walls with North entrance (x: 10..12) centered directly on the vertical dirt path!
    cafe_openings = [(x, 23) for x in range(10, 13)] + [(17, y) for y in range(29, 32)]
    place_outdoor_walls(3, 23, 15, 13, "timber", cafe_openings)

    # Cafe Booth 1 (Private Zone: x 4..9, y 24..28)
    decor.box_3x3(4, 24, 6, 5, "interior_floor", 11, 0)
    place_table_and_benches(6, 26, width=2, with_benches=True)

    # Cafe Booth 2 (Private Zone: x 11..16, y 24..28)
    decor.box_3x3(11, 24, 6, 5, "interior_floor", 11, 0)
    place_table_and_benches(13, 26, width=2, with_benches=True)

    # Clean Espresso/Tea Counter Bar along south wall (proper left/mid/right caps!)
    counter_cells = [[(2, 10), (3, 10), (3, 10), (3, 10), (3, 10), (3, 10), (4, 10)]]
    add_prop("cafe-counter", "elements", 5, 33, counter_cells, solid_cells=[(i, 0) for i in range(7)], sort_y_offset_px=-2)
    add_prop("teapot", "house", 7, 33, [[(31, 10)]], solid_cells=None, offset_y_px=-3, sort_y_offset_px=2)
    add_prop("kettle", "house", 9, 33, [[(32, 10)]], solid_cells=None, offset_y_px=-3, sort_y_offset_px=2)
    place_bookshelf(14, 33, wide=True)
    place_plant(4, 32)

    # Cozy Connect 4 lounge table inside the Cafe (plenty of walking room on all 4 sides)
    place_table_and_benches(10, 30, width=2, with_benches=True)

    # Clean, unobstructed cobblestone breezeway connecting Corner Cafe to Arcade Courtyard
    ground.box_3x3(18, 29, 4, 4, "interior_floor", 0, 12)
    for y in range(29, 33):
        for x in range(18, 22):
            decor.set(x, y, 0)
    place_plant(19, 28)
    place_plant(20, 33)

    # ============================================================
    # 8. ARCADE COURTYARD PAVILION (S-Center: x 22..33, y 26..35)
    #    Clean outdoor cobblestone + wooden railing (NO indoor carpets!)
    # ============================================================
    ground.box_3x3(22, 26, 12, 10, "interior_floor", 0, 12)
    for y in range(26, 36):
        for x in range(22, 34):
            decor.set(x, y, 0)

    arcade_openings = (
        [(x, 26) for x in range(24, 28)]  # wide symmetrical North entrance aligned with Plaza path
        + [(22, y) for y in range(29, 33)]  # West opening to Cafe Patio
        + [(33, y) for y in range(29, 33)]  # East opening to Beach & Pier
    )
    place_outdoor_walls(22, 26, 12, 10, "rail", arcade_openings)
    place_lantern(23, 27)
    place_lantern(32, 27)
    place_plant(23, 34)
    place_plant(32, 34)

    # Tic-Tac-Toe Table at (24..26, 30) and Sketch Table at (29..31, 30)
    place_table_and_benches(24, 30, width=3, with_benches=True)
    place_table_and_benches(29, 30, width=3, with_benches=True)

    # ============================================================
    # 9. WATERFRONT BOARDWALK & OCEAN PIER (SE: x 35..48, y 28..35)
    #    Pure sunlit timber planks (NO indoor carpet!)
    # ============================================================
    ground.box_3x3(35, 30, 6, 3, "water", 0, 12)
    for y in range(30, 33):
        for x in range(35, 41):
            collision.set(x, y, 0)
            decor.set(x, y, 0)

    # Pier End Lounge Deck (Private Zone: x 40..47, y 29..34)
    ground.box_3x3(40, 29, 8, 6, "water", 0, 12)
    for y in range(29, 35):
        for x in range(40, 48):
            collision.set(x, y, 0)
            decor.set(x, y, 0)

    # Boardwalk RPS Showdown Table at (43..45, 32)
    place_table_and_benches(43, 32, width=3, with_benches=True)
    place_lantern(40, 29)
    place_lantern(47, 29)

    # Moored wooden rowboat floating beside the pier
    add_prop("rowboat", "water", 49, 31, [[(26, 0), (27, 0)]], solid_cells=None, sort_y_offset_px=-4)

    # Perimeter trees
    place_big_tree(1, 36, "green")
    place_med_tree(35, 25, "sakura")
    place_med_tree(49, 22, "green")
    place_med_tree(19, 36, "green")
    place_med_tree(35, 36, "pine")

    # ============================================================
    # Assemble Tiled JSON v1.10 Structure
    # ============================================================
    def make_tile_layer(layer_id: int, name: str, grid: Grid, visible: bool = True) -> dict:
        return {
            "id": layer_id,
            "name": name,
            "type": "tilelayer",
            "x": 0,
            "y": 0,
            "width": W,
            "height": H,
            "opacity": 1,
            "visible": visible,
            "data": grid.data,
        }

    tilesets_json = [
        {
            "columns": cols,
            "firstgid": FIRST_GIDS[name],
            "image": f"../tilesets/{filename}",
            "imageheight": rows * TILE,
            "imagewidth": cols * TILE,
            "margin": 0,
            "name": name,
            "spacing": 0,
            "tilecount": cols * rows,
            "tileheight": TILE,
            "tilewidth": TILE,
        }
        for name, filename, cols, rows in TILESET_SPECS
    ]

    return {
        "compressionlevel": -1,
        "height": H,
        "width": W,
        "infinite": False,
        "orientation": "orthogonal",
        "renderorder": "right-down",
        "tiledversion": "1.10.2",
        "tileheight": TILE,
        "tilewidth": TILE,
        "type": "map",
        "version": "1.10",
        "nextlayerid": 5,
        "nextobjectid": next_obj_id,
        "tilesets": tilesets_json,
        "layers": [
            make_tile_layer(1, "ground", ground),
            make_tile_layer(2, "decor", decor),
            make_tile_layer(3, "collision", collision, visible=False),
            {
                "id": 4,
                "name": "props",
                "type": "objectgroup",
                "draworder": "topdown",
                "opacity": 1,
                "visible": True,
                "x": 0,
                "y": 0,
                "objects": props,
            },
        ],
    }


def render_preview(map_data: dict, tilesets_dir: Path, out_path: Path, scale: int = 2) -> None:
    images = {
        name: Image.open(tilesets_dir / filename).convert("RGBA")
        for name, filename, _, _ in TILESET_SPECS
    }
    ordered = sorted(TILESET_SPECS, key=lambda s: FIRST_GIDS[s[0]], reverse=True)
    canvas = Image.new("RGBA", (W * TILE, H * TILE), (24, 32, 42, 255))

    def get_tile(gid: int) -> Image.Image | None:
        if gid <= 0:
            return None
        for name, _, cols, _ in ordered:
            fg = FIRST_GIDS[name]
            if gid >= fg:
                idx = gid - fg
                c = idx % cols
                r = idx // cols
                return images[name].crop((c * TILE, r * TILE, (c + 1) * TILE, (r + 1) * TILE))
        return None

    for layer in map_data["layers"]:
        if not layer["visible"] or layer["type"] != "tilelayer":
            continue
        data = layer["data"]
        for y in range(H):
            for x in range(W):
                gid = data[y * W + x]
                if gid:
                    t = get_tile(gid)
                    if t:
                        canvas.alpha_composite(t, (x * TILE, y * TILE))

    # Draw Y-sorted props in exact sortY order
    prop_layer = next(l for l in map_data["layers"] if l["name"] == "props")
    sorted_objs = sorted(
        prop_layer["objects"],
        key=lambda o: next(p["value"] for p in o["properties"] if p["name"] == "sortY"),
    )
    for obj in sorted_objs:
        pmap = {p["name"]: p["value"] for p in obj["properties"]}
        sheet_im = images[pmap["sheet"]]
        cells = json.loads(pmap["cells"])
        ox, oy = int(obj["x"]), int(obj["y"])
        for dr, row in enumerate(cells):
            for dc, cell in enumerate(row):
                if cell is None:
                    continue
                sc, sr = cell
                t = sheet_im.crop((sc * TILE, sr * TILE, (sc + 1) * TILE, (sr + 1) * TILE))
                canvas.alpha_composite(t, (ox + dc * TILE, oy + dr * TILE))

    if scale > 1:
        canvas = canvas.resize((canvas.width * scale, canvas.height * scale), Image.NEAREST)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    print(f"Rendered map preview: {out_path} ({canvas.size})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", type=str, default=None, help="Optional PNG preview path")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    out_json = repo_root / "apps/web/public/assets/maps/coastal-town.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)

    map_data = build_map()
    out_json.write_text(json.dumps(map_data, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote Tiled JSON map: {out_json} ({os.path.getsize(out_json)} bytes)")

    if args.preview:
        render_preview(
            map_data,
            repo_root / "apps/web/public/assets/tilesets",
            Path(args.preview),
            scale=2,
        )


if __name__ == "__main__":
    main()
