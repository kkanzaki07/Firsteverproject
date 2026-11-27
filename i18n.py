"""Internationalization (DE / EN) strings and helpers (GUI-independent)."""

from __future__ import annotations

SUPPORTED_LANGUAGES: tuple[str, ...] = ("de", "en")

TRANSLATIONS: dict[str, dict[str, str]] = {
    "de": {
        "app_title": "Körper Rechner",
        "app_subtitle": "Volumen & Oberfläche",
        "theme_to_light": "☀  Helles Design",
        "theme_to_dark": "☾  Dunkles Design",
        "lang_switch": "🌐  English",
        "section_inputs": "EINGABEWERTE",
        "base_sides_label": "Seiten der Grundfläche (n)",
        "irregular_sides": "Unterschiedliche Seitenlängen",
        "base_side_regular": "Grundseite a ({n}×)",
        "base_side_indexed": "Seite a{i}",
        "tilt_angle_label": "Neigungswinkel α",
        "placeholder_number": "z. B. 5,0",
        "btn_calculate": "Berechnen",
        "btn_reset": "Zurücksetzen",
        "metric_volume": "VOLUMEN",
        "metric_surface": "OBERFLÄCHENINHALT",
        "note_prefix": "Hinweis: {text}",
        "exact_tooltip": "Exakt: {value} {unit}",
        "extra_base_area": "Grundfläche ({n}-Eck): {area} {unit}²",
        "extra_height": "Höhe h = {height} {unit} (bei α = {angle}°)",
        "diagram_polygon": "{n}-Eck",
        "unit_label": "Einheit",
        "btn_copy": "Kopieren",
        "btn_copied": "✓ Kopiert",
        "history_toggle": "Verlauf ({count})",
        "btn_export_csv": "CSV exportieren",
        "btn_clear_history": "Leeren",
        "csv_dialog_title": "Verlauf als CSV speichern",
        "csv_col_time": "Zeit",
        "csv_col_shape": "Körper",
        "csv_col_inputs": "Eingaben",
        "csv_col_volume": "Volumen",
        "csv_col_liters": "Fassungsvermögen",
        "csv_col_surface": "Oberfläche",
        # Shapes
        "shape.cube.name": "Würfel",
        "shape.cube.subtitle": "Sechs gleich große quadratische Flächen",
        "shape.cuboid.name": "Quader",
        "shape.cuboid.subtitle": "Rechteckiger Körper mit drei Kantenlängen",
        "shape.cylinder.name": "Zylinder",
        "shape.cylinder.subtitle": "Kreisförmige Grund- und Deckfläche",
        "shape.cone.name": "Kegel",
        "shape.cone.subtitle": "Kreisförmige Grundfläche mit Spitze",
        "shape.pyramid.name": "Pyramide",
        "shape.pyramid.subtitle": "n-eckige Grundfläche mit zentraler Spitze",
        "shape.pyramid.note": "Wähle die Anzahl der Grundseiten (n ≥ 3). Bei unterschiedlichen Seitenlängen wird ein Sehnenvieleck angenommen.",
        "shape.prism.name": "Prisma",
        "shape.prism.subtitle": "Gerades oder schiefes n-seitiges Prisma",
        "shape.prism.note": "Bei α = 90° ist das Prisma gerade (l = h). Bei α < 90° neigen sich die Verbindungskanten zur Grundfläche.",
        "shape.sphere.name": "Kugel",
        "shape.sphere.subtitle": "Perfekt symmetrischer runder Körper",
        # Formula prefixes
        "surface_symbol": "O",
        # Fields
        "field.a_cube": "Seitenlänge a",
        "field.a": "Seite a",
        "field.b": "Seite b",
        "field.c": "Seite c",
        "field.r": "Radius r",
        "field.h": "Höhe h",
        "field.l": "Seitenkante l",
        # Errors
        "err.empty": "Bitte gib einen Wert für '{label}' ein.",
        "err.not_a_number": "'{raw}' ist keine gültige Zahl.",
        "err.invalid_value": "Ungültiger Wert für '{name}'.",
        "err.must_be_positive": "Der Wert für '{name}' muss größer als 0 sein.",
        "err.min_sides": "Eine Grundfläche muss mindestens 3 Seiten haben.",
        "err.side_positive": "Seite a{idx} muss größer als 0 sein.",
        "err.polygon_inequality": "Ungültige Seitenlängen: Die längste Seite muss kürzer sein als die Summe aller anderen Seiten.",
        "err.missing_base": "Bitte gib mindestens eine Grundseite an.",
        "err.invalid_angle": "Der Neigungswinkel α muss zwischen 0° und 90° liegen.",
    },
    "en": {
        "app_title": "3D Shape Calculator",
        "app_subtitle": "Volume & Surface Area",
        "theme_to_light": "☀  Light Theme",
        "theme_to_dark": "☾  Dark Theme",
        "lang_switch": "🌐  Deutsch",
        "section_inputs": "DIMENSIONS",
        "base_sides_label": "Base sides (n)",
        "irregular_sides": "Different side lengths",
        "base_side_regular": "Base side a ({n}×)",
        "base_side_indexed": "Side a{i}",
        "tilt_angle_label": "Tilt angle α",
        "placeholder_number": "e.g. 5.0",
        "btn_calculate": "Calculate",
        "btn_reset": "Reset",
        "metric_volume": "VOLUME",
        "metric_surface": "SURFACE AREA",
        "note_prefix": "Note: {text}",
        "exact_tooltip": "Exact: {value} {unit}",
        "extra_base_area": "Base area ({n}-gon): {area} {unit}²",
        "extra_height": "Height h = {height} {unit} (at α = {angle}°)",
        "diagram_polygon": "{n}-gon",
        "unit_label": "Unit",
        "btn_copy": "Copy",
        "btn_copied": "✓ Copied",
        "history_toggle": "History ({count})",
        "btn_export_csv": "Export CSV",
        "btn_clear_history": "Clear",
        "csv_dialog_title": "Save History as CSV",
        "csv_col_time": "Time",
        "csv_col_shape": "Shape",
        "csv_col_inputs": "Inputs",
        "csv_col_volume": "Volume",
        "csv_col_liters": "Capacity",
        "csv_col_surface": "Surface Area",
        # Shapes
        "shape.cube.name": "Cube",
        "shape.cube.subtitle": "Six equal square faces",
        "shape.cuboid.name": "Cuboid",
        "shape.cuboid.subtitle": "Rectangular box with three edge lengths",
        "shape.cylinder.name": "Cylinder",
        "shape.cylinder.subtitle": "Circular top and bottom bases",
        "shape.cone.name": "Cone",
        "shape.cone.subtitle": "Circular base tapering to an apex",
        "shape.pyramid.name": "Pyramid",
        "shape.pyramid.subtitle": "n-sided polygon base with central apex",
        "shape.pyramid.note": "Choose the number of base sides (n ≥ 3). For unequal side lengths, a cyclic polygon base is assumed.",
        "shape.prism.name": "Prism",
        "shape.prism.subtitle": "Right or oblique n-sided prism",
        "shape.prism.note": "At α = 90° the prism is upright (l = h). At α < 90° the connecting edges tilt relative to the base.",
        "shape.sphere.name": "Sphere",
        "shape.sphere.subtitle": "Perfectly symmetrical round solid",
        # Formula prefixes
        "surface_symbol": "A",
        # Fields
        "field.a_cube": "Side length a",
        "field.a": "Side a",
        "field.b": "Side b",
        "field.c": "Side c",
        "field.r": "Radius r",
        "field.h": "Height h",
        "field.l": "Lateral edge l",
        # Errors
        "err.empty": "Please enter a value for '{label}'.",
        "err.not_a_number": "'{raw}' is not a valid number.",
        "err.invalid_value": "Invalid value for '{name}'.",
        "err.must_be_positive": "The value for '{name}' must be greater than 0.",
        "err.min_sides": "A polygon base must have at least 3 sides.",
        "err.side_positive": "Side a{idx} must be greater than 0.",
        "err.polygon_inequality": "Invalid side lengths: the longest side must be shorter than the sum of the other sides.",
        "err.missing_base": "Please provide at least one base side length.",
        "err.invalid_angle": "The tilt angle α must be between 0° and 90°.",
    },
}


def tr(lang: str, key: str, **kwargs: object) -> str:
    """Translate a key for the given language code, falling back to German."""
    table = TRANSLATIONS.get(lang, TRANSLATIONS["de"])
    template = table.get(key, TRANSLATIONS["de"].get(key, key))
    return template.format(**kwargs) if kwargs else template


def format_number(value: float, lang: str, decimals: int = 2) -> str:
    """Format a float with locale-appropriate decimal & thousands separators."""
    formatted = f"{value:,.{decimals}f}"
    if lang == "de":
        return formatted.replace(",", " ").replace(".", ",")
    return formatted
