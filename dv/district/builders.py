import math
import pexl.utils.excel as pexl

from .district_views import DistrictSection2D
from .elements import (
    Building2D,
    Storey2D,
    Space2D,
    UsageBlock,
    GroundProfile2D,
)


def get(x, default=0):
    return x if x is not None else default


class SectionBuilder:
    """
    Converts Scenario -> DistrictSection2D

    Supported layout options:
    - "even_distribution"
    - "cooled_uncooled_split"
    """

    def build(
        self,
        scenario: pexl.Scenario,
        tile_size_in_m2: float = 60,
        layout_option: str = "even_distribution",
    ) -> DistrictSection2D:
        v = scenario.v

        tilesize = tile_size_in_m2
        plot_size = get(v.plot_area, 1000)
        nfa_total = get(v.NFA_total, 0)
        storeys_count = int(get(v.storey_count_avg, 1))
        slab = get(v.rh_ceiling, 0.4)

        layout = self._build_layout(
            scenario=scenario,
            usage_list=scenario.usages,
            layout_option=layout_option,
        )

        buildings_count = len(layout)

        plot_tiles = plot_size / tilesize if tilesize else 1

        tiles_per_building = max(1, round(nfa_total / tilesize / buildings_count / storeys_count))

        raw_gap = round((plot_tiles - (tiles_per_building * buildings_count)) / (buildings_count + 1))
        gap = max(1, raw_gap)

        buildings: list[Building2D] = []

        for b, building_usages in enumerate(layout):
            building_id = f"b_{b}"
            xb = gap + b * (tiles_per_building + gap)

            building_width = tiles_per_building * tilesize
            building = Building2D(
                id=building_id,
                x=xb * tilesize,
                width=building_width,
                label=self._building_label(layout_option, b),
            )

            usage_iter = iter(building_usages)
            current_usage = next(usage_iter, None)
            remaining_area = current_usage.area if current_usage else 0

            y = 0.0

            for s in range(storeys_count):
                room_height = current_usage.room_height if current_usage else get(v.rh_avg, 3.0)
                storey_height = room_height + slab

                storey_id = f"{building_id}_s_{s}"
                storey = Storey2D(
                    id=storey_id,
                    building_id=building_id,
                    index=s,
                    y=y,
                    height=storey_height,
                    label=f"Storey {s + 1}",
                    is_basement=False,
                    is_roof_level=(s == storeys_count - 1),
                )

                for x in range(tiles_per_building):
                    while current_usage and remaining_area <= 0:
                        current_usage = next(usage_iter, None)
                        if current_usage is not None:
                            remaining_area = current_usage.area
                            room_height = current_usage.room_height
                            storey.height = room_height + slab

                    if current_usage is None:
                        continue

                    wx = (x + xb) * tilesize
                    wy = y
                    w = tilesize
                    h = current_usage.room_height

                    label = current_usage.key
                    if getattr(current_usage, "cooled", None) is True:
                        label += " (cooled)"
                    elif getattr(current_usage, "cooled", None) is False:
                        label += " (uncooled)"

                    space = Space2D(
                        id=f"{storey_id}_x_{x}",
                        building_id=building_id,
                        storey_id=storey_id,
                        x=wx,
                        y=wy,
                        width=w,
                        height=h,
                        usage=current_usage,
                        label=label,
                        is_outdoor=False,
                    )
                    storey.spaces.append(space)
                    remaining_area -= tilesize

                building.storeys.append(storey)
                y += storey.height

            buildings.append(building)

        return DistrictSection2D(
            buildings=buildings,
            ground=GroundProfile2D(y=0, label="Ground"),
        )

    def _build_layout(self, scenario, usage_list, layout_option: str) -> list[list[UsageBlock]]:
        if layout_option == "even_distribution":
            buildings_count = int(get(scenario.v.building_count, 1))
            if buildings_count < 1:
                buildings_count = 1

            layout = [[] for _ in range(buildings_count)]

            for usage in usage_list:
                for i in range(buildings_count):
                    layout[i].append(
                        UsageBlock(
                            key=usage.key,
                            area=usage.area / buildings_count,
                            room_height=usage.room_height,
                            cooled=True,
                        )
                    )

            return layout

        if layout_option == "cooled_uncooled_split":
            layout = [[], []]  # [uncooled, cooled]

            for usage in usage_list:
                cool_share = get(usage.cool_share, 0)
                cooled_area = usage.area * cool_share / 100
                uncooled_area = usage.area - cooled_area

                if uncooled_area > 0:
                    layout[0].append(
                        UsageBlock(
                            key=usage.key,
                            area=uncooled_area,
                            room_height=usage.room_height,
                            cooled=False,
                        )
                    )

                if cooled_area > 0:
                    layout[1].append(
                        UsageBlock(
                            key=usage.key,
                            area=cooled_area,
                            room_height=usage.room_height,
                            cooled=True,
                        )
                    )

            return layout

        raise ValueError(f"Unknown layout_option: {layout_option}")

    def _building_label(self, layout_option: str, index: int) -> str:
        if layout_option == "cooled_uncooled_split":
            return "Uncooled" if index == 0 else "Cooled"
        return f"Building {index + 1}"