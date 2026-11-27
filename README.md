# Körper Rechner (Firsteverproject)

A desktop 3D geometry calculator built with **Python** and **PySide6** that computes the **volume** (*Volumen*, cm³) and **surface area** (*Oberflächeninhalt*, cm²) of common 3D bodies.

## Features

- **7 supported 3D shapes**:
  - **Würfel** (Cube)
  - **Quader** (Cuboid)
  - **Zylinder** (Cylinder)
  - **Kegel** (Cone)
  - **Pyramide** (Pyramid) — configurable $n$-sided base ($n = 3 \dots 12$), regular or individual side lengths
  - **Prisma** (Prism) — configurable $n$-sided base ($n = 3 \dots 12$), regular or individual side lengths, plus adjustable inclination angle $\alpha$ (`1°`–`90°`) for oblique prisms
  - **Kugel** (Sphere)
- **Live 3D wireframe diagrams** that update as you switch shapes, change base sides, or tilt a prism
- **Unit selector (`mm`, `cm`, `dm`, `m`) + automatic Liter/mL conversion** ($1\,\text{dm}^3 = 1\,\text{L}$)
- **One-click Copy buttons** on result cards
- **Collapsible calculation history** with **CSV export**
- **Formula reference & input validation** (supports both `,` and `.` decimal separators)
- **Dark & Light theme** toggle
- **German / English (DE / EN)** live language toggle

## Project Structure

The calculation logic, translations, and GUI are cleanly separated:

| File | Purpose |
| --- | --- |
| `geometry.py` | Pure math engine, polygon solver, input validation, and shape registry (no GUI imports). |
| `i18n.py` | German & English translations and locale-aware number formatting (no GUI imports). |
| `gui.py` | PySide6 presentation layer (`MainWindow`, dynamic forms, `ShapeDiagram`, theming). |
| `main.py` | Minimal entry point that launches the application. |
| `test_geometry.py` | Unit tests for the calculation engine (`unittest`). |
| `requirements.txt` | Python package dependencies. |

## Requirements

- Python 3.10+
- `PySide6`

## Installation & Usage

```powershell
py -m pip install -r requirements.txt
py main.py
```

## Running Tests

```powershell
py -m unittest discover
```
