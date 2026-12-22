# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10,<14"]
# ///
"""
Deterministic Tiled JSON map generator for TownSquare's Sunlit Coastal Town.
Outputs:
  - apps/web/public/assets/maps/coastal-town.json
  - Optional PNG preview if --preview <path> is passed.
"""

from __future__ import annotations

import argparse
import json
import os
import random
from pathlib import Path
from PIL import Image

W = 80
H = 60
TILE = 16

# Tileset 1: roguelike_rpg.png (57 cols x 31 rows, spacing 1)
RPG_COLS = 57
RPG_ROWS = 31
RPG_FIRST = 1

# Tileset 2: roguelike_indoors.png (26 cols x 18 rows, spacing 1)
IND_COLS = 26
IND_ROWS = 18
IND_FIRST = RPG_FIRST + RPG_COLS * RPG_ROWS  # 1768


def rpg(c: int, r: int) -> int:
    return RPG_FIRST + r * RPG_COLS + c


def ind(c: int, r: int) -> int:
    return IND_FIRST + r * IND_COLS + c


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

    def box_3x3(self, x: int, y: int, w: int, h: int, c0: int, r0: int, fn=rpg) -> None:
        """Draw a 3x3 sliceable tile pattern (e.g. rugs, ponds, fountains)."""
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                dc = 0 if xx == x else (2 if xx == x + w - 1 else 1)
                dr = 0 if yy == y else (2 if yy == y + h - 1 else 1)
                self.set(xx, yy, fn(c0 + dc, r0 + dr))


def build_map() -> dict:
    rng = random.Random(42)

    ground = Grid(W, H)
    decor = Grid(W, H)
    walls = Grid(W, H)
    furniture = Grid(W, H)
    canopy = Grid(W, H)
    collision = Grid(W, H)

    # ---- Verified tile IDs from roguelike_rpg.png ----
    GRASS_A = rpg(5, 0)
    GRASS_B = rpg(5, 1)
    DIRT_A = rpg(6, 0)
    DIRT_B = rpg(6, 1)
    STONE_PLAZA = rpg(7, 0)
    STONE_LIGHT = rpg(6, 2)
    STONE_CREAM = rpg(7, 2)
    SAND_A = rpg(8, 0)
    SAND_B = rpg(8, 1)
    WATER = rpg(0, 0)
    WATER_SHIMMER = rpg(1, 0)
    WOOD_FLOOR_A = rpg(8, 2)
    WOOD_FLOOR_B = rpg(9, 2)
    WOOD_DARK_A = rpg(8, 3)
    WOOD_PLANK = rpg(5, 2)

    # Walls (from roguelike_rpg.png)
    WALL_STONE = rpg(15, 14)       # cream stone wall
    WALL_STUDIO = rpg(22, 14)      # modern light-slate studio wall
    WALL_STUDIO_TOP = rpg(22, 12)
    WALL_WOOD = rpg(36, 14)        # warm timber wall
    WALL_WOOD_TOP = rpg(36, 12)
    WINDOW_MODERN = rpg(41, 4)
    WINDOW_CAFE = rpg(44, 2)
    FENCE_H = rpg(48, 24)
    FENCE_POST = rpg(47, 24)

    # Foliage & props (from roguelike_rpg.png)
    FLOWER_RED = rpg(3, 7)
    FLOWER_WHITE = rpg(3, 10)
    FLOWER_BLUE = rpg(3, 13)
    BUSH_A = rpg(19, 9)
    BUSH_B = rpg(20, 9)
    LILYPAD = rpg(25, 11)
    SIGNPOST = rpg(20, 0)
    CAMPFIRE = rpg(14, 8)
    LOG_SEAT = rpg(13, 8)
    BOAT = rpg(53, 15)
    COFFEE_CUP = rpg(55, 15)
    TEAPOT = rpg(54, 15)
    BOOKSHELF_L = rpg(41, 12)
    BOOKSHELF_R = rpg(42, 12)

    # Furniture (from roguelike_indoors.png)
    TABLE_ROUND = ind(7, 0)
    TABLE_L = ind(0, 0)
    TABLE_M = ind(1, 0)
    TABLE_R = ind(2, 0)
    CHAIR_DOWN = ind(0, 2)
    CHAIR_UP = ind(1, 2)
    CHAIR_RIGHT = ind(2, 2)
    CHAIR_LEFT = ind(3, 2)
    CHAIR_MOD_DOWN = ind(0, 8)
    CHAIR_MOD_UP = ind(1, 8)
    GAME_TBL_GREEN_L = ind(7, 9)
    GAME_TBL_GREEN_M = ind(8, 9)
    GAME_TBL_GREEN_R = ind(9, 9)
    GAME_TBL_ORANGE_L = ind(0, 9)
    GAME_TBL_ORANGE_M = ind(1, 9)
    GAME_TBL_ORANGE_R = ind(2, 9)
    COUNTER_L = ind(0, 12)
    COUNTER_M = ind(1, 12)
    COUNTER_R = ind(2, 12)
    PLANT_A = ind(16, 0)
    PLANT_B = ind(17, 0)
    WHITEBOARD_L = ind(19, 12)
    WHITEBOARD_M = ind(20, 12)
    WHITEBOARD_R = ind(21, 12)
    PIANO_TL = ind(23, 8)
    PIANO_TR = ind(24, 8)
    PIANO_BL = ind(23, 9)
    PIANO_BR = ind(24, 9)

    def place_tree(tx: int, ty: int, kind: int = 0) -> None:
        # Tall 2-tile trees in roguelike_rpg.png: top canopy at row 10, trunk at row 11
        col = [13, 14, 16, 18][kind % 4]
        canopy.set(tx, ty - 1, rpg(col, 10))
        furniture.set(tx, ty, rpg(col, 11))
        collision.set(tx, ty, 1)

    def place_solid(layer: Grid, x: int, y: int, gid: int) -> None:
        layer.set(x, y, gid)
        collision.set(x, y, 1)

    # ============================================================
    # 1. BASE TERRAIN: Sunlit Grass, Sandy Beach & Coastal Ocean
    # ============================================================
    for y in range(H):
        for x in range(W):
            ground.set(x, y, GRASS_A if (x + y + rng.randint(0, 2)) % 3 != 0 else GRASS_B)

    # Southeastern coastal beach + turquoise ocean
    for y in range(36, H):
        for x in range(54, W):
            dist_from_corner = (x - 54) * 0.75 + (y - 36) * 1.05
            if dist_from_corner > 15:
                ground.set(x, y, WATER_SHIMMER if (x * 7 + y * 13) % 17 == 0 else WATER)
                collision.set(x, y, 1)
            elif dist_from_corner > 7:
                ground.set(x, y, SAND_A if (x + y) % 2 == 0 else SAND_B)

    # Southern ocean border edge along bottom right
    for y in range(55, H):
        for x in range(52, W):
            ground.set(x, y, WATER_SHIMMER if (x + y) % 11 == 0 else WATER)
            collision.set(x, y, 1)

    # ============================================================
    # 2. MAIN CONNECTING STONE WALKWAYS (Wide, 4-tile corridors)
    # ============================================================
    # North-South spine from Plaza to Park/Studio junction and Arcade
    ground.fill(38, 12, 5, 36, STONE_LIGHT)
    # East-West spine from Cafe/Park across Plaza to Studio/Beach
    ground.fill(14, 28, 52, 5, STONE_LIGHT)
    # Path to Botanical Park Campfire
    ground.fill(15, 16, 4, 14, DIRT_A)
    ground.fill(18, 14, 21, 3, DIRT_A)
    # Path to Conference Hall main entrance (connects x: 57..62 to east-west spine)
    ground.fill(57, 23, 6, 5, STONE_LIGHT)
    # Path to Corner Cafe & Patio -> Arcade connector
    ground.fill(15, 33, 4, 6, STONE_LIGHT)
    ground.fill(33, 44, 6, 3, STONE_LIGHT)
    # Path to Arcade Pavilion
    ground.fill(38, 43, 18, 4, STONE_LIGHT)
    # Path to Waterfront Beach & Boardwalk
    ground.fill(56, 33, 4, 14, WOOD_PLANK)

    # ============================================================
    # 3. CENTRAL PLAZA & FOUNTAIN (x: 31..49, y: 24..36)
    # ============================================================
    ground.fill(31, 24, 19, 13, STONE_CREAM)
    # Decorative stone inner plaza border
    for x in range(31, 50):
        ground.set(x, 24, STONE_PLAZA)
        ground.set(x, 36, STONE_PLAZA)
    for y in range(24, 37):
        ground.set(31, y, STONE_PLAZA)
        ground.set(49, y, STONE_PLAZA)

    # Central 3x3 Stone Fountain (x: 39..41, y: 29..31)
    decor.box_3x3(39, 29, 3, 3, 2, 3, rpg)
    for fy in range(29, 32):
        for fx in range(39, 42):
            collision.set(fx, fy, 1)

    # Town Notice Board at (40, 25)
    place_solid(furniture, 40, 25, SIGNPOST)
    # Plaza benches & potted plants
    for bx in [34, 35, 45, 46]:
        furniture.set(bx, 27, CHAIR_DOWN)
        furniture.set(bx, 33, CHAIR_UP)
    for px, py in [(32, 25), (48, 25), (32, 35), (48, 35)]:
        place_solid(furniture, px, py, PLANT_A)

    # ============================================================
    # 4. BOTANICAL PARK & CAMPFIRE CLEARING (NW: x 2..36, y 2..22)
    # ============================================================
    # Scenic Pond (x: 4..9, y: 4..8)
    decor.box_3x3(4, 4, 6, 5, 2, 0, rpg)
    for py in range(4, 9):
        for px in range(4, 10):
            collision.set(px, py, 1)
    furniture.set(6, 6, LILYPAD)
    furniture.set(8, 5, LILYPAD)

    # Campfire Private Zone Clearing (bounds: x 11..20, y 11..18)
    ground.fill(11, 11, 10, 8, DIRT_B)
    decor.box_3x3(12, 12, 8, 6, 10, 13, rpg)  # warm amber campfire rug/clearing
    place_solid(furniture, 16, 15, CAMPFIRE)
    # Seating logs around the campfire
    for lx, ly in [(14, 15), (18, 15), (16, 13), (16, 17)]:
        furniture.set(lx, ly, LOG_SEAT)

    # Wildflower meadows & lush park trees
    for fx, fy, fl in [
        (5, 12, FLOWER_RED), (6, 13, FLOWER_WHITE), (7, 12, FLOWER_BLUE),
        (24, 6, FLOWER_WHITE), (25, 7, FLOWER_RED), (26, 6, FLOWER_BLUE),
        (28, 18, FLOWER_WHITE), (29, 19, FLOWER_RED), (8, 19, FLOWER_BLUE),
        (30, 10, FLOWER_RED), (23, 19, FLOWER_WHITE),
    ]:
        decor.set(fx, fy, fl)

    park_trees = [
        (3, 3, 0), (11, 4, 2), (14, 5, 0), (19, 4, 1), (22, 6, 2),
        (27, 4, 0), (31, 5, 3), (34, 7, 2), (4, 15, 0), (6, 18, 1),
        (9, 21, 2), (24, 11, 0), (28, 12, 1), (32, 19, 2), (25, 20, 3),
        (3, 21, 0), (12, 21, 1),
    ]
    for tx, ty, kind in park_trees:
        place_tree(tx, ty, kind)

    for bx, by in [(10, 8), (22, 9), (26, 18), (7, 16)]:
        place_solid(furniture, bx, by, BUSH_A if (bx + by) % 2 == 0 else BUSH_B)

    # ============================================================
    # 5. THE STUDIO & CONFERENCE HALL (NE: x 45..75, y 3..23)
    # ============================================================
    ground.fill(46, 4, 29, 19, STONE_LIGHT)

    # Outer modern studio walls
    for x in range(45, 76):
        place_solid(walls, x, 3, WALL_STUDIO_TOP)
        place_solid(walls, x, 4, WINDOW_MODERN if x % 3 == 0 and 48 <= x <= 72 else WALL_STUDIO)
        # Bottom wall with wide 6-tile main entrance (x: 57..62)
        if not (57 <= x <= 62):
            place_solid(walls, x, 23, WALL_STUDIO)
    for y in range(4, 24):
        place_solid(walls, 45, y, WALL_STUDIO)
        place_solid(walls, 75, y, WALL_STUDIO)

    # Main Stage Podium Broadcast Zone (bounds: x 56..63, y 6..9)
    decor.box_3x3(56, 6, 8, 4, 10, 7, rpg)  # teal broadcast stage carpet
    place_solid(furniture, 60, 7, TABLE_M)   # speaker podium desk
    place_solid(furniture, 57, 6, PLANT_B)
    place_solid(furniture, 62, 6, PLANT_B)

    # Studio Whiteboard / Pictionary Wall (x: 59..61, y: 11)
    furniture.set(59, 11, WHITEBOARD_L)
    furniture.set(60, 11, WHITEBOARD_M)
    furniture.set(61, 11, WHITEBOARD_R)
    for wx in (59, 60, 61):
        collision.set(wx, 11, 1)

    # Audience seating facing the stage
    for ax in [57, 58, 61, 62]:
        furniture.set(ax, 14, CHAIR_MOD_UP)

    # Glass Breakout Room A (bounds: x 47..55, y 16..22)
    decor.box_3x3(47, 16, 9, 7, 10, 16, rpg)
    for x in range(46, 56):
        if x not in (51, 52):  # 2-tile doorway
            place_solid(walls, x, 15, WINDOW_MODERN)
    for y in range(16, 23):
        place_solid(walls, 56, y, WINDOW_MODERN)
    place_solid(furniture, 50, 19, TABLE_L)
    place_solid(furniture, 51, 19, TABLE_M)
    place_solid(furniture, 52, 19, TABLE_R)
    furniture.set(50, 18, CHAIR_MOD_DOWN)
    furniture.set(52, 18, CHAIR_MOD_DOWN)
    furniture.set(50, 20, CHAIR_MOD_UP)
    furniture.set(52, 20, CHAIR_MOD_UP)
    place_solid(furniture, 47, 16, PLANT_A)

    # Glass Breakout Room B (bounds: x 64..72, y 16..22)
    decor.box_3x3(64, 16, 9, 7, 10, 16, rpg)
    for x in range(64, 75):
        if x not in (68, 69):  # 2-tile doorway
            place_solid(walls, x, 15, WINDOW_MODERN)
    for y in range(16, 23):
        place_solid(walls, 63, y, WINDOW_MODERN)
    place_solid(furniture, 67, 19, TABLE_L)
    place_solid(furniture, 68, 19, TABLE_M)
    place_solid(furniture, 69, 19, TABLE_R)
    furniture.set(67, 18, CHAIR_MOD_DOWN)
    furniture.set(69, 18, CHAIR_MOD_DOWN)
    furniture.set(67, 20, CHAIR_MOD_UP)
    furniture.set(69, 20, CHAIR_MOD_UP)
    place_solid(furniture, 73, 16, PLANT_A)

    # Studio corner bookshelves
    place_solid(furniture, 47, 6, BOOKSHELF_L)
    place_solid(furniture, 48, 6, BOOKSHELF_R)
    place_solid(furniture, 72, 6, BOOKSHELF_L)
    place_solid(furniture, 73, 6, BOOKSHELF_R)

    # ============================================================
    # 6. COZY CORNER CAFE & PATIO (SW: x 5..31, y 36..54)
    # ============================================================
    # Warm timber cafe interior (x: 6..26, y: 37..52)
    for y in range(37, 53):
        for x in range(6, 27):
            ground.set(x, y, WOOD_FLOOR_A if (x + y) % 2 == 0 else WOOD_FLOOR_B)

    # Timber walls with wide entrances (North entrance x: 15..18, East patio doorway y: 44..47)
    for x in range(6, 27):
        if not (15 <= x <= 18):
            place_solid(walls, x, 37, WINDOW_CAFE if x % 3 == 0 else WALL_WOOD)
        place_solid(walls, x, 52, WALL_WOOD)
    for y in range(37, 53):
        place_solid(walls, 6, y, WALL_WOOD)
        if not (44 <= y <= 47):
            place_solid(walls, 26, y, WALL_WOOD)

    # Cafe Booth 1 (Private Zone: x 8..14, y 39..44)
    decor.box_3x3(8, 39, 7, 6, 10, 19, rpg)
    place_solid(furniture, 11, 41, TABLE_ROUND)
    furniture.set(10, 41, CHAIR_RIGHT)
    furniture.set(12, 41, CHAIR_LEFT)
    furniture.set(11, 40, CHAIR_DOWN)
    furniture.set(11, 42, CHAIR_UP)

    # Cafe Booth 2 (Private Zone: x 18..24, y 39..44)
    decor.box_3x3(18, 39, 7, 6, 10, 19, rpg)
    place_solid(furniture, 21, 41, TABLE_ROUND)
    furniture.set(20, 41, CHAIR_RIGHT)
    furniture.set(22, 41, CHAIR_LEFT)
    furniture.set(21, 40, CHAIR_DOWN)
    furniture.set(21, 42, CHAIR_UP)

    # Espresso Counter Bar along south wall
    place_solid(furniture, 9, 49, COUNTER_L)
    for cx in range(10, 16):
        place_solid(furniture, cx, 49, COUNTER_M)
    place_solid(furniture, 16, 49, COUNTER_R)
    canopy.set(11, 49, TEAPOT)
    canopy.set(13, 49, COFFEE_CUP)
    canopy.set(14, 49, COFFEE_CUP)

    # Grand Piano in Cafe corner
    place_solid(furniture, 22, 48, PIANO_TL)
    place_solid(furniture, 23, 48, PIANO_TR)
    place_solid(furniture, 22, 49, PIANO_BL)
    place_solid(furniture, 23, 49, PIANO_BR)
    place_solid(furniture, 7, 38, PLANT_B)
    place_solid(furniture, 25, 38, PLANT_B)

    # Sunlit Outdoor Cafe Patio (x: 27..32, y: 41..50) + Connect 4 Table
    ground.fill(27, 41, 6, 10, STONE_CREAM)
    place_solid(furniture, 28, 45, GAME_TBL_ORANGE_L)
    place_solid(furniture, 29, 45, GAME_TBL_ORANGE_M)
    place_solid(furniture, 30, 45, GAME_TBL_ORANGE_R)
    furniture.set(29, 44, CHAIR_DOWN)
    furniture.set(29, 46, CHAIR_UP)

    # ============================================================
    # 7. ARCADE PAVILION (S-Center: x 42..55, y 40..51)
    # ============================================================
    ground.fill(42, 40, 14, 11, WOOD_DARK_A)
    decor.box_3x3(43, 41, 12, 9, 10, 10, rpg)  # cozy green pavilion courtyard carpet

    # Tic-Tac-Toe Game Table at (46, 44)
    place_solid(furniture, 45, 44, GAME_TBL_GREEN_L)
    place_solid(furniture, 46, 44, GAME_TBL_GREEN_M)
    place_solid(furniture, 47, 44, GAME_TBL_GREEN_R)
    furniture.set(46, 43, CHAIR_DOWN)
    furniture.set(46, 45, CHAIR_UP)

    # Courtyard Sketch / Pictionary Table at (52, 44)
    place_solid(furniture, 51, 44, WHITEBOARD_L)
    place_solid(furniture, 52, 44, WHITEBOARD_M)
    place_solid(furniture, 53, 44, WHITEBOARD_R)
    furniture.set(52, 46, CHAIR_UP)

    # Corner plants framing the pavilion
    for px, py in [(42, 40), (55, 40), (42, 50), (55, 50)]:
        place_solid(furniture, px, py, PLANT_A)

    # ============================================================
    # 8. WATERFRONT BOARDWALK & OCEAN PIER (SE: x 58..75, y 45..56)
    # ============================================================
    # Wooden pier jutting out over the ocean water (clear water collision on pier!)
    for y in range(46, 51):
        for x in range(58, 70):
            ground.set(x, y, WOOD_PLANK)
            collision.set(x, y, 0)

    # Pier End Lounge Deck (Private Zone: x 64..73, y 50..55)
    for y in range(50, 56):
        for x in range(64, 74):
            ground.set(x, y, WOOD_FLOOR_A if (x + y) % 2 == 0 else WOOD_FLOOR_B)
            collision.set(x, y, 0)
    decor.box_3x3(65, 51, 8, 4, 10, 22, rpg)  # coastal teal deck rug

    # Pier railings on the north edge of walkway
    for x in range(60, 70):
        place_solid(walls, x, 46, FENCE_H)
    place_solid(walls, 73, 50, FENCE_POST)
    place_solid(walls, 73, 55, FENCE_POST)

    # Boardwalk RPS Showdown Table at (69, 52)
    place_solid(furniture, 68, 52, GAME_TBL_ORANGE_L)
    place_solid(furniture, 69, 52, GAME_TBL_ORANGE_M)
    place_solid(furniture, 70, 52, GAME_TBL_ORANGE_R)
    furniture.set(69, 51, CHAIR_DOWN)
    furniture.set(69, 53, CHAIR_UP)

    # Moored rowboat floating next to the pier
    furniture.set(75, 51, BOAT)

    # Perimeter coastal trees framing outer edges
    for tx, ty, kind in [
        (3, 30, 0), (4, 34, 2), (3, 44, 1), (4, 55, 0),
        (14, 56, 2), (24, 56, 0), (35, 55, 1), (45, 55, 2),
        (76, 27, 0), (74, 31, 1), (77, 34, 2),
    ]:
        place_tree(tx, ty, kind)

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
        "tilesets": [
            {
                "columns": RPG_COLS,
                "firstgid": RPG_FIRST,
                "image": "../tilesets/roguelike_rpg.png",
                "imageheight": 526,
                "imagewidth": 968,
                "margin": 0,
                "name": "roguelike_rpg",
                "spacing": 1,
                "tilecount": RPG_COLS * RPG_ROWS,
                "tileheight": TILE,
                "tilewidth": TILE,
            },
            {
                "columns": IND_COLS,
                "firstgid": IND_FIRST,
                "image": "../tilesets/roguelike_indoors.png",
                "imageheight": 305,
                "imagewidth": 457,
                "margin": 0,
                "name": "roguelike_indoors",
                "spacing": 1,
                "tilecount": IND_COLS * IND_ROWS,
                "tileheight": TILE,
                "tilewidth": TILE,
            },
        ],
        "layers": [
            make_tile_layer(1, "ground", ground),
            make_tile_layer(2, "decor", decor),
            make_tile_layer(3, "walls", walls),
            make_tile_layer(4, "furniture", furniture),
            make_tile_layer(5, "canopy", canopy),
            make_tile_layer(6, "collision", collision, visible=False),
        ],
    }


def render_preview(map_data: dict, tilesets_dir: Path, out_path: Path) -> None:
    rpg_im = Image.open(tilesets_dir / "roguelike_rpg.png").convert("RGBA")
    ind_im = Image.open(tilesets_dir / "roguelike_indoors.png").convert("RGBA")

    canvas = Image.new("RGBA", (W * TILE, H * TILE), (40, 50, 60, 255))

    def get_tile(gid: int) -> Image.Image | None:
        if gid <= 0:
            return None
        if gid < IND_FIRST:
            idx = gid - RPG_FIRST
            c = idx % RPG_COLS
            r = idx // RPG_COLS
            x0, y0 = c * (TILE + 1), r * (TILE + 1)
            return rpg_im.crop((x0, y0, x0 + TILE, y0 + TILE))
        idx = gid - IND_FIRST
        c = idx % IND_COLS
        r = idx // IND_COLS
        x0, y0 = c * (TILE + 1), r * (TILE + 1)
        return ind_im.crop((x0, y0, x0 + TILE, y0 + TILE))

    for layer in map_data["layers"]:
        if not layer["visible"]:
            continue
        data = layer["data"]
        for y in range(H):
            for x in range(W):
                gid = data[y * W + x]
                if gid:
                    tile = get_tile(gid)
                    if tile:
                        canvas.alpha_composite(tile, (x * TILE, y * TILE))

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
        )


if __name__ == "__main__":
    main()
