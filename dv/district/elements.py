from __future__ import annotations
from dataclasses import dataclass, field
from typing import Tuple, Literal

Point = Tuple[float, float]


UsageKey = str
ComponentTypeKey = str


@dataclass(frozen=True)
class UsageBlock:
    """
    Semantic usage assignment inside a space.
    Example: residential, office, retail_food, ...
    """
    key: UsageKey
    area: float
    room_height: float
    cooled: bool = False
    mechvent: bool = False


@dataclass(frozen=True)
class Space2D:
    """
    A usable interior space within one storey.
    Geometry is abstract 2D cross-section geometry, not pygame geometry.
    """
    id: str
    building_id: str
    storey_id: str

    x: float
    y: float
    width: float
    height: float

    usage: UsageBlock | None = None
    label: str | None = None
    is_outdoor: bool = False


@dataclass(frozen=True)
class VerticalBoundary2D:
    """
    A vertical section component, e.g. external wall, internal wall, column,
    window strip, earth-contact wall, etc.
    """
    id: str
    building_id: str
    storey_id: str | None

    x: float
    y: float
    width: float
    height: float

    component_type: ComponentTypeKey
    label: str | None = None
    is_thermal_envelope: bool = False


@dataclass(frozen=True)
class HorizontalBoundary2D:
    """
    A horizontal section component, e.g. slab, roof, basement ceiling,
    top floor ceiling, terrace, slab-on-ground, etc.
    """
    id: str
    building_id: str
    storey_id: str | None

    x: float
    y: float
    width: float
    height: float

    component_type: ComponentTypeKey
    label: str | None = None
    is_thermal_envelope: bool = False


@dataclass(frozen=True)
class Opening2D:
    """
    Optional explicit opening representation, if you want windows/frames/glazing
    as separate semantic pieces instead of only component types on boundaries.
    """
    id: str
    building_id: str
    storey_id: str

    x: float
    y: float
    width: float
    height: float

    opening_type: Literal["window", "window_frame", "window_glazing"]
    label: str | None = None


@dataclass(frozen=True)
class Equipment2D:
    """
    Equipment placed in the section, e.g. PV, borehole head, battery room marker,
    HVAC equipment marker, etc.
    """
    id: str
    building_id: str
    storey_id: str | None

    x: float
    y: float
    width: float
    height: float

    equipment_type: str
    label: str | None = None


@dataclass
class Storey2D:
    """
    One storey of a building in cross-section.
    """
    id: str
    building_id: str
    index: int
    y: float
    height: float
    label: str | None = None
    is_basement: bool = False
    is_roof_level: bool = False

    spaces: list[Space2D] = field(default_factory=list)
    vertical_boundaries: list[VerticalBoundary2D] = field(default_factory=list)
    horizontal_boundaries: list[HorizontalBoundary2D] = field(default_factory=list)
    openings: list[Opening2D] = field(default_factory=list)
    equipment: list[Equipment2D] = field(default_factory=list)


@dataclass
class Building2D:
    """
    One building in the district cross-section.
    """
    id: str
    x: float
    width: float
    label: str | None = None

    storeys: list[Storey2D] = field(default_factory=list)

    def above_ground_storeys(self) -> list[Storey2D]:
        return [s for s in self.storeys if not s.is_basement]

    def basement_storeys(self) -> list[Storey2D]:
        return [s for s in self.storeys if s.is_basement]


@dataclass
class GroundProfile2D:
    """
    Optional ground/terrain line or slab-contact reference.
    """
    y: float
    label: str | None = None


@dataclass
class DistrictSection2D:
    """
    Semantic 2D cross-section representation of a district.

    This is not yet a render view.
    It is a structured spatial/semantic model that can be rendered as:
    - abstract text
    - schematic diagram
    - detailed geometric view
    """
    buildings: list[Building2D] = field(default_factory=list)
    ground: GroundProfile2D | None = None

    def all_storeys(self) -> list[Storey2D]:
        result: list[Storey2D] = []
        for b in self.buildings:
            result.extend(b.storeys)
        return result

    def all_spaces(self) -> list[Space2D]:
        result: list[Space2D] = []
        for s in self.all_storeys():
            result.extend(s.spaces)
        return result

    def all_vertical_boundaries(self) -> list[VerticalBoundary2D]:
        result: list[VerticalBoundary2D] = []
        for s in self.all_storeys():
            result.extend(s.vertical_boundaries)
        return result

    def all_horizontal_boundaries(self) -> list[HorizontalBoundary2D]:
        result: list[HorizontalBoundary2D] = []
        for s in self.all_storeys():
            result.extend(s.horizontal_boundaries)
        return result

    def all_openings(self) -> list[Opening2D]:
        result: list[Opening2D] = []
        for s in self.all_storeys():
            result.extend(s.openings)
        return result

    def all_equipment(self) -> list[Equipment2D]:
        result: list[Equipment2D] = []
        for s in self.all_storeys():
            result.extend(s.equipment)
        return result