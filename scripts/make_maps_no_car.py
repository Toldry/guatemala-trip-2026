"""Maps and altitude chart for the guide by shuttle and bus
(src/public-transport.md), written to maps/nocar-*.png.

Reuses the helpers, data and styling of make_maps.py; only the route,
the stops and the labels differ: Antigua to Xela by the CA-1, the
three-day Quetzaltrekkers trek from Xela to Lake Atitlán (drawn
schematically), the lake straight to Lanquín on 24 Dec, two nights in
Flores, and the Tikal (+ Yaxhá) day tour from Flores.

Run from anywhere, with the data folders set as in make_maps.py:
    MAP_DATA_DIR=... MAP_DEM_DIR=... MAP_GLOBAL_MAP_DIR=... \
    MAP_OUT_DIR=<repo>/maps python3 scripts/make_maps_no_car.py
"""
import math

import matplotlib

matplotlib.use("Agg")

import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import make_maps as base  # noqa: E402
from make_maps import (  # noqa: E402
    COLOR_LAND, COLOR_NEIGHBOR, COLOR_WATER, SEGMENT_COLORS, base_map,
    catmull_rom, caution, caution_legend, coordinates, credits, day_badge,
    draw_volcanoes, halo, load_layers, north_arrow, place_dot, road_route,
    scale_bar, title_box,
)

PREFIX = "nocar-"
COLOR_TOUR = "#15803d"
COLOR_TREK = "#b45309"

# Legs by shuttle, bus or transfer (solid lines)
ROUTE_LEGS = [
    ("transfer", ["GUA", "San Lucas Sacatepéquez", "Antigua"]),
    ("highlands", ["Antigua", "Chimaltenango", "Los Encuentros",
                   "Santa Clara turnoff", "Cuatro Caminos", "Xela"]),
    ("north", ["Panajachel", "Sololá", "Los Encuentros", "Chimaltenango",
               "Guatemala City", "Sanarate", "El Rancho",
               "Santa Cruz Verapaz", "Cobán", "Pajal", "Lanquín"]),
    ("north", ["Lanquín", "Pajal", "Sebol", "Raxruhá", "Sayaxché",
               "Flores"]),
    ("return", ["Flores", "Poptún", "Río Dulce"]),
    ("return", ["Río Dulce", "La Ruidosa", "Teculután", "El Rancho",
                "Sanarate", "Guatemala City", "GUA"]),
]
# The 19–21 Dec trek, Xela → San Pedro La Laguna (schematic: the
# operator doesn't publish the exact line)
TREK_POINTS = ["Xela", (-91.455, 14.805), (-91.375, 14.760),
               "Santa Clara La Laguna", "San Juan La Laguna",
               "San Pedro La Laguna"]
# The 24 Dec lancha, San Juan → Panajachel
BOAT_24 = [(-91.287, 14.694), (-91.230, 14.715), (-91.157, 14.740)]
# The 28 Dec day tour from Flores (dashed), each road drawn once
TOUR_LEGS = [
    ["Flores", "Ixlú"],
    ["Ixlú", "Tikal"],
    ["Ixlú", "Yaxhá turnoff", "Yaxhá"],
]
# Hikes and side trips with the operator, a bus or a taxi (dotted)
SIDE_TRIPS = [
    ["Antigua", "Acatenango\n3,976 m"],
    ["Xela", "Laguna Chicabal"],
    ["Xela", "Zunil", "Fuentes Georginas"],
    ["Lanquín", "Semuc Champey"],
    ["Río Dulce", "Finca El Paraíso"],
]

_ROUTE_CACHE = {}


def routed(names):
    key = tuple(names)
    if key not in _ROUTE_CACHE:
        _ROUTE_CACHE[key] = road_route(names)
    return _ROUTE_CACHE[key]


def _point(item):
    return item if isinstance(item, tuple) else coordinates(item)


def draw_trek(ax, line_width=3.2):
    points = catmull_rom([_point(p) for p in TREK_POINTS])
    ax.plot(points[:, 0], points[:, 1], color="white",
            linewidth=line_width + 2.0, zorder=6.2)
    ax.plot(points[:, 0], points[:, 1], color=COLOR_TREK,
            linewidth=line_width * 0.8, linestyle=(0, (1.2, 1.0)),
            solid_capstyle="round", zorder=6.6)
    boat = catmull_rom(BOAT_24)
    ax.plot(boat[:, 0], boat[:, 1], color="#0369a1",
            linewidth=max(1.6, line_width * 0.5), linestyle=(0, (4, 2)),
            zorder=6.6)


def draw_routes(ax, line_width=3.2, side_trips=True, tour=True):
    for segment, names in ROUTE_LEGS:
        line = routed(names)
        ax.plot(line[:, 0], line[:, 1], color="white",
                linewidth=line_width + 2.4, solid_capstyle="round",
                zorder=6)
        ax.plot(line[:, 0], line[:, 1], color=SEGMENT_COLORS[segment],
                linewidth=line_width, solid_capstyle="round", zorder=6.5)
    if tour:
        for names in TOUR_LEGS:
            line = routed(names)
            ax.plot(line[:, 0], line[:, 1], color="white",
                    linewidth=line_width + 1.6, zorder=6.1)
            ax.plot(line[:, 0], line[:, 1], color=COLOR_TOUR,
                    linewidth=line_width * 0.7, linestyle=(0, (3, 1.6)),
                    zorder=6.55)
    draw_trek(ax, line_width)
    if side_trips:
        for names in SIDE_TRIPS:
            points = catmull_rom([coordinates(n) for n in names])
            ax.plot(points[:, 0], points[:, 1], color="#444",
                    linewidth=1.6, linestyle=(0, (1.5, 2)), zorder=6.6)


def save(fig, name):
    fig.savefig(base.OUT_DIR / f"{PREFIX}{name}.png", bbox_inches="tight",
                pad_inches=0.08)
    plt.close(fig)


# ------------------------------------------------------------ overview
def overview_map():
    bounds = (-92.35, 13.65, -88.15, 17.85)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(11, 11.6), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.55, detail_rivers=True)
    draw_routes(ax, line_width=3.0)
    draw_volcanoes(ax, names={"Acatenango\n3,976 m"},
                   offsets={"Acatenango\n3,976 m": (-0.03, -0.03, "right")})
    stops = [
        # name, label, badge, badge offset, kind, label offset
        ("GUA", "Guatemala City (GUA)\n✈ land 13 Dec 21:25\n✈ fly 31 Dec 02:30",
         "13 · 30", (0.30, -0.55), "airport", (0.07, -0.13, "left")),
        ("Antigua", "Antigua", "13–17", (-0.05, -0.42), "town",
         (-0.05, 0.06, "right")),
        ("San Juan La Laguna", "Lake Atitlán", "21–24", (-0.55, -0.32),
         "swim", (-0.06, -0.075, "right")),
        ("Xela", "Xela", "17–19", (-0.35, 0.35), "town",
         (0.05, 0.07, "left")),
        ("Cobán", "Cobán", None, (0, 0), "town",
         (0.06, -0.04, "left")),
        ("Lanquín", "Lanquín &\nSemuc Champey", "24–27", (0.42, 0.13),
         "swim", (0.06, -0.15, "left")),
        ("Flores", "Flores (Lake Petén Itzá)", "27–29", (-0.65, 0.05),
         "town", (0.06, -0.09, "left")),
        ("Tikal", "Tikal", "28", (-0.38, 0.22), "sight",
         (0.06, 0.03, "left")),
        ("Yaxhá", "Yaxhá", "28", (0.38, 0.20), "sight",
         (0.06, -0.05, "left")),
        ("Río Dulce", "Río Dulce", "29–30", (0.35, 0.35), "swim",
         (0.06, -0.06, "left")),
    ]
    for name, label, badge, (bdx, bdy), kind, (ldx, ldy, ha) in stops:
        lon, lat = coordinates(name)
        place_dot(ax, name, label, dx=ldx, dy=ldy, ha=ha, kind=kind,
                  fontsize=9.5, bold=badge is not None)
        if badge:
            day_badge(ax, lon, lat, badge, "#111827", dx=bdx, dy=bdy,
                      size=9)
    day_badge(ax, -91.40, 14.77, "19–21", COLOR_TREK, dx=0.05, dy=0.42,
              size=9)

    for text, lon, lat, size in (
        ("PETÉN\nlowland rainforest", -90.55, 17.25, 12),
        ("WESTERN HIGHLANDS", -91.7, 15.45, 11),
        ("ALTA VERAPAZ\ncloud forest", -90.75, 15.95, 10.5),
        ("MEXICO", -91.95, 16.45, 13),
        ("BELIZE", -88.55, 17.1, 12),
        ("HONDURAS", -88.55, 14.75, 12),
        ("EL SALVADOR", -89.55, 13.88, 11),
        ("Pacific Ocean", -90.9, 13.80, 11),
        ("Caribbean\nSea", -88.32, 16.12, 10),
    ):
        ax.text(lon, lat, text, fontsize=size, color="#6b6458",
                ha="center", va="center", style="italic",
                fontweight="bold" if text.isupper() else "normal",
                alpha=0.85, zorder=5, linespacing=1.0,
                path_effects=halo(3, COLOR_LAND))

    title_box(ax, "Guatemala by shuttle & bus · 13–31 December",
              "Hiking, swimming and Maya cities. Badges show nights "
              "/ days at each stop.")
    legend_items = [
        Line2D([0], [0], color=SEGMENT_COLORS["highlands"], lw=3.5,
               label="Antigua → Xela by shuttle (17 Dec)"),
        Line2D([0], [0], color=COLOR_TREK, lw=2.8, ls=(0, (1.2, 1.0)),
               label="Trek Xela → Lake Atitlán, on foot (19–21 Dec,\n"
                     "route schematic)"),
        Line2D([0], [0], color=SEGMENT_COLORS["north"], lw=3.5,
               label="Lancha + shuttle north to Lanquín and Petén\n"
                     "(24–27 Dec)"),
        Line2D([0], [0], color=COLOR_TOUR, lw=2.4, ls=(0, (3, 1.6)),
               label="Tikal + Yaxhá day tour (28 Dec)"),
        Line2D([0], [0], color=SEGMENT_COLORS["return"], lw=3.5,
               label="Shuttle and pullman home (29–30 Dec)"),
        Line2D([0], [0], color=SEGMENT_COLORS["transfer"], lw=3.5,
               label="Private transfer (13 Dec, night)"),
        Line2D([0], [0], color="#444", lw=1.6, ls=(0, (1.5, 2)),
               label="Hike or side trip"),
        Line2D([0], [0], marker="o", color="#0284c7", lw=0, markersize=10,
               markeredgecolor="white", label="Swimming stop"),
        Line2D([0], [0], marker="^", color="#6b4f3a", lw=0, markersize=10,
               markeredgecolor="white", label="Volcano hike"),
        Line2D([0], [0], marker="s", color="#7c3aed", lw=0, markersize=8,
               markeredgecolor="white", label="Culture / ruins"),
    ]
    legend = ax.legend(handles=legend_items, loc="upper left",
                       bbox_to_anchor=(0.01, 0.905), fontsize=8.5,
                       frameon=True, framealpha=0.92, edgecolor="#999",
                       title="Legend", title_fontsize=9.5)
    legend.set_zorder(14)
    scale_bar(ax, bounds, 100, position=(0.03, 0.075))
    north_arrow(ax)
    credits(ax, overview=True)

    inset = ax.inset_axes([0.755, 0.012, 0.235, 0.2])
    inset_bounds = (-118, 6, -76, 33)
    world = gpd.read_file(base.DATA_DIR / "ne_10m_admin_0_countries.geojson",
                          bbox=inset_bounds)
    inset.set_facecolor(COLOR_WATER)
    world.plot(ax=inset, color=COLOR_NEIGHBOR, edgecolor="#999",
               linewidth=0.3)
    world[world["ADM0_A3"] == "GTM"].plot(ax=inset, color="#c2410c")
    inset.set_xlim(inset_bounds[0], inset_bounds[2])
    inset.set_ylim(inset_bounds[1], inset_bounds[3])
    inset.set_xticks([])
    inset.set_yticks([])
    inset.set_xlabel("")
    inset.set_ylabel("")
    inset.set_aspect(1 / math.cos(math.radians(20)))
    for name, lon, lat in (("USA", -100, 31), ("MEXICO", -103, 23.5)):
        inset.text(lon, lat, name, fontsize=6, ha="center", color="#555")
    for spine in inset.spines.values():
        spine.set_edgecolor("#555")
    save(fig, "01-overview")


# ------------------------------------------------------------ highlands
def highlands_map():
    bounds = (-92.02, 14.33, -90.40, 15.17)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(13, 7.6), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.35)
    draw_routes(ax, line_width=3.4, tour=False)
    draw_volcanoes(ax, offsets={
        "Acatenango\n3,976 m": (-0.018, 0.035, "right"),
        "Fuego\n3,763 m": (-0.02, -0.005, "right"),
        "Agua\n3,760 m": (0.015, -0.005, "left"),
        "Pacaya\n2,552 m": (0.015, 0.035, "left"),
        "San Pedro\n3,020 m": (-0.015, -0.008, "right"),
        "Tolimán\n3,158 m": (0.015, 0.02, "left"),
        "Atitlán\n3,537 m": (0.015, -0.005, "left"),
        "Santa María\n3,772 m": (-0.012, 0.04, "right"),
        "Tajumulco\n4,220 m": (0.016, 0.035, "left"),
        "Chicabal\n2,712 m": (-0.015, -0.012, "right"),
    })
    entries = [
        ("GUA", "GUA airport", "town", (0.015, -0.03, "left")),
        ("Antigua", "Antigua (1,530 m)", "town", (0.015, 0.03, "left")),
        ("Xela", "Xela (2,330 m)", "town", (0.016, 0.022, "left")),
        ("San Juan La Laguna", "San Juan", "town",
         (-0.012, -0.022, "right")),
        ("San Pedro La Laguna", "", "town", (0, 0, "left")),
        ("Panajachel", "Panajachel", "town", (0.014, 0.012, "left")),
        ("Cuatro Caminos", "Cuatro Caminos", "town",
         (0.012, 0.022, "left")),
        ("Fuentes Georginas", "Fuentes Georginas\nhot springs", "swim",
         (0.02, -0.03, "left")),
        ("Laguna Chicabal", "Laguna Chicabal\n(sacred – no swimming)",
         "town", (-0.016, 0.04, "right")),
        ("San Marcos", "San Marcos", "town", (0.014, -0.012, "left")),
        ("Cerro Tzankujil", "", "swim", (0, 0, "left")),
        ("Guatemala City", "Guatemala City", "town",
         (0.015, 0.02, "left")),
    ]
    for name, label, kind, (dx, dy, ha) in entries:
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=9.5, bold=kind != "town" or name in (
                      "Antigua", "Xela"))
    badges = [
        ("Antigua", "13–14 Dec · Antigua", (-0.02, 0.17)),
        ("Acatenango\n3,976 m", "15–16 · Acatenango overnight",
         (-0.30, -0.10)),
        ("San Juan La Laguna", "21–23 · lake days in San Juan:\n"
         "swim, kayak, Tzankujil", (-0.36, -0.18)),
        ("Santa Clara turnoff", "17 · shuttle Antigua → Xela, ~4 h",
         (0.25, 0.12)),
        ("Laguna Chicabal", "18 · Chicabal, or hot springs", (-0.10, -0.20)),
        ("Xela", "17–18 · Xela; trek briefing 18:00", (-0.05, 0.19)),
        ("Panajachel", "24 · lancha + shuttle to Lanquín →",
         (0.62, 0.05)),
    ]
    for name, text, (dx, dy) in badges:
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#9a3412", dx=dx, dy=dy, size=8.5)
    day_badge(ax, -91.375, 14.760, "19–21 · trek to the lake on foot,\n"
              "46 km, two homestay nights", COLOR_TREK, dx=0.0, dy=-0.30,
              size=8.5)
    ax.text(-91.17, 14.665, "Lake\nAtitlán", fontsize=9, color="#1e5a85",
            ha="center", style="italic", zorder=8, path_effects=halo(2))
    ax.text(-90.47, 14.98, "to Lanquín →\n(24 Dec)", fontsize=9,
            color=SEGMENT_COLORS["north"], fontweight="bold", ha="center",
            zorder=8, path_effects=halo(3))
    title_box(ax, "The Western Highlands · 13–24 December",
              "By shuttle and on foot: Antigua 1,530 m → Xela 2,330 m → "
              "trek over ~3,050 m → Atitlán 1,560 m (trek line schematic)")
    scale_bar(ax, bounds, 30, position=(0.03, 0.05))
    north_arrow(ax, position=(0.04, 0.32))
    credits(ax)
    save(fig, "02-highlands")


# ------------------------------------------------------------ north
def north_map():
    bounds = (-91.05, 14.30, -88.55, 17.62)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(10, 11.2), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.45)
    draw_routes(ax, line_width=3.4)
    entries = [
        ("GUA", "GUA airport\n✈ 31 Dec 02:30", "airport",
         (0.03, -0.075, "left")),
        ("Cobán", "Cobán", "town", (0.03, 0.03, "left")),
        ("Lanquín", "Lanquín\ncaves · river tubing", "swim",
         (-0.035, 0.07, "right")),
        ("Semuc Champey", "Semuc Champey\nturquoise pools", "swim",
         (0.03, -0.075, "left")),
        ("Sayaxché", "Sayaxché\n(ferry)", "town", (-0.03, 0.0, "right")),
        ("Flores", "Flores\nyour base", "town", (-0.03, -0.05, "right")),
        ("Tikal", "Tikal", "sight", (0.03, 0.02, "left")),
        ("Yaxhá", "Yaxhá\nsunset", "sight", (0.03, 0.0, "left")),
        ("Poptún", "Poptún", "town", (0.03, 0.0, "left")),
        ("Río Dulce", "Río Dulce", "swim", (0.03, 0.045, "left")),
        ("Finca El Paraíso", "Finca El Paraíso\nhot waterfall", "swim",
         (0.0, 0.09, "center")),
        ("Guatemala City", "Guatemala City", "town",
         (0.03, 0.035, "left")),
    ]
    for name, label, kind, (dx, dy, ha) in entries:
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=9.5, bold=kind != "town" or name == "Flores")
    badges = [
        ("Cobán", "24 · Lake Atitlán → Lanquín, shuttle\n~11 h via "
         "Cobán, or a driver", (-0.42, 0.22)),
        ("Lanquín", "25 · Christmas: tubing, bat cave", (-0.55, 0.42)),
        ("Semuc Champey", "26 · Semuc by pickup truck", (0.30, -0.38)),
        ("Sayaxché", "27 · shuttle → Flores, ~8 h", (-0.45, 0.22)),
        ("Tikal", "28 · Tikal (+ Yaxhá) tour", (-0.60, 0.06)),
        ("Finca El Paraíso", "29 · shuttle → Río Dulce, ~4 h\n"
         "+ hot waterfall", (-0.30, 0.55)),
        ("Guatemala City", "30 · pullman → capital, ~6 h\nfly 02:30",
         (0.80, -0.12)),
    ]
    for name, text, (dx, dy) in badges:
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#14532d", dx=dx, dy=dy, size=8.5)
    for text, lon, lat in (
        ("Lake\nPetén Itzá", -89.80, 17.06),
        ("Lake Izabal", -89.12, 15.48),
    ):
        ax.text(lon, lat, text, fontsize=9, color="#1e5a85", ha="center",
                style="italic", zorder=8, path_effects=halo(2))
    ax.text(-91.0, 14.95, "← from Lake Atitlán\n(24 Dec)", fontsize=9,
            color=SEGMENT_COLORS["north"], fontweight="bold", ha="left",
            zorder=8, path_effects=halo(3))
    for text, lon, lat in (("MEXICO", -90.85, 17.3),
                           ("BELIZE", -88.75, 16.9),
                           ("HONDURAS", -88.75, 14.6)):
        ax.text(lon, lat, text, fontsize=11, color="#6b6458",
                fontweight="bold", style="italic", ha="center", zorder=5,
                path_effects=halo(3, COLOR_LAND))
    title_box(ax, "North & East · 24–30 December",
              "Cloud forest, jungle pools, Maya cities and a hot "
              "waterfall, by shuttle and bus")
    scale_bar(ax, bounds, 50, position=(0.05, 0.27))
    north_arrow(ax, position=(0.95, 0.80))
    credits(ax)
    save(fig, "03-north")


# ------------------------------------------------------------ Antigua
def antigua_map():
    bounds = (-91.02, 14.30, -90.42, 14.74)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(11, 8.4), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.45, contours=(100, 500))
    draw_routes(ax, line_width=3.4, side_trips=False, tour=False)
    trail = catmull_rom([coordinates("Antigua"),
                         coordinates("La Soledad (Acatenango trailhead)"),
                         coordinates("Acatenango\n3,976 m")])
    ax.plot(trail[:, 0], trail[:, 1], color="#444", lw=1.8,
            ls=(0, (1.5, 2)), zorder=6.6)
    draw_volcanoes(ax, names={"Acatenango\n3,976 m", "Fuego\n3,763 m",
                              "Agua\n3,760 m", "Pacaya\n2,552 m"},
                   fontsize=9.5,
                   offsets={"Acatenango\n3,976 m": (-0.012, 0.03, "right"),
                            "Fuego\n3,763 m": (-0.012, -0.004, "right"),
                            "Agua\n3,760 m": (0.012, -0.004, "left"),
                            "Pacaya\n2,552 m": (0.012, -0.004, "left")})
    for name, label, kind, (dx, dy, ha) in (
        ("Antigua", "Antigua (1,530 m)", "town", (0.012, 0.02, "left")),
        ("GUA", "GUA airport", "airport", (0.012, -0.02, "left")),
        ("Guatemala City", "Guatemala City", "town", (0.012, 0.015, "left")),
        ("Chimaltenango", "Chimaltenango", "town", (0.012, 0.01, "left")),
        ("La Soledad (Acatenango trailhead)", "La Soledad\ntrailhead",
         "town", (-0.012, 0.0, "right")),
    ):
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=10, bold=name == "Antigua")
    for name, text, (dx, dy) in (
        ("GUA", "13 Dec · land 21:25, private transfer → Antigua",
         (-0.04, -0.13)),
        ("Antigua", "13–14 & 16 Dec · Antigua, all on foot", (0.13, 0.10)),
        ("Acatenango\n3,976 m", "15–16 Dec · overnight hike with the\n"
         "operator's transport, camp ~3,600 m", (-0.02, 0.135)),
        ("Chimaltenango", "17 Dec · shuttle to the lake", (0.13, -0.035)),
    ):
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#9a3412", dx=dx, dy=dy, size=9)
    caution(ax, -90.868, 14.512,
            "Acatenango base camps: hundreds\nof hikers on peak-season nights",
            dx=-0.11, dy=-0.09, ha="center")
    caution(ax, -90.726, 14.545,
            "Antigua centre: busy at weekends;\ncobbled, few cars", dx=0.10,
            dy=-0.07, ha="left")
    caution(ax, -90.60, 14.62,
            "Guatemala City ↔ Antigua road:\nheavy traffic at rush hour",
            kind="traffic", dx=0.03, dy=0.07, ha="left")
    caution_legend(ax, loc="lower left", anchor=(0.01, 0.08))
    title_box(ax, "Antigua & the volcano trio · 13–17 December",
              "Fuego erupts every few minutes; Acatenango is the "
              "dormant neighbour you climb")
    scale_bar(ax, bounds, 10, position=(0.04, 0.035))
    north_arrow(ax, position=(0.96, 0.88))
    credits(ax)
    save(fig, "04-antigua")


# ------------------------------------------------------------ Atitlán
def atitlan_map():
    bounds = (-91.37, 14.55, -91.08, 14.80)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(10, 8.4), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.4, contours=(100, 500))
    trek = catmull_rom([_point(p) for p in TREK_POINTS])
    ax.plot(trek[:, 0], trek[:, 1], color="white", lw=4.4, zorder=6.2)
    ax.plot(trek[:, 0], trek[:, 1], color=COLOR_TREK, lw=2.6,
            ls=(0, (1.2, 1.0)), zorder=6.6)
    draw_volcanoes(ax, names={"San Pedro\n3,020 m", "Tolimán\n3,158 m",
                              "Atitlán\n3,537 m"},
                   fontsize=10,
                   offsets={"San Pedro\n3,020 m": (0.006, -0.002, "left"),
                            "Tolimán\n3,158 m": (0.006, 0.012, "left"),
                            "Atitlán\n3,537 m": (0.006, -0.002, "left")})
    villages = [
        ("San Juan La Laguna", "San Juan La Laguna\n(your base)", "town",
         (-0.006, -0.01, "right"), True),
        ("San Pedro La Laguna", "San Pedro\n(trek finish)", "town",
         (0.006, -0.010, "left"), False),
        ("San Marcos La Laguna", "San Marcos", "town",
         (0.004, 0.009, "left"), False),
        ("Panajachel", "Panajachel\n(zipline, Option 3)", "town",
         (0.005, 0.009, "left"), False),
        ("Santiago Atitlán", "Santiago Atitlán", "town",
         (0.006, -0.004, "left"), False),
        ("Sololá", "Sololá", "town", (0.005, 0.004, "left"), False),
        ("Santa Clara La Laguna", "Santa Clara", "town",
         (0.0, 0.017, "center"), False),
    ]
    for name, label, kind, (dx, dy, ha), bold in villages:
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=10, bold=bold)
    place_dot(ax, "Cerro Tzankujil", "Cerro Tzankujil\njump platform & "
              "swim", dx=0.008, dy=-0.002, ha="left", kind="swim",
              fontsize=10, bold=True)
    place_dot(ax, "Indian Nose", "Indian Nose\nsunrise viewpoint",
              dx=-0.007, dy=0.006, ha="right", kind="hike", fontsize=10,
              bold=True)
    trail_nose = catmull_rom([(-91.287, 14.694), (-91.297, 14.700),
                              (-91.300, 14.711)])
    trail_pedro = catmull_rom([(-91.272, 14.693), (-91.270, 14.675),
                               (-91.266, 14.656)])
    for trail in (trail_nose, trail_pedro):
        ax.plot(trail[:, 0], trail[:, 1], color="#6b4f3a", lw=2,
                ls=(0, (2, 1.5)), zorder=7)
    for points in ([(-91.287, 14.694), (-91.275, 14.705), (-91.262, 14.716)],
                   [(-91.287, 14.694), (-91.230, 14.715), (-91.157, 14.740)]):
        boat = catmull_rom(points)
        ax.plot(boat[:, 0], boat[:, 1], color="#0369a1", lw=1.8,
                ls=(0, (4, 2)), zorder=7)
    ax.text(-91.268, 14.700, "lancha\n~10 min", fontsize=8,
            color="#0369a1", ha="center", zorder=8, path_effects=halo(2))
    ax.text(-91.215, 14.728, "lancha ~30–40 min", fontsize=8,
            color="#0369a1", ha="center", zorder=8, path_effects=halo(2))
    badges = [
        ("Indian Nose", "optional sunrise", (-0.05, 0.03)),
        ("San Pedro\n3,020 m", "23 Dec · optional climb", (-0.06, -0.035)),
        ("Cerro Tzankujil", "22 Dec · afternoon swim", (0.06, 0.04)),
        ("Santa Clara La Laguna", "21 Dec ↓ trek arrives on foot",
         (-0.02, 0.05)),
        ("Panajachel", "24 Dec · first lancha →\nshuttle to Lanquín",
         (0.0, -0.045)),
    ]
    for name, text, (dx, dy) in badges:
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#9a3412", dx=dx, dy=dy, size=9)
    ax.text(-91.19, 14.67, "Lake Atitlán\n1,560 m · up to ~340 m deep",
            fontsize=11, color="#1e5a85", ha="center", style="italic",
            zorder=8, path_effects=halo(2))
    title_box(ax, "Lake Atitlán · 21–24 December",
              "Your base for three nights after the trek; on foot, by "
              "tuk-tuk and by boat; trails schematic")
    scale_bar(ax, bounds, 5, position=(0.05, 0.05))
    north_arrow(ax, position=(0.95, 0.86))
    credits(ax)
    save(fig, "04-atitlan")


# ------------------------------------------------------------ Xela
def xela_map():
    bounds = (-92.12, 14.62, -91.30, 15.16)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(11, 7.8), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.4, contours=(100, 500))
    departments = gpd.read_file(
        base.DATA_DIR / "ne_10m_admin_1_states_provinces.geojson",
        bbox=(bounds[0] - 1, bounds[1] - 1, bounds[2] + 1, bounds[3] + 1))
    san_marcos = departments[(departments["adm0_a3"] == "GTM")
                             & (departments["name"] == "San Marcos")]
    san_marcos.plot(ax=ax, facecolor="#dc2626", alpha=0.10,
                    edgecolor="#b91c1c", linewidth=1.6, hatch="///",
                    zorder=3.6)
    ax.text(-92.03, 14.80,
            "SAN MARCOS DEPT.\nUS advisory (Mar 2026):\nLevel 4 · Do Not Travel",
            fontsize=9.5, color="#991b1b", fontweight="bold", ha="center",
            zorder=8, path_effects=halo(3))
    draw_routes(ax, line_width=3.4, tour=False)
    draw_volcanoes(ax, names={"Santa María\n3,772 m",
                              "Chicabal\n2,712 m"}, fontsize=9.5,
                   offsets={"Santa María\n3,772 m": (-0.01, 0.035, "right"),
                            "Chicabal\n2,712 m": (-0.012, -0.012, "right")})
    for name, label, kind, (dx, dy, ha) in (
        ("Xela", "Xela (2,330 m)", "town", (0.012, 0.02, "left")),
        ("Fuentes Georginas", "Fuentes Georginas\nhot springs", "swim",
         (0.014, -0.012, "left")),
        ("Laguna Chicabal", "Laguna Chicabal", "town",
         (-0.012, 0.016, "right")),
        ("Zunil", "Zunil", "town", (0.012, 0.0, "left")),
        ("San Marcos", "San Marcos", "town", (0.012, -0.012, "left")),
        ("Cuatro Caminos", "Cuatro Caminos", "town", (0.0, 0.022, "center")),
        ("Santiaguito", "Santiaguito\n(active dome)", "town",
         (-0.012, -0.02, "right")),
    ):
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=9.5, bold=name == "Xela")
    for name, text, (dx, dy) in (
        ("Laguna Chicabal", "18 Dec · Option 1: bus or taxi,\n"
         "open 08:00–13:00", (-0.05, 0.10)),
        ("Fuentes Georginas", "18 Dec · Option 2: 09:00 shuttle",
         (0.0, -0.07)),
        ("Xela", "17–18 Dec · Xela; briefing 18:00", (-0.10, 0.20)),
    ):
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#9a3412", dx=dx, dy=dy, size=8.8)
    day_badge(ax, -91.455, 14.805, "19 Dec · trek leaves Xela at 06:00\n"
              "→ Lake Atitlán (line schematic)", COLOR_TREK, dx=0.05,
              dy=0.15, size=8.8)
    caution(ax, -91.505, 14.86, "Xela: city traffic, asphalt", kind="traffic",
            dx=0.08, dy=-0.09)
    caution(ax, -91.442, 14.905, "Cuatro Caminos: busy\nhighway junction",
            kind="traffic", dx=-0.16, dy=0.08, ha="center")
    caution_legend(ax, loc="upper right", anchor=(0.995, 0.86))
    title_box(ax, "Around Xela · 17–19 December",
              "Hatched area: San Marcos Department (US Level 4); the plan "
              "stays east of it")
    scale_bar(ax, bounds, 10, position=(0.04, 0.035))
    north_arrow(ax, position=(0.97, 0.97))
    credits(ax)
    save(fig, "05-xela")


# ------------------------------------------------------------ Petén
def peten_map():
    bounds = (-90.02, 16.82, -89.28, 17.32)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(11, 7.8), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.25, contours=(20, 100))
    draw_routes(ax, line_width=3.6, side_trips=False)
    for name, label, kind, (dx, dy, ha) in (
        ("Flores", "Flores (island)\nyour base", "town",
         (-0.012, 0.016, "right")),
        ("Santa Elena", "Santa Elena", "town", (-0.012, -0.012, "right")),
        ("Mundo Maya airport", "Mundo Maya\nairport (FRS)", "airport",
         (0.012, -0.018, "left")),
        ("Ixlú", "Ixlú junction", "town", (0.012, -0.014, "left")),
        ("Tikal", "Tikal", "sight", (0.014, 0.0, "left")),
        ("Yaxhá", "Yaxhá", "sight", (0.014, 0.01, "left")),
    ):
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=10, bold=kind != "town" or name == "Flores")
    for name, text, (dx, dy) in (
        ("Flores", "27–28 Dec · sleep in Flores", (0.02, 0.12)),
        ("Tikal", "28 Dec · Option 2: shuttle at 04:30,\n"
         "Tikal 06:00 → 12:30", (-0.30, 0.0)),
        ("Yaxhá", "28 Dec · Option 1: day tour,\nTikal + Yaxhá sunset",
         (0.04, 0.12)),
    ):
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#14532d", dx=dx, dy=dy, size=9)
    caution(ax, -89.623, 17.222,
            "Tikal Gran Plaza: tour groups\n09:30–14:00, holiday week",
            dx=0.20, dy=0.05)
    caution(ax, -89.880, 16.920,
            "Santa Elena: tuk-tuks,\ntraffic, busy causeway",
            kind="traffic", dx=0.04, dy=-0.10)
    tour_line = Line2D([0], [0], color=COLOR_TOUR, lw=2.4, ls=(0, (3, 1.6)),
                       label="Day tour or Tikal shuttle")
    caution_legend(ax, extra=(tour_line,), loc="lower right",
                   anchor=(0.995, 0.09))
    ax.text(-89.80, 17.005, "Lake Petén Itzá", fontsize=10, color="#1e5a85",
            style="italic", ha="center", zorder=8, path_effects=halo(2))
    title_box(ax, "Flores, Tikal & Yaxhá · 27–29 December",
              "Lowland rainforest; shuttles and tours start in Flores")
    scale_bar(ax, bounds, 10, position=(0.04, 0.035))
    north_arrow(ax, position=(0.96, 0.86))
    credits(ax)
    save(fig, "06-peten")


# ------------------------------------------------------------ Izabal
def izabal_map():
    bounds = (-89.48, 15.38, -88.68, 15.88)
    layers = load_layers(bounds)
    fig, ax = plt.subplots(figsize=(11, 7.4), dpi=200)
    base_map(ax, bounds, layers, relief_alpha=0.3, contours=(50, 250))
    draw_routes(ax, line_width=3.6, tour=False)
    for name, label, kind, (dx, dy, ha) in (
        ("Río Dulce", "Río Dulce town\n(shuttle & Litegua stop)", "swim",
         (0.014, 0.018, "left")),
        ("Castillo de San Felipe", "Castillo de\nSan Felipe (1652)", "sight",
         (-0.012, -0.022, "right")),
        ("Finca El Paraíso", "Finca El Paraíso\nhot waterfall", "swim",
         (0.0, 0.035, "center")),
        ("El Estor", "El Estor", "town", (-0.012, 0.0, "right")),
        ("Livingston", "Livingston\n(boat only)", "town",
         (-0.012, 0.0, "right")),
        ("La Ruidosa", "La Ruidosa junction", "town", (0.012, 0.0, "left")),
    ):
        place_dot(ax, name, label, dx=dx, dy=dy, ha=ha, kind=kind,
                  fontsize=10, bold=kind != "town")
    for name, text, (dx, dy) in (
        ("Finca El Paraíso", "29 Dec · colectivo, closes 17:00",
         (-0.02, 0.14)),
        ("La Ruidosa", "30 Dec · pullman 09:30 → Guatemala City",
         (-0.07, -0.05)),
    ):
        lon, lat = coordinates(name)
        day_badge(ax, lon, lat, text, "#1e3a8a", dx=dx, dy=dy, size=9)
    caution(ax, -88.996, 15.659,
            "Río Dulce town: trucks on the\nbridge highway, noisy & busy",
            kind="traffic", dx=0.12, dy=0.10)
    caution(ax, -89.208, 15.591,
            "El Paraíso: local crowds\non weekends & holidays", dx=-0.05,
            dy=-0.12, ha="center")
    caution_legend(ax, loc="lower left", anchor=(0.01, 0.08))
    ax.text(-89.25, 15.50, "Lake Izabal", fontsize=11, color="#1e5a85",
            style="italic", ha="center", zorder=8, path_effects=halo(2))
    title_box(ax, "Río Dulce & Lake Izabal · 29–30 December",
              "Where Guatemala's biggest lake drains to the Caribbean")
    scale_bar(ax, bounds, 10, position=(0.04, 0.035))
    north_arrow(ax, position=(0.96, 0.86))
    credits(ax)
    save(fig, "07-izabal")


# ------------------------------------------------------------ altitude
def altitude_chart():
    days = list(range(13, 31))
    # Trek homestay heights and the day-1 high point are rough guesses;
    # the operator gives only the 3,050 m top.
    sleep = [1530, 1530, 3600, 1530, 2330, 2330, 2500, 2500, 1560, 1560,
             1560, 400, 400, 400, 120, 120, 10, 1500]
    high = [1530, 1530, 3600, 3976, 2330, 2712, 2900, 3050, 2550, 1560,
            3020, 2400, 400, 400, 400, 250, 220, 1500]
    labels = ["Antigua", "Antigua", "Acatenango camp", "Antigua",
              "Xela", "Xela", "Trek homestay", "Trek homestay", "Atitlán",
              "Atitlán", "Atitlán", "Lanquín", "Lanquín", "Lanquín",
              "Flores", "Flores", "Río Dulce", "GUA"]
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=200)
    ax.bar(days, high, color="#d6d3d1", width=0.7,
           label="Highest point reached that day")
    ax.plot(days, sleep, color="#c2410c", lw=2.8, marker="o",
            label="Where you sleep", zorder=3)
    for day, alt, name in zip(days, sleep, labels):
        ax.text(day, alt + 120, name, rotation=60, fontsize=8, ha="left",
                va="bottom", color="#7c2d12")
    for day, alt in zip(days, high):
        if alt >= 3000:
            ax.text(day, alt + 60, f"{alt:,} m", ha="center", fontsize=8,
                    fontweight="bold", color="#44403c")
    ax.axhline(2500, color="#9ca3af", lw=1, ls="--")
    ax.text(30.4, 2540, "2,500 m: altitude sickness\npossible above here",
            fontsize=8, color="#6b7280", ha="right", va="bottom")
    ax.set_xticks(days)
    ax.set_xticklabels([f"{d}" for d in days])
    ax.set_xlabel("December 2026")
    ax.set_ylabel("Altitude (m)")
    ax.set_ylim(0, 5200)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False)
    ax.set_title("Altitude day by day (approximate)", loc="left",
                 fontsize=14, fontweight="bold")
    fig.savefig(base.OUT_DIR / f"{PREFIX}08-altitude.png",
                bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    base.OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {"overview": overview_map, "highlands": highlands_map,
            "north": north_map, "antigua": antigua_map,
            "atitlan": atitlan_map, "xela": xela_map, "peten": peten_map,
            "izabal": izabal_map, "altitude": altitude_chart}
    for key in sys.argv[1:] or jobs:
        jobs[key]()
        print("done", key)
