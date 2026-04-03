from dataclasses import dataclass, field
from typing import Dict, Optional

import pexl.utils.excel as pexl

from .elements import (
    Building2D,
    Storey2D,
    Space2D,
    VerticalBoundary2D,
    HorizontalBoundary2D,
    Opening2D,
    Equipment2D,
    GroundProfile2D,
)

@dataclass
class DistrictSection2D:
    """
    Semantic 2D district cross-section.

    Built from Scenario-derived semantics, but not yet a pygame/render view.
    Can be used for:
    - abstract text rendering
    - schematic diagrams
    - later geometric view generation
    """
    buildings: list[Building2D] = field(default_factory=list)
    ground: GroundProfile2D | None = None

    building_index: Dict[str, Building2D] = field(init=False, default_factory=dict)
    storey_index: Dict[str, Storey2D] = field(init=False, default_factory=dict)
    space_index: Dict[str, Space2D] = field(init=False, default_factory=dict)

    def __post_init__(self):
        self.building_index = {b.id: b for b in self.buildings}

        self.storey_index = {}
        self.space_index = {}

        for building in self.buildings:
            for storey in building.storeys:
                self.storey_index[storey.id] = storey
                for space in storey.spaces:
                    self.space_index[space.id] = space

    def get_building(self, building_id: str) -> Optional[Building2D]:
        return self.building_index.get(building_id)

    def get_storey(self, storey_id: str) -> Optional[Storey2D]:
        return self.storey_index.get(storey_id)

    def get_space(self, space_id: str) -> Optional[Space2D]:
        return self.space_index.get(space_id)

    def all_storeys(self) -> list[Storey2D]:
        result: list[Storey2D] = []
        for building in self.buildings:
            result.extend(building.storeys)
        return result

    def all_spaces(self) -> list[Space2D]:
        result: list[Space2D] = []
        for storey in self.all_storeys():
            result.extend(storey.spaces)
        return result

    def all_vertical_boundaries(self) -> list[VerticalBoundary2D]:
        result: list[VerticalBoundary2D] = []
        for storey in self.all_storeys():
            result.extend(storey.vertical_boundaries)
        return result

    def all_horizontal_boundaries(self) -> list[HorizontalBoundary2D]:
        result: list[HorizontalBoundary2D] = []
        for storey in self.all_storeys():
            result.extend(storey.horizontal_boundaries)
        return result

    def all_openings(self) -> list[Opening2D]:
        result: list[Opening2D] = []
        for storey in self.all_storeys():
            result.extend(storey.openings)
        return result

    def all_equipment(self) -> list[Equipment2D]:
        result: list[Equipment2D] = []
        for storey in self.all_storeys():
            result.extend(storey.equipment)
        return result
    
    def __repr__(self) -> str:
        if not self.buildings:
            return "<empty DistrictSection2D>"

        lines = ["DistrictSection2D", ""]

        sym = {
            "residential": "R",
            "office": "c",
            "schoolprim": "P",
            "schoolsec": "S",
            "retailfood": "F",
            "retailother": "T",
            "other": " o",
        }

        # --- configurable characters / scaling ---------------------------------
        total_width_chars = 100   # target total width of the printed plot in characters
        wall_vertical = "|"
        wall_horizontal = "-"
        wall_corner = "+"
        ground_char = "#"

        # --- helpers ------------------------------------------------------------
        def building_footprint_width(b) -> int:
            """Width of the building footprint in plot tiles."""
            if b.storeys:
                return len(b.storeys[0].spaces)
            return 0

        def scale_pos(x: int, src_width: int, dst_width: int) -> int:
            """Map a tile coordinate x from src_width to dst_width."""
            if src_width <= 0:
                return 0
            return round(x * dst_width / src_width)

        # --- plot / building widths --------------------------------------------
        plot_width_tiles = max(1, int(self.ground.tiles))
        plot_width_chars = max(10, total_width_chars - 2)  # leave room for outer box chars
        max_storeys = max(len(b.storeys) for b in self.buildings)

        footprints_tiles = [building_footprint_width(b) for b in self.buildings]
        total_building_width_tiles = sum(footprints_tiles)

        n_buildings = len(self.buildings)
        n_gaps = n_buildings + 1
        free_width_tiles = max(0, plot_width_tiles - total_building_width_tiles)

        base_gap, remainder = divmod(free_width_tiles, n_gaps)
        gaps_tiles = [base_gap + (1 if i < remainder else 0) for i in range(n_gaps)]

        starts_tiles = []
        x = gaps_tiles[0]
        for i, fp in enumerate(footprints_tiles):
            starts_tiles.append(x)
            x += fp + gaps_tiles[i + 1]

        canvas_width = total_width_chars

        # --- render storeys top -> bottom --------------------------------------
        for s in reversed(range(max_storeys)):
            sep = [" "] * canvas_width
            row = [" "] * canvas_width

            for b_idx, b in enumerate(self.buildings):
                if s >= len(b.storeys):
                    continue

                storey = b.storeys[s]
                cells = [
                    sym.get(space.usage.key, "?") if space.usage else " "
                    for space in storey.spaces
                ]

                storey_width_tiles = len(cells)
                footprint_tiles = footprints_tiles[b_idx]

                # center narrower storeys on the building footprint in tile space
                inner_x_tiles = starts_tiles[b_idx] + max(0, (footprint_tiles - storey_width_tiles) // 2)

                # scale footprint and storey position into character space
                left_inner = scale_pos(inner_x_tiles, plot_width_tiles, plot_width_chars)
                right_inner = scale_pos(inner_x_tiles + storey_width_tiles, plot_width_tiles, plot_width_chars)

                # ensure at least 1 character of interior if the storey exists
                if right_inner <= left_inner:
                    right_inner = left_inner + 1

                left = max(0, min(canvas_width - 1, left_inner))
                right = max(0, min(canvas_width - 1, right_inner + 1))

                # top / bottom border line
                sep[left] = wall_corner
                for j in range(left + 1, right):
                    sep[j] = wall_horizontal
                if right < canvas_width:
                    sep[right] = wall_corner

                # content line
                row[left] = wall_vertical
                interior_width = max(1, right - left - 1)

                for j in range(interior_width):
                    cell_idx = min(len(cells) - 1, j * len(cells) // interior_width) if cells else 0
                    row[left + 1 + j] = cells[cell_idx] if cells else " "

                if right < canvas_width:
                    row[right] = wall_vertical

            lines.append("".join(sep))
            lines.append("".join(row))

        # --- ground line --------------------------------------------------------
        lines.append(ground_char * canvas_width)
        lines.append("GROUND".ljust(canvas_width))

        return "\n".join(lines)