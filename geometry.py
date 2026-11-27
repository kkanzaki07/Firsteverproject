"""Pure geometry calculation engine (completely independent of the GUI)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Sequence

from i18n import tr


SUPPORTED_UNITS: tuple[str, ...] = ("mm", "cm", "dm", "m")
_UNIT_TO_LITERS_FACTOR: dict[str, float] = {
    "mm": 1e-6,
    "cm": 1e-3,
    "dm": 1.0,
    "m": 1000.0,
}


def volume_to_liters(volume: float, unit: str) -> float:
    """Convert a volume in unit³ to liters (1 dm³ = 1 L)."""
    if unit not in _UNIT_TO_LITERS_FACTOR:
        raise ValueError(f"Unsupported unit: {unit}")
    return volume * _UNIT_TO_LITERS_FACTOR[unit]


def format_capacity(liters: float) -> tuple[float, str]:
    """Return a human-friendly (value, unit) pair in L or mL."""
    if 0 < liters < 1.0:
        return liters * 1000.0, "mL"
    return liters, "L"


class GeometryError(ValueError):
    """Validation error carrying a translation key and parameters."""

    def __init__(self, code: str, **params: object) -> None:
        self.code = code
        self.params = params
        super().__init__(tr("de", code, **params))


@dataclass(frozen=True)
class FieldSpec:
    """Describes a single numeric input parameter for a 3D shape."""

    key: str
    label_key: str
    symbol: str
    unit: str = "cm"


@dataclass(frozen=True)
class CalculationResult:
    """Holds the computed volume (cm³), surface area (cm²), and optional metadata."""

    volume: float
    surface_area: float
    base_area: float | None = None
    num_sides: int | None = None
    effective_height: float | None = None
    angle_deg: float | None = None


@dataclass(frozen=True)
class ShapeSpec:
    """Metadata and calculation function for a 3D geometric body."""

    id: str
    formula_volume: str
    formula_surface_rhs: str
    fields: tuple[FieldSpec, ...]
    calculate: Callable[..., CalculationResult]
    has_note: bool = False
    supports_polygon_base: bool = False
    default_sides: int = 4
    supports_tilt_angle: bool = False


def _validate_positive(**values: float) -> None:
    for name, value in values.items():
        if not math.isfinite(value):
            raise GeometryError("err.invalid_value", name=name)
        if value <= 0:
            raise GeometryError("err.must_be_positive", name=name)


def _validate_sides(sides: Sequence[float]) -> list[float]:
    if len(sides) < 3:
        raise GeometryError("err.min_sides")
    cleaned: list[float] = []
    for idx, val in enumerate(sides, start=1):
        if not math.isfinite(val) or val <= 0:
            raise GeometryError("err.side_positive", idx=idx)
        cleaned.append(float(val))
    longest = max(cleaned)
    rest = sum(cleaned) - longest
    if longest >= rest:
        raise GeometryError("err.polygon_inequality")
    return cleaned


def _solve_cyclic_polygon(
    sides: Sequence[float],
) -> tuple[float, float, list[float], list[float]]:
    """Solve the unique cyclic polygon for the given side lengths.

    Returns:
        area: Area of the cyclic polygon.
        radius: Circumradius R.
        edge_distances: Perpendicular distance d_i from circumcenter to each side.
        edge_angles: Direction angle phi_i (radians) of each edge vector in the base plane.
    """
    n = len(sides)
    if all(math.isclose(s, sides[0], rel_tol=1e-12) for s in sides):
        a = sides[0]
        central = 2 * math.pi / n
        radius = a / (2 * math.sin(math.pi / n))
        apothem = a / (2 * math.tan(math.pi / n))
        area = 0.5 * n * a * apothem
        edge_distances = [apothem] * n
        edge_angles = [i * central for i in range(n)]
        return area, radius, edge_distances, edge_angles

    max_idx = max(range(n), key=lambda i: sides[i])
    max_side = sides[max_idx]
    r_min = max_side / 2.0

    def half_angle(side: float, r: float) -> float:
        return math.asin(min(1.0, side / (2.0 * r)))

    other_sum_at_min = sum(
        2.0 * half_angle(s, r_min) for i, s in enumerate(sides) if i != max_idx
    )

    if other_sum_at_min >= math.pi:
        def f_in(r: float) -> float:
            return sum(2.0 * half_angle(s, r) for s in sides) - 2.0 * math.pi

        lo = r_min
        hi = max(r_min * 2.0, sum(sides))
        while f_in(hi) > 0:
            hi *= 2.0
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if f_in(mid) > 0:
                lo = mid
            else:
                hi = mid
        radius = 0.5 * (lo + hi)
        central_angles = [2.0 * half_angle(s, radius) for s in sides]
        edge_distances = [
            math.sqrt(max(0.0, radius * radius - (s / 2.0) ** 2)) for s in sides
        ]
        area = sum(0.5 * s * d for s, d in zip(sides, edge_distances))
    else:
        def f_out(r: float) -> float:
            return half_angle(max_side, r) - sum(
                half_angle(s, r) for i, s in enumerate(sides) if i != max_idx
            )

        lo = r_min
        hi = max(r_min * 2.0, sum(sides))
        while f_out(hi) > 0:
            hi *= 2.0
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if f_out(mid) > 0:
                lo = mid
            else:
                hi = mid
        radius = 0.5 * (lo + hi)
        central_angles = [2.0 * half_angle(s, radius) for s in sides]
        edge_distances = [
            math.sqrt(max(0.0, radius * radius - (s / 2.0) ** 2)) for s in sides
        ]
        area = sum(
            (0.5 * s * d if i != max_idx else -0.5 * s * d)
            for i, (s, d) in enumerate(zip(sides, edge_distances))
        )

    vertex_angles: list[float] = []
    if other_sum_at_min >= math.pi:
        theta = 0.0
        for ca in central_angles:
            vertex_angles.append(theta)
            theta += ca
    else:
        ordered = [(max_idx + 1 + k) % n for k in range(n - 1)]
        theta_map: dict[int, float] = {}
        theta = 0.0
        for idx in ordered:
            theta_map[idx] = theta
            theta += central_angles[idx]
        theta_map[max_idx] = theta
        vertex_angles = [theta_map[i] for i in range(n)]

    verts = [(radius * math.cos(t), radius * math.sin(t)) for t in vertex_angles]
    edge_angles: list[float] = []
    for i in range(n):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % n]
        edge_angles.append(math.atan2(y2 - y1, x2 - x1))

    return area, radius, edge_distances, edge_angles


def calc_cube(a: float) -> CalculationResult:
    _validate_positive(a=a)
    volume = a ** 3
    surface_area = 6 * (a ** 2)
    return CalculationResult(volume=volume, surface_area=surface_area)


def calc_cone(r: float, h: float) -> CalculationResult:
    _validate_positive(r=r, h=h)
    slant = math.hypot(r, h)
    volume = (math.pi * (r ** 2) * h) / 3
    surface_area = math.pi * r * (r + slant)
    return CalculationResult(volume=volume, surface_area=surface_area)


def calc_pyramid(
    h: float, sides: Sequence[float] | None = None, a: float | None = None
) -> CalculationResult:
    """Right pyramid over a regular or cyclic n-gon base (apex over circumcenter)."""
    _validate_positive(h=h)
    if sides is None:
        if a is None:
            raise GeometryError("err.missing_base")
        sides = [a, a, a, a]
    cleaned_sides = _validate_sides(sides)
    base_area, _radius, edge_distances, _edge_angles = _solve_cyclic_polygon(cleaned_sides)
    volume = (base_area * h) / 3.0
    lateral_area = sum(
        0.5 * s * math.hypot(h, d) for s, d in zip(cleaned_sides, edge_distances)
    )
    surface_area = base_area + lateral_area
    return CalculationResult(
        volume=volume,
        surface_area=surface_area,
        base_area=base_area,
        num_sides=len(cleaned_sides),
    )


def calc_cuboid(a: float, b: float, c: float) -> CalculationResult:
    _validate_positive(a=a, b=b, c=c)
    volume = a * b * c
    surface_area = 2 * (a * b + b * c + a * c)
    return CalculationResult(volume=volume, surface_area=surface_area)


def calc_prism(
    l: float,
    sides: Sequence[float] | None = None,
    a: float | None = None,
    angle_deg: float = 90.0,
) -> CalculationResult:
    """Right or oblique prism over a regular or cyclic n-gon base."""
    _validate_positive(l=l)
    if not math.isfinite(angle_deg) or not (0.0 < angle_deg <= 90.0):
        raise GeometryError("err.invalid_angle")
    if sides is None:
        if a is None:
            raise GeometryError("err.missing_base")
        sides = [a, a, a]
    cleaned_sides = _validate_sides(sides)
    base_area, _radius, _edge_distances, edge_angles = _solve_cyclic_polygon(cleaned_sides)

    alpha = math.radians(angle_deg)
    sin_a = math.sin(alpha)
    cos_a = math.cos(alpha)
    height = l * sin_a

    volume = base_area * height
    lateral_area = sum(
        s * l * math.sqrt(sin_a * sin_a + (cos_a * math.sin(phi)) ** 2)
        for s, phi in zip(cleaned_sides, edge_angles)
    )
    surface_area = 2.0 * base_area + lateral_area

    return CalculationResult(
        volume=volume,
        surface_area=surface_area,
        base_area=base_area,
        num_sides=len(cleaned_sides),
        effective_height=height if angle_deg < 90.0 else None,
        angle_deg=angle_deg if angle_deg < 90.0 else None,
    )


def calc_sphere(r: float) -> CalculationResult:
    _validate_positive(r=r)
    volume = (4 / 3) * math.pi * (r ** 3)
    surface_area = 4 * math.pi * (r ** 2)
    return CalculationResult(volume=volume, surface_area=surface_area)


def calc_cylinder(r: float, h: float) -> CalculationResult:
    _validate_positive(r=r, h=h)
    volume = math.pi * (r ** 2) * h
    surface_area = 2 * math.pi * r * (r + h)
    return CalculationResult(volume=volume, surface_area=surface_area)


SHAPES: tuple[ShapeSpec, ...] = (
    ShapeSpec(
        id="cube",
        formula_volume="V = a³",
        formula_surface_rhs="6 · a²",
        fields=(FieldSpec("a", "field.a_cube", "a"),),
        calculate=calc_cube,
    ),
    ShapeSpec(
        id="cuboid",
        formula_volume="V = a · b · c",
        formula_surface_rhs="2 · (ab + bc + ac)",
        fields=(
            FieldSpec("a", "field.a", "a"),
            FieldSpec("b", "field.b", "b"),
            FieldSpec("c", "field.c", "c"),
        ),
        calculate=calc_cuboid,
    ),
    ShapeSpec(
        id="cylinder",
        formula_volume="V = π · r² · h",
        formula_surface_rhs="2 · π · r · (r + h)",
        fields=(
            FieldSpec("r", "field.r", "r"),
            FieldSpec("h", "field.h", "h"),
        ),
        calculate=calc_cylinder,
    ),
    ShapeSpec(
        id="cone",
        formula_volume="V = ⅓ · π · r² · h",
        formula_surface_rhs="π · r · (r + s)",
        fields=(
            FieldSpec("r", "field.r", "r"),
            FieldSpec("h", "field.h", "h"),
        ),
        calculate=calc_cone,
    ),
    ShapeSpec(
        id="pyramid",
        formula_volume="V = ⅓ · A_G · h",
        formula_surface_rhs="A_G + M",
        fields=(FieldSpec("h", "field.h", "h"),),
        calculate=calc_pyramid,
        has_note=True,
        supports_polygon_base=True,
        default_sides=4,
    ),
    ShapeSpec(
        id="prism",
        formula_volume="V = A_G · l · sin(α)",
        formula_surface_rhs="2 · A_G + M",
        fields=(FieldSpec("l", "field.l", "l"),),
        calculate=calc_prism,
        has_note=True,
        supports_polygon_base=True,
        default_sides=3,
        supports_tilt_angle=True,
    ),
    ShapeSpec(
        id="sphere",
        formula_volume="V = ⁴⁄₃ · π · r³",
        formula_surface_rhs="4 · π · r²",
        fields=(FieldSpec("r", "field.r", "r"),),
        calculate=calc_sphere,
    ),
)
