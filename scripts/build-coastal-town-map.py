# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10,<14"]
# ///
"""
Deterministic Tiled JSON map generator for TownSquare's compact, lush 52x38
Sunlit Coastal Village & Campus using the CC0 Ninja Adventure asset family.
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
    ("interior_wall", "interior_wall.png", 10, 11),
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
    walls = Grid(W, H)
    furniture = Grid(W, H)
    canopy = Grid(W, H)
    collision = Grid(W, H)

    def place_solid(layer: Grid, x: int, y: int, gid: int) -> None:
        layer.set(x, y, gid)
        collision.set(x, y, 1)

    def place_big_tree(cx: int, base_y: int, variant: str = "green") -> None:
        """3x3 richly shaded tree: top 2 rows in canopy (player walks behind), trunk at (cx, base_y)."""
        c0 = {"sakura": 0, "green": 3, "autumn": 9}[variant]
        for dr in range(2):
            for dc in range(3):
                canopy.set(cx - 1 + dc, base_y - 2 + dr, tid("nature", c0 + dc, 18 + dr))
        # Bottom row: trunk center solid, sides decorative roots
        furniture.set(cx - 1, base_y, tid("nature", c0, 20))
        place_solid(furniture, cx, base_y, tid("nature", c0 + 1, 20))
        furniture.set(cx + 1, base_y, tid("nature", c0 + 2, 20))

    def place_med_tree(lx: int, base_y: int, variant: str = "pine") -> None:
        """2x2 shaded tree from nature.png row 0..1."""
        c0 = {"green": 0, "pine": 2, "sakura": 14}[variant]
        canopy.set(lx, base_y - 1, tid("nature", c0, 0))
        canopy.set(lx + 1, base_y - 1, tid("nature", c0 + 1, 0))
        place_solid(furniture, lx, base_y, tid("nature", c0, 1))
        place_solid(furniture, lx + 1, base_y, tid("nature", c0 + 1, 1))

    def place_plant(x: int, y: int) -> None:
        canopy.set(x, y - 1, tid("elements", 0, 7))
        place_solid(furniture, x, y, tid("elements", 0, 8))

    def place_lantern(x: int, y: int) -> None:
        canopy.set(x, y - 1, tid("elements", 6, 3))
        place_solid(furniture, x, y, tid("elements", 6, 4))

    def place_bookshelf(x: int, y: int, wide: bool = False) -> None:
        if wide:
            canopy.set(x, y - 1, tid("elements", 8, 7))
            canopy.set(x + 1, y - 1, tid("elements", 9, 7))
            place_solid(furniture, x, y, tid("elements", 8, 8))
            place_solid(furniture, x + 1, y, tid("elements", 9, 8))
        else:
            canopy.set(x, y - 1, tid("elements", 3, 7))
            place_solid(furniture, x, y, tid("elements", 3, 8))

    def draw_room_walls(
        x: int, y: int, w: int, h: int, style: str, openings: list[tuple[int, int]]
    ) -> None:
        c0, r0 = {"cream": (0, 0), "terracotta": (5, 0), "sage": (5, 6)}[style]
        open_set = set(openings)
        for xx in range(x, x + w):
            if (xx, y) not in open_set:
                g = tid("interior_wall", c0, r0) if xx == x else (
                    tid("interior_wall", c0 + 4, r0) if xx == x + w - 1 else tid("interior_wall", c0 + 1, r0)
                )
                place_solid(walls, xx, y, g)
            if (xx, y + h - 1) not in open_set:
                g = tid("interior_wall", c0, r0 + 4) if xx == x else (
                    tid("interior_wall", c0 + 4, r0 + 4) if xx == x + w - 1 else tid("interior_wall", c0 + 1, r0 + 4)
                )
                place_solid(walls, xx, y + h - 1, g)
        for yy in range(y + 1, y + h - 1):
            if (x, yy) not in open_set:
                place_solid(walls, x, yy, tid("interior_wall", c0, r0 + 1))
            if (x + w - 1, yy) not in open_set:
                place_solid(walls, x + w - 1, yy, tid("interior_wall", c0 + 4, r0 + 1))

    # ============================================================
    # 1. BASE LUSH GRASS WITH NATURAL TEXTURE VARIATION
    # ============================================================
    grass_tiles = [tid("floor", 0, 12), tid("floor", 0, 12), tid("floor", 1, 12), tid("floor", 2, 12), tid("floor", 3, 12)]
    for y in range(H):
        for x in range(W):
            ground.set(x, y, rng.choice(grass_tiles))
            if rng.random() < 0.08:
                decor.set(x, y, tid("floor_detail", rng.randint(0, 7), 2))

    # ============================================================
    # 2. SOUTHEASTERN GOLDEN SAND BEACH & TURQUOISE OCEAN
    # ============================================================
    # Warm golden beach zone (x: 34..51, y: 20..37)
    ground.box_3x3(34, 21, 18, 17, "floor", 0, 0)
    for y in range(22, 37):
        for x in range(35, 51):
            if rng.random() < 0.12:
                decor.set(x, y, tid("floor_detail", rng.choice([2, 3, 4]), 0))
            else:
                decor.set(x, y, 0)

    # Turquoise coastal ocean with rounded sand-foam shoreline (x: 39..51, y: 26..37)
    ground.box_3x3(39, 26, 13, 12, "water", 0, 0)
    for y in range(26, H):
        for x in range(39, W):
            collision.set(x, y, 1)
            decor.set(x, y, 0)
    # Sparkling water accents & swimming fish
    decor.set(49, 28, tid("water", 11, 2))
    decor.set(41, 35, tid("water", 11, 4))
    decor.set(49, 35, tid("water", 11, 3))
    decor.set(47, 27, tid("water", 11, 1))

    # ============================================================
    # 3. CONNECTING BORDERED DIRT TRAILS & STONE WALKWAYS
    # ============================================================
    # Warm grass-bordered dirt trail from Park to Plaza & Cafe
    ground.box_3x3(10, 13, 3, 11, "floor", 0, 7)
    ground.box_3x3(12, 17, 7, 3, "floor", 0, 7)
    # Stone courtyard walkway from Plaza east to Beach & north to Conference Hall
    ground.box_3x3(23, 10, 5, 16, "interior_floor", 0, 12)
    ground.box_3x3(33, 18, 11, 4, "interior_floor", 0, 12)
    # Clear grass tufts on walkways
    for y in range(10, 26):
        for x in range(23, 28):
            decor.set(x, y, 0)
    for y in range(17, 24):
        for x in range(10, 44):
            decor.set(x, y, 0)

    # ============================================================
    # 4. CENTRAL TOWN PLAZA (x: 18..33, y: 14..24)
    # ============================================================
    ground.box_3x3(18, 14, 16, 11, "interior_floor", 0, 0)
    for y in range(14, 25):
        for x in range(18, 34):
            decor.set(x, y, 0)

    # Central sparkling turquoise fountain pond (x: 24..27, y: 17..19)
    decor.box_3x3(24, 17, 4, 3, "water", 0, 6)
    for fy in range(17, 20):
        for fx in range(24, 28):
            collision.set(fx, fy, 1)
    furniture.set(25, 18, tid("water", 11, 3))  # lilypad in fountain
    furniture.set(26, 18, tid("water", 11, 2))  # shimmer

    # Town Notice Board at (25, 15) + Welcome Signpost at (26, 15)
    place_solid(furniture, 25, 15, tid("elements", 1, 2))
    place_solid(furniture, 26, 15, tid("elements", 0, 2))

    # Cozy Plaza Benches, Lanterns & Potted Plants framing the square
    for bx in (20, 21, 30, 31):
        furniture.set(bx, 16, tid("elements", 5, 7))
        furniture.set(bx, 22, tid("elements", 5, 7))
    for lx, ly in [(19, 15), (32, 15), (19, 23), (32, 23)]:
        place_lantern(lx, ly)
    for px, py in [(22, 15), (29, 15), (22, 23), (29, 23)]:
        place_plant(px, py)

    # ============================================================
    # 5. SAKURA BOTANICAL PARK & CAMPFIRE GROVE (NW: x 1..18, y 1..16)
    # ============================================================
    # Scenic Rounded Park Pond (x: 2..6, y: 2..5)
    decor.box_3x3(2, 2, 5, 4, "water", 0, 6)
    for py in range(2, 6):
        for px in range(2, 7):
            collision.set(px, py, 1)
    furniture.set(3, 3, tid("water", 11, 3))
    furniture.set(5, 4, tid("water", 11, 4))

    # Campfire Grove Private Zone (bounds: x 8..14, y 8..13)
    ground.box_3x3(8, 8, 7, 6, "floor", 0, 7)
    for y in range(8, 14):
        for x in range(8, 15):
            decor.set(x, y, 0)
    # Glowing firepit at (11, 11) + log seats around it
    place_solid(furniture, 11, 11, tid("elements", 4, 1))
    canopy.set(11, 11, tid("elements", 7, 10))
    for sx, sy in [(9, 11), (13, 11), (11, 9), (11, 13)]:
        furniture.set(sx, sy, tid("nature", 4, 8))  # tree stump seat
    furniture.set(13, 9, tid("nature", 5, 8))      # firewood log

    # Lush Sakura, Emerald & Autumn 3x3 trees framing the park
    place_big_tree(9, 4, "sakura")
    place_big_tree(15, 5, "green")
    place_big_tree(4, 10, "sakura")
    place_big_tree(4, 15, "autumn")
    place_med_tree(16, 10, "pine")
    place_med_tree(1, 19, "green")

    # Wildflower clusters (sunflowers, daisies, tulips)
    for fx, fy, fc in [
        (7, 5, 0), (8, 6, 6), (6, 8, 3), (7, 12, 1), (15, 13, 0),
        (16, 7, 3), (3, 7, 6), (13, 6, 1), (6, 16, 0),
    ]:
        decor.set(fx, fy, tid("nature", fc, 11))

    # Charming scenic village cottages tucked along the northern park ridge
    for r in range(3):
        for c in range(4):
            if r == 0:
                canopy.set(20 + c, 2 + r, tid("house", c, r))
            else:
                place_solid(furniture, 20 + c, 2 + r, tid("house", c, r))
    for r in range(3):
        for c in range(4):
            if r == 0:
                canopy.set(26 + c, 2 + r, tid("house", 12 + c, r))
            else:
                place_solid(furniture, 26 + c, 2 + r, tid("house", 12 + c, r))
    place_big_tree(25, 8, "sakura")
    place_med_tree(30, 7, "green")

    # ============================================================
    # 6. THE CONFERENCE HALL & STUDIO (NE: x 33..50, y 2..18)
    # ============================================================
    ground.box_3x3(33, 2, 18, 17, "interior_floor", 0, 0)
    for y in range(2, 19):
        for x in range(33, 51):
            decor.set(x, y, 0)

    # Cream rounded interior walls with wide 4-tile south grand entrance (x: 40..43, y: 18)
    studio_openings = [(x, 18) for x in range(40, 44)]
    draw_room_walls(33, 2, 18, 17, "cream", studio_openings)
    # Decorative banners flanking the stage
    furniture.set(35, 3, tid("house", 24, 20))
    furniture.set(48, 3, tid("house", 24, 20))

    # Main Stage Podium Broadcast Zone (bounds: x 38..44, y 4..7)
    decor.box_3x3(38, 4, 7, 4, "interior_floor", 11, 0)
    place_solid(furniture, 41, 5, tid("elements", 10, 0))  # speaker podium desk
    place_plant(38, 4)
    place_plant(44, 4)
    # Whiteboard / Pictionary station at (40..42, 8)
    place_solid(furniture, 40, 8, tid("elements", 11, 1))
    place_solid(furniture, 41, 8, tid("elements", 12, 1))
    place_solid(furniture, 42, 8, tid("elements", 13, 1))
    # Audience seating facing stage
    for ax in (39, 40, 42, 43):
        furniture.set(ax, 10, tid("elements", 5, 7))

    # Breakout Room A (Private Zone: x 34..39, y 12..16)
    decor.box_3x3(34, 12, 6, 5, "interior_floor", 11, 6)
    place_solid(furniture, 36, 14, tid("elements", 11, 1))
    place_solid(furniture, 37, 14, tid("elements", 13, 1))
    furniture.set(36, 13, tid("elements", 5, 7))
    furniture.set(37, 13, tid("elements", 5, 7))
    furniture.set(36, 15, tid("elements", 5, 7))
    furniture.set(37, 15, tid("elements", 5, 7))
    place_bookshelf(34, 12, wide=False)

    # Breakout Room B (Private Zone: x 43..48, y 12..16)
    decor.box_3x3(43, 12, 6, 5, "interior_floor", 11, 6)
    place_solid(furniture, 45, 14, tid("elements", 11, 1))
    place_solid(furniture, 46, 14, tid("elements", 13, 1))
    furniture.set(45, 13, tid("elements", 5, 7))
    furniture.set(46, 13, tid("elements", 5, 7))
    furniture.set(45, 15, tid("elements", 5, 7))
    furniture.set(46, 15, tid("elements", 5, 7))
    place_bookshelf(48, 12, wide=False)

    # Studio wall bookshelves
    place_bookshelf(35, 5, wide=True)
    place_bookshelf(46, 5, wide=True)

    # ============================================================
    # 7. COZY CORNER CAFE & SUNLIT PATIO (SW: x 2..20, y 22..36)
    # ============================================================
    # Warm golden hardwood interior (x: 3..17, y: 23..35)
    ground.box_3x3(3, 23, 15, 13, "interior_floor", 0, 6)
    for y in range(23, 36):
        for x in range(3, 18):
            decor.set(x, y, 0)

    # Terracotta walls with wide North entrance (x: 9..12, y: 23) & East patio doorway (x: 17, y: 29..31)
    cafe_openings = [(x, 23) for x in range(9, 13)] + [(17, y) for y in range(29, 32)]
    draw_room_walls(3, 23, 15, 13, "terracotta", cafe_openings)
    # Hanging curtains along top wall
    furniture.set(5, 23, tid("elements", 9, 9))
    furniture.set(14, 23, tid("elements", 9, 9))

    # Cafe Booth 1 (Private Zone: x 4..9, y 24..28)
    decor.box_3x3(4, 24, 6, 5, "interior_floor", 11, 0)
    place_solid(furniture, 6, 26, tid("elements", 11, 1))
    place_solid(furniture, 7, 26, tid("elements", 13, 1))
    furniture.set(6, 25, tid("elements", 5, 7))
    furniture.set(7, 25, tid("elements", 5, 7))
    furniture.set(6, 27, tid("elements", 5, 7))
    furniture.set(7, 27, tid("elements", 5, 7))

    # Cafe Booth 2 (Private Zone: x 11..16, y 24..28)
    decor.box_3x3(11, 24, 6, 5, "interior_floor", 11, 0)
    place_solid(furniture, 13, 26, tid("elements", 11, 1))
    place_solid(furniture, 14, 26, tid("elements", 13, 1))
    furniture.set(13, 25, tid("elements", 5, 7))
    furniture.set(14, 25, tid("elements", 5, 7))
    furniture.set(13, 27, tid("elements", 5, 7))
    furniture.set(14, 27, tid("elements", 5, 7))

    # Cozy Tea & Espresso Counter along south wall (x: 5..11, y: 33)
    for cx in range(5, 12):
        place_solid(furniture, cx, 33, tid("elements", 2 + (cx % 3), 10))
    canopy.set(7, 33, tid("house", 31, 10))   # tea pot
    canopy.set(9, 33, tid("house", 32, 10))   # kettle
    place_bookshelf(14, 33, wide=True)
    place_plant(4, 32)

    # Sunlit Outdoor Cobblestone Patio (x: 18..21, y: 27..34) + Connect 4 Table
    ground.box_3x3(18, 27, 4, 8, "interior_floor", 0, 12)
    for y in range(27, 35):
        for x in range(18, 22):
            decor.set(x, y, 0)
    # Market awning above patio
    canopy.set(18, 27, tid("house", 16, 16))
    canopy.set(19, 27, tid("house", 17, 16))
    canopy.set(20, 27, tid("house", 18, 16))
    place_solid(furniture, 19, 30, tid("elements", 12, 1))  # Connect 4 table
    furniture.set(19, 29, tid("elements", 5, 7))
    furniture.set(19, 31, tid("elements", 5, 7))

    # ============================================================
    # 8. ARCADE COURTYARD PAVILION (S-Center: x 22..33, y 26..35)
    # ============================================================
    ground.box_3x3(22, 26, 12, 10, "interior_floor", 11, 6)
    for y in range(26, 36):
        for x in range(22, 34):
            decor.set(x, y, 0)

    # Decorative corner lanterns, bookshelves & festival banners
    place_lantern(22, 26)
    place_lantern(33, 26)
    place_plant(22, 35)
    place_plant(33, 35)
    place_plant(27, 35)
    place_plant(28, 35)
    furniture.set(27, 26, tid("house", 26, 20))
    furniture.set(28, 26, tid("house", 27, 20))
    decor.box_3x3(23, 28, 5, 5, "interior_floor", 11, 0)
    decor.box_3x3(28, 28, 5, 5, "interior_floor", 11, 0)

    # Tic-Tac-Toe Table at (25, 30)
    place_solid(furniture, 24, 30, tid("elements", 11, 1))
    place_solid(furniture, 25, 30, tid("elements", 12, 1))
    place_solid(furniture, 26, 30, tid("elements", 13, 1))
    furniture.set(25, 29, tid("elements", 5, 7))
    furniture.set(25, 31, tid("elements", 5, 7))

    # Courtyard Sketch / Pictionary Board at (30, 30)
    place_solid(furniture, 29, 30, tid("elements", 11, 1))
    place_solid(furniture, 30, 30, tid("elements", 12, 1))
    place_solid(furniture, 31, 30, tid("elements", 13, 1))
    furniture.set(30, 29, tid("elements", 5, 7))
    furniture.set(30, 31, tid("elements", 5, 7))

    # ============================================================
    # 9. WATERFRONT BOARDWALK & OCEAN PIER (SE: x 35..48, y 28..35)
    # ============================================================
    # Wooden boardwalk approach across sand to pier (x: 35..40, y: 30..32)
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
    decor.box_3x3(41, 30, 6, 4, "interior_floor", 11, 0)  # warm sunlit deck rug

    # Boardwalk RPS Showdown Table at (44, 32)
    place_solid(furniture, 43, 32, tid("elements", 11, 1))
    place_solid(furniture, 44, 32, tid("elements", 12, 1))
    place_solid(furniture, 45, 32, tid("elements", 13, 1))
    furniture.set(44, 31, tid("elements", 5, 7))
    furniture.set(44, 33, tid("elements", 5, 7))
    place_lantern(40, 29)
    place_lantern(47, 29)

    # Charming wooden rowboat moored beside the ocean pier!
    furniture.set(49, 31, tid("water", 26, 0))
    furniture.set(50, 31, tid("water", 27, 0))

    # Lush perimeter trees framing southern & western borders so there is zero barren edge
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

    tilesets_json = []
    for name, filename, cols, rows in TILESET_SPECS:
        tilesets_json.append(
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
        )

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
        "nextlayerid": 7,
        "nextobjectid": 1,
        "tilesets": tilesets_json,
        "layers": [
            make_tile_layer(1, "ground", ground),
            make_tile_layer(2, "decor", decor),
            make_tile_layer(3, "walls", walls),
            make_tile_layer(4, "furniture", furniture),
            make_tile_layer(5, "canopy", canopy),
            make_tile_layer(6, "collision", collision, visible=False),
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
        if not layer["visible"]:
            continue
        data = layer["data"]
        for y in range(H):
            for x in range(W):
                gid = data[y * W + x]
                if gid:
                    t = get_tile(gid)
                    if t:
                        canvas.alpha_composite(t, (x * TILE, y * TILE))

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
