from dataclasses import dataclass, field
from typing import Dict, Optional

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
        lines = []

        sym = {
            "residential": "R",
            "office": "C",
            "schoolprim": "e",
            "schoolsec": "E",
            "retailfood": "F",
            "retailother": "S",
            "other": "H",
        }

        if not self.buildings:
            return "<empty DistrictSection2D>"

        max_storeys = max(len(b.storeys) for b in self.buildings)

        # iterate storeys top → bottom
        for s in reversed(range(max_storeys)):
            row_parts = []
            sep_parts = []

            for b in self.buildings:
                if s < len(b.storeys):
                    storey = b.storeys[s]

                    cells = []
                    for space in storey.spaces:
                        if space.usage:
                            cells.append(sym.get(space.usage.key, "?"))
                        else:
                            cells.append(" ")

                    row_parts.append("|" + "".join(cells) + "|")
                    sep_parts.append("+" + "-" * len(cells) + "+")
                else:
                    # building has fewer storeys → empty slot
                    row_parts.append("   ")
                    sep_parts.append("   ")

            lines.append(" ".join(row_parts))
            lines.append(" ".join(sep_parts))

        # --- ground line ---
        total_width = sum(
            (len(b.storeys[0].spaces) if b.storeys else 0) + 2
            for b in self.buildings
        ) + (len(self.buildings) - 1)

        lines = list(reversed(lines))

        lines.append("=" * max(3, total_width))
        lines.append("GROUND")

        return "\n".join(lines)