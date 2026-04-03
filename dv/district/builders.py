import logging

import pexl.utils.excel as pexl

from .layouts import evenly_distributed
from .district_views import DistrictSection2D
from .elements import Building2D, GroundProfile2D, Space2D, Storey2D


log = logging.getLogger(__name__)


def get(x, default=0):
    """Return x unless it is None, otherwise return default."""
    return x if x is not None else default


class SectionBuilder:
    """
    Build a semantic 2D district section from a Scenario.

    Pipeline:
    1) layout(...) → assign usage blocks to buildings
    2) make_spaces_for_building(...) → discretize usage areas into visible spaces
    3) distribute_spaces_to_storeys(...) → assign spaces to storeys

    Result is a DistrictSection2D that is independent of rendering.
    """

    def build(
        self,
        scenario: pexl.Scenario,
        layout=evenly_distributed,
        tile_size_in_m2: float = 60,
    ) -> DistrictSection2D:
        """
        Construct a DistrictSection2D from a Scenario.

        Args:
            scenario: Source scenario containing usages and global parameters.
            layout: Function mapping scenario → list[Building2D] with usage blocks assigned.
            tile_size_in_m2: Area represented by one Space2D (visual discretization unit).

        Returns:
            DistrictSection2D with buildings, storeys, spaces, and ground profile.
        """
        buildings = layout(scenario)
        n_storeys = max(1, round(get(scenario.v.storey_count_avg, 1)))

        for building in buildings:
            distribute_spaces_to_storeys(
                building,
                make_spaces_for_building(building, tile_size_in_m2),
                n_storeys,
            )

        return DistrictSection2D(
            buildings=buildings,
            ground=GroundProfile2D(
                tiles=max(1, round(get(scenario.v.plot_area, 0) / tile_size_in_m2)),
                label="Ground",
            ),
        )


def allocate_spaces_to_usages(usages, n_total_spaces: int) -> list[int]:
    """
    Allocate a fixed number of discrete spaces across usage blocks.

    Rules:
    - Each usage with area > 0 receives at least one space.
    - Remaining spaces are distributed proportionally by area.
    - Largest remainder method ensures exact total match.

    Args:
        usages: Iterable of UsageBlock-like objects with `.area`.
        n_total_spaces: Total number of spaces to distribute.

    Returns:
        List of integer counts aligned with input order.
    """
    counts = [0] * len(usages)
    positive = [(i, u) for i, u in enumerate(usages) if u.area > 0]

    if not positive:
        return counts

    n_total_spaces = max(n_total_spaces, len(positive))
    total_area = sum(u.area for _, u in positive)

    for i, _ in positive:
        counts[i] = 1

    remainders = []
    for i, u in positive:
        share = (n_total_spaces - len(positive)) * u.area / total_area
        whole = int(share)
        counts[i] += whole
        remainders.append((i, share - whole))

    for i, _ in sorted(remainders, key=lambda x: x[1], reverse=True)[: n_total_spaces - sum(counts)]:
        counts[i] += 1

    return counts


def make_spaces_for_building(building: Building2D, tile_size_in_m2: float) -> list[Space2D]:
    """
    Convert building usage blocks into discrete Space2D objects.
    - Total number of spaces is derived from total usage area.
    - Each usage receives ≥1 space if area > 0.
    - Each space represents an equal share of its usage block.
    """
    counts = allocate_spaces_to_usages(
        building.usages,
        max(1, round(sum(block.area for block in building.usages) / tile_size_in_m2)),
    )

    spaces: list[Space2D] = []
    for block, count in zip(building.usages, counts):
        spaces.extend(
            Space2D(
                id=f"{building.id}_space_{len(spaces) + i}",
                building_id=building.id,
                usage=block,
                label=block.key,
                represented_area=block.area / count,
            )
            for i in range(count)
        )
    return spaces


def distribute_spaces_to_storeys(
    building: Building2D,
    spaces: list[Space2D],
    n_storeys: int,
) -> None:
    """
    Distribute a list of spaces evenly across storeys.

    Spaces are assigned in order:
    - Each storey gets ⌊n/k⌋ spaces
    - First (n % k) storeys receive one extra space

    Args:
        building: Target building to populate with storeys.
        spaces: Ordered list of Space2D objects.
        n_storeys: Number of storeys to create (minimum 1).

    Side effects:
        Appends Storey2D instances with assigned spaces to building.storeys.
    """
    n_storeys = max(1, n_storeys)
    start = 0

    for s in range(n_storeys):
        stop = start + len(spaces) // n_storeys + (1 if s < len(spaces) % n_storeys else 0)
        building.storeys.append(
            Storey2D(
                id=f"{building.id}_s{s}",
                building_id=building.id,
                label=f"Storey {s}",
                spaces=spaces[start:stop],
            )
        )
        start = stop