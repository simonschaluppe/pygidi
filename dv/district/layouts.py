    

import pexl.utils.excel as pexl

from .elements import Building2D, UsageBlock

def get(x, default=0):
    return x if x is not None else default

def evenly_distributed(scenario:pexl.Scenario) -> list[Building2D]:
    """Split every usage evenly across the configured number of buildings."""
    buildings_count = int(get(scenario.v.building_count, 1))
    buildings = []
    for i in range(buildings_count):
        building = Building2D(id=f"b_{i}", label=f"Building {i + 1}")
        for usage in scenario.usages:
            building.usages.append(
                UsageBlock(
                    key=usage.key,
                    area=usage.area / buildings_count,
                    room_height=usage.room_height,
                    cooled=True,
                )
            )
        buildings.append(building)
    return buildings

def cooled_uncooled(scenario:pexl.Scenario) -> list[Building2D]:
    """Create one uncooled and one cooled building, split by usage.cool_share."""
    buildings = [
        Building2D(id=f"b_1", label=f"Uncooled Building"),
        Building2D(id=f"b_2", label=f"Cooled Building")
        ]
    for usage in scenario.usages:
        cool_share = get(usage.cool_share, 0)
        cooled_area = usage.area * cool_share
        uncooled_area = usage.area - cooled_area
        
        if uncooled_area > 0:
            buildings[0].usages.append(
                UsageBlock(
                    key=usage.key,
                    area=uncooled_area,
                    room_height=usage.room_height,
                    cooled=False,
                ))
        if cooled_area > 0:
            buildings[1].usages.append(
                UsageBlock(
                    key=usage.key,
                    area=cooled_area,
                    room_height=usage.room_height,
                    cooled=True,
                ))
    return buildings

def per_usage(scenario: pexl.Scenario) -> list[Building2D]:
    """
    Create one building per non-empty usage.

    Each building receives exactly one UsageBlock, preserving the original
    usage area and room height.
    """
    buildings = []

    for i, usage in enumerate(scenario.usages):
        if get(usage.area, 0) <= 0:
            continue

        buildings.append(
            Building2D(
                id=f"b_{i}",
                label=f"{usage.key}",
                usages=[
                    UsageBlock(
                        key=usage.key,
                        area=usage.area,
                        room_height=usage.room_height,
                        cooled=get(usage.cool_share, 0) > 0,
                    )
                ],
            )
        )

    return buildings