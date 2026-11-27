"""Pure geometry calculation engine (completely independent of the GUI)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Sequence


@dataclass(frozen=True)
class FieldSpec:
    """Describes a single numeric input parameter for a 3D shape."""

    key: str
    label: str
    symbol: str
    unit: str = "cm"


@dataclass(frozen=True)
class CalculationResult:
    """Holds the computed volume (cm³), surface area (cm²), and optional extra info."""

    volume: float
    surface_area: float
    extra: str | None = None


@dataclass(frozen=True)
class ShapeSpec:
    """Metadata and calculation function for a 3D geometric body."""

    id: str
    name: str
    subtitle: str
    formula_volume: str
    formula_surface: str
    fields: tuple[FieldSpec, ...]
    calculate: Callable[..., CalculationResult]
    note: str | None = None
    supports_polygon_base: bool = False
    default_sides: int = 4
    supports_tilt_angle: bool = False


def _validate_positive(**values: float) -> None:
    for name, value in values.items():
        if not math.isfinite(value):
            raise ValueError(f"Ungültiger Wert für '{name}'.")
        if value <= 0:
            raise ValueError(f"Der Wert für '{name}' muss größer als 0 sein.")


def _validate_sides(sides: Sequence[float]) -> list[float]:
    if len(sides) < 3:
        raise ValueError("Eine Grundfläche muss mindestens 3 Seiten haben.")
    cleaned: list[float] = []
    for idx, val in enumerate(sides, start=1):
        if not math.isfinite(val) or val <= 0:
            raise ValueError(f"Seite a{idx} muss größer als 0 sein.")
        cleaned.append(float(val))
    longest = max(cleaned)
    rest = sum(cleaned) - longest
    if longest >= rest:
        raise ValueError(
            "Ungültige Seitenlängen: Die längste Seite muss kürzer sein als die Summe aller anderen Seiten."
        )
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
    # Fast path for regular polygon (all sides equal)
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

    # Sum of central angles at r = r_min (where max_side subtends pi)
    other_sum_at_min = sum(
        2.0 * half_angle(s, r_min) for i, s in enumerate(sides) if i != max_idx
    )

    if other_sum_at_min >= math.pi:
        # Circumcenter lies inside (or on) the polygon: sum(2 * asin(a_i / 2R)) = 2*pi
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
        # Circumcenter lies outside the polygon:
        # 2*asin(max_side / 2R) = sum_{i != max_idx} 2*asin(a_i / 2R)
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

    # Place vertices on the circle of radius R to get exact edge orientations
    vertex_angles: list[float] = []
    if other_sum_at_min >= math.pi:
        theta = 0.0
        for ca in central_angles:
            vertex_angles.append(theta)
            theta += ca
    else:
        # Walk along all non-max edges in cyclic order starting right after max_idx
        ordered = [(max_idx + 1 + k) % n for k in range(n - 1)]
        theta_map: dict[int, float] = {}
        theta = 0.0
        for idx in ordered:
            theta_map[idx] = theta
            theta += central_angles[idx]
        # Closing edge from max_idx back to ordered[0] subtends central_angles[max_idx]
        theta_map[max_idx] = theta
        vertex_angles = [theta_map[i] for i in range(n)]

    # Compute unit direction angle of each edge from consecutive vertices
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


def calc_pyramid(h: float, sides: Sequence[float] | None = None, a: float | None = None) -> CalculationResult:
    """Right pyramid over a regular or cyclic n-gon base (apex over circumcenter)."""
    _validate_positive(h=h)
    if sides is None:
        if a is None:
            raise ValueError("Bitte gib mindestens eine Grundseite an.")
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
        extra=f"Grundfläche ({len(cleaned_sides)}-Eck): {base_area:.2f} cm²",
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
    """Right or oblique prism over a regular or cyclic n-gon base.

    Args:
        l: Length of the lateral edge connecting the two bases.
        sides: Sequence of base side lengths (length >= 3).
        a: Optional single side length (defaults to equilateral triangle if sides is None).
        angle_deg: Inclination angle of the lateral edge to the base plane in (0, 90].
    """
    _validate_positive(l=l)
    if not math.isfinite(angle_deg) or not (0.0 < angle_deg <= 90.0):
        raise ValueError("Der Neigungswinkel α muss zwischen 0° und 90° liegen.")
    if sides is None:
        if a is None:
            raise ValueError("Bitte gib mindestens eine Grundseite an.")
        sides = [a, a, a]
    cleaned_sides = _validate_sides(sides)
    base_area, _radius, _edge_distances, edge_angles = _solve_cyclic_polygon(cleaned_sides)

    alpha = math.radians(angle_deg)
    sin_a = math.sin(alpha)
    cos_a = math.cos(alpha)
    height = l * sin_a

    volume = base_area * height
    # Exact 3D area of each lateral parallelogram face:
    # |(a_i * u_i) x v| = a_i * l * sqrt(sin^2(alpha) + cos^2(alpha) * sin^2(phi_i))
    lateral_area = sum(
        s * l * math.sqrt(sin_a * sin_a + (cos_a * math.sin(phi)) ** 2)
        for s, phi in zip(cleaned_sides, edge_angles)
    )
    surface_area = 2.0 * base_area + lateral_area

    extra_parts = [f"Grundfläche ({len(cleaned_sides)}-Eck): {base_area:.2f} cm²"]
    if angle_deg < 90.0:
        extra_parts.append(f"Höhe h = {height:.2f} cm (bei α = {angle_deg:.1f}°)")
    return CalculationResult(
        volume=volume,
        surface_area=surface_area,
        extra="  •  ".join(extra_parts),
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
        name="Würfel",
        subtitle="Sechs gleich große quadratische Flächen",
        formula_volume="V = a³",
        formula_surface="O = 6 · a²",
        fields=(FieldSpec("a", "Seitenlänge a", "a"),),
        calculate=calc_cube,
    ),
    ShapeSpec(
        id="cuboid",
        name="Quader",
        subtitle="Rechteckiger Körper mit drei Kantenlängen",
        formula_volume="V = a · b · c",
        formula_surface="O = 2 · (ab + bc + ac)",
        fields=(
            FieldSpec("a", "Seite a", "a"),
            FieldSpec("b", "Seite b", "b"),
            FieldSpec("c", "Seite c", "c"),
        ),
        calculate=calc_cuboid,
    ),
    ShapeSpec(
        id="cylinder",
        name="Zylinder",
        subtitle="Kreisförmige Grund- und Deckfläche",
        formula_volume="V = π · r² · h",
        formula_surface="O = 2 · π · r · (r + h)",
        fields=(
            FieldSpec("r", "Radius r", "r"),
            FieldSpec("h", "Höhe h", "h"),
        ),
        calculate=calc_cylinder,
    ),
    ShapeSpec(
        id="cone",
        name="Kegel",
        subtitle="Kreisförmige Grundfläche mit Spitze",
        formula_volume="V = ⅓ · π · r² · h",
        formula_surface="O = π · r · (r + s)",
        fields=(
            FieldSpec("r", "Radius r", "r"),
            FieldSpec("h", "Höhe h", "h"),
        ),
        calculate=calc_cone,
    ),
    ShapeSpec(
        id="pyramid",
        name="Pyramide",
        subtitle="n-eckige Grundfläche mit zentraler Spitze",
        formula_volume="V = ⅓ · A_G · h",
        formula_surface="O = A_G + M",
        fields=(FieldSpec("h", "Höhe h", "h"),),
        calculate=calc_pyramid,
        supports_polygon_base=True,
        default_sides=4,
        note="Wähle die Anzahl der Grundseiten (n ≥ 3). Bei unterschiedlichen Seitenlängen wird ein Sehnenvieleck angenommen.",
    ),
    ShapeSpec(
        id="prism",
        name="Prisma",
        subtitle="Gerades oder schiefes n-seitiges Prisma",
        formula_volume="V = A_G · l · sin(α)",
        formula_surface="O = 2 · A_G + M",
        fields=(FieldSpec("l", "Seitenkante l", "l"),),
        calculate=calc_prism,
        supports_polygon_base=True,
        default_sides=3,
        supports_tilt_angle=True,
        note="Bei α = 90° ist das Prisma gerade (l = h). Bei α < 90° neigen sich die Verbindungskanten zur Grundfläche.",
    ),
    ShapeSpec(
        id="sphere",
        name="Kugel",
        subtitle="Perfekt symmetrischer runder Körper",
        formula_volume="V = ⁴⁄₃ · π · r³",
        formula_surface="O = 4 · π · r²",
        fields=(FieldSpec("r", "Radius r", "r"),),
        calculate=calc_sphere,
    ),
)
