"""Modern PySide6 GUI for the 3D geometry calculator.

All math and validation live in geometry.py; this module only handles layout,
styling, user input, and displaying results.
"""

from __future__ import annotations

import math
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from geometry import CalculationResult, SHAPES, ShapeSpec


THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0f172a",
        "sidebar": "#111c33",
        "card": "#1e293b",
        "card_alt": "#162033",
        "border": "#334155",
        "text": "#f1f5f9",
        "muted": "#94a3b8",
        "accent": "#6366f1",
        "accent_hover": "#818cf8",
        "accent_soft": "#242c54",
        "input_bg": "#0f172a",
        "error_bg": "#3b1822",
        "error_text": "#fda4af",
        "note_bg": "#1e293b",
        "note_border": "#6366f1",
        "diagram_fg": "#818cf8",
        "diagram_muted": "#475569",
        "diagram_label": "#e2e8f0",
    },
    "light": {
        "bg": "#f8fafc",
        "sidebar": "#ffffff",
        "card": "#ffffff",
        "card_alt": "#f1f5f9",
        "border": "#e2e8f0",
        "text": "#0f172a",
        "muted": "#64748b",
        "accent": "#4f46e5",
        "accent_hover": "#4338ca",
        "accent_soft": "#eef2ff",
        "input_bg": "#f8fafc",
        "error_bg": "#fef2f2",
        "error_text": "#b91c1c",
        "note_bg": "#eef2ff",
        "note_border": "#4f46e5",
        "diagram_fg": "#4f46e5",
        "diagram_muted": "#94a3b8",
        "diagram_label": "#1e293b",
    },
}


def build_stylesheet(t: dict[str, str]) -> str:
    return f"""
    QMainWindow, QWidget#root, QWidget#scrollContent {{
        background-color: {t['bg']};
        color: {t['text']};
        font-family: "Segoe UI", system-ui, sans-serif;
    }}
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QFrame#sidebar {{
        background-color: {t['sidebar']};
        border-right: 1px solid {t['border']};
    }}
    QLabel#brandTitle {{
        font-size: 20px;
        font-weight: 700;
        color: {t['text']};
    }}
    QLabel#brandSubtitle {{
        font-size: 12px;
        color: {t['muted']};
    }}
    QListWidget#shapeList {{
        background: transparent;
        border: none;
        outline: none;
        font-size: 14px;
    }}
    QListWidget#shapeList::item {{
        color: {t['muted']};
        padding: 11px 14px;
        margin: 2px 0;
        border-radius: 10px;
        font-weight: 500;
    }}
    QListWidget#shapeList::item:hover {{
        background-color: {t['card_alt']};
        color: {t['text']};
    }}
    QListWidget#shapeList::item:selected {{
        background-color: {t['accent_soft']};
        color: {t['accent']};
        font-weight: 700;
    }}
    QPushButton#themeBtn {{
        background-color: {t['card_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 10px;
        padding: 9px 14px;
        font-size: 13px;
        font-weight: 600;
    }}
    QPushButton#themeBtn:hover {{
        border-color: {t['accent']};
    }}
    QLabel#shapeTitle {{
        font-size: 26px;
        font-weight: 700;
        color: {t['text']};
    }}
    QLabel#shapeSubtitle {{
        font-size: 13px;
        color: {t['muted']};
    }}
    QFrame#card {{
        background-color: {t['card']};
        border: 1px solid {t['border']};
        border-radius: 14px;
    }}
    QFrame#metricCard {{
        background-color: {t['card_alt']};
        border: 1px solid {t['border']};
        border-radius: 12px;
    }}
    QLabel#sectionLabel {{
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.6px;
        color: {t['muted']};
    }}
    QLabel#formulaPill {{
        background-color: {t['accent_soft']};
        color: {t['accent']};
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 13px;
        font-weight: 600;
    }}
    QLabel#fieldLabel {{
        font-size: 13px;
        font-weight: 600;
        color: {t['text']};
    }}
    QLabel#unitLabel {{
        font-size: 13px;
        font-weight: 600;
        color: {t['muted']};
        padding: 0 4px;
    }}
    QLineEdit, QSpinBox, QDoubleSpinBox {{
        background-color: {t['input_bg']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 10px;
        padding: 8px 12px;
        font-size: 14px;
    }}
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
        border: 2px solid {t['accent']};
        padding: 7px 11px;
    }}
    QCheckBox {{
        color: {t['text']};
        font-size: 13px;
        font-weight: 600;
        spacing: 8px;
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {t['border']};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: {t['accent']};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {t['accent']};
        border: 2px solid {t['text']};
        width: 16px;
        height: 16px;
        margin: -6px 0;
        border-radius: 9px;
    }}
    QPushButton#primaryBtn {{
        background-color: {t['accent']};
        color: #ffffff;
        border: none;
        border-radius: 10px;
        padding: 10px 20px;
        font-size: 14px;
        font-weight: 600;
    }}
    QPushButton#primaryBtn:hover {{
        background-color: {t['accent_hover']};
    }}
    QPushButton#secondaryBtn {{
        background-color: transparent;
        color: {t['muted']};
        border: 1px solid {t['border']};
        border-radius: 10px;
        padding: 10px 16px;
        font-size: 14px;
        font-weight: 600;
    }}
    QPushButton#secondaryBtn:hover {{
        color: {t['text']};
        border-color: {t['muted']};
    }}
    QLabel#metricTitle {{
        font-size: 12px;
        font-weight: 600;
        color: {t['muted']};
    }}
    QLabel#metricValue {{
        font-size: 22px;
        font-weight: 700;
        color: {t['text']};
    }}
    QLabel#extraInfo {{
        font-size: 12px;
        color: {t['muted']};
        padding-left: 4px;
    }}
    QLabel#errorBanner {{
        background-color: {t['error_bg']};
        color: {t['error_text']};
        border-radius: 10px;
        padding: 9px 12px;
        font-size: 13px;
        font-weight: 500;
    }}
    QLabel#noteBanner {{
        background-color: {t['note_bg']};
        color: {t['text']};
        border-left: 3px solid {t['note_border']};
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
    }}
    """


class ShapeDiagram(QWidget):
    """Lightweight vector wireframe preview for the selected 3D body."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._shape_id = "cube"
        self._num_sides = 4
        self._tilt_angle = 90.0
        self._colors = THEMES["dark"]
        self.setMinimumSize(185, 145)
        self.setMaximumHeight(165)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def set_shape(self, shape_id: str, num_sides: int = 4, tilt_angle: float = 90.0) -> None:
        self._shape_id = shape_id
        self._num_sides = max(3, num_sides)
        self._tilt_angle = tilt_angle
        self.update()

    def set_polygon_sides(self, num_sides: int) -> None:
        self._num_sides = max(3, num_sides)
        self.update()

    def set_tilt_angle(self, angle_deg: float) -> None:
        self._tilt_angle = angle_deg
        self.update()

    def set_theme(self, colors: dict[str, str]) -> None:
        self._colors = colors
        self.update()

    @staticmethod
    def _polygon_ring(cx: float, cy: float, rx: float, ry: float, n: int) -> list[tuple[QPointF, float]]:
        """Generate n vertices on an isometric ellipse with depth value sin(theta)."""
        pts: list[tuple[QPointF, float]] = []
        offset = math.pi / 2 + (math.pi / n if n % 2 == 0 else 0.0)
        for i in range(n):
            theta = offset + 2.0 * math.pi * i / n
            x = cx + rx * math.cos(theta)
            y = cy + ry * math.sin(theta)
            depth = math.sin(theta)  # > 0 is front, < 0 is back
            pts.append((QPointF(x, y), depth))
        return pts

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        solid = QPen(QColor(self._colors["diagram_fg"]), 2.2)
        dashed = QPen(QColor(self._colors["diagram_muted"]), 1.5, Qt.PenStyle.DashLine)
        label_pen = QPen(QColor(self._colors["diagram_label"]), 1.0)
        label_font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
        painter.setFont(label_font)

        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2

        sid = self._shape_id
        if sid == "cube":
            s = 54
            dx, dy = 20, -16
            x0, y0 = cx - s / 2 - dx / 2, cy - s / 2 - dy / 2
            front = QRectF(x0, y0, s, s)
            back = QRectF(x0 + dx, y0 + dy, s, s)
            painter.setPen(dashed)
            painter.drawLine(back.topLeft(), back.bottomLeft())
            painter.drawLine(back.bottomLeft(), back.bottomRight())
            painter.drawLine(front.bottomLeft(), back.bottomLeft())
            painter.setPen(solid)
            painter.drawRect(front)
            painter.drawLine(back.topLeft(), back.topRight())
            painter.drawLine(back.topRight(), back.bottomRight())
            painter.drawLine(front.topLeft(), back.topLeft())
            painter.drawLine(front.topRight(), back.topRight())
            painter.drawLine(front.bottomRight(), back.bottomRight())
            painter.setPen(label_pen)
            painter.drawText(QPointF(front.center().x() - 4, front.bottom() + 15), "a")

        elif sid == "cuboid":
            rw, rh = 72, 42
            dx, dy = 22, -16
            x0, y0 = cx - rw / 2 - dx / 2, cy - rh / 2 - dy / 2
            front = QRectF(x0, y0, rw, rh)
            back = QRectF(x0 + dx, y0 + dy, rw, rh)
            painter.setPen(dashed)
            painter.drawLine(back.topLeft(), back.bottomLeft())
            painter.drawLine(back.bottomLeft(), back.bottomRight())
            painter.drawLine(front.bottomLeft(), back.bottomLeft())
            painter.setPen(solid)
            painter.drawRect(front)
            painter.drawLine(back.topLeft(), back.topRight())
            painter.drawLine(back.topRight(), back.bottomRight())
            painter.drawLine(front.topLeft(), back.topLeft())
            painter.drawLine(front.topRight(), back.topRight())
            painter.drawLine(front.bottomRight(), back.bottomRight())
            painter.setPen(label_pen)
            painter.drawText(QPointF(front.center().x() - 4, front.bottom() + 15), "a")
            painter.drawText(QPointF(front.right() + 14, front.bottom() - 2), "b")
            painter.drawText(QPointF(front.left() - 14, front.center().y() + 4), "c")

        elif sid == "cylinder":
            rx, ry, ch = 36, 12, 68
            top_y, bot_y = cy - ch / 2, cy + ch / 2
            painter.setPen(dashed)
            painter.drawArc(QRectF(cx - rx, bot_y - ry, rx * 2, ry * 2), 0, 180 * 16)
            painter.drawLine(QPointF(cx, top_y), QPointF(cx + rx, top_y))
            painter.setPen(solid)
            painter.drawEllipse(QPointF(cx, top_y), rx, ry)
            painter.drawArc(QRectF(cx - rx, bot_y - ry, rx * 2, ry * 2), 180 * 16, 180 * 16)
            painter.drawLine(QPointF(cx - rx, top_y), QPointF(cx - rx, bot_y))
            painter.drawLine(QPointF(cx + rx, top_y), QPointF(cx + rx, bot_y))
            painter.setPen(label_pen)
            painter.drawText(QPointF(cx + rx / 2 - 3, top_y - 4), "r")
            painter.drawText(QPointF(cx + rx + 8, cy + 4), "h")

        elif sid == "cone":
            rx, ry = 38, 12
            apex = QPointF(cx, cy - 42)
            base_y = cy + 34
            painter.setPen(dashed)
            painter.drawArc(QRectF(cx - rx, base_y - ry, rx * 2, ry * 2), 0, 180 * 16)
            painter.drawLine(apex, QPointF(cx, base_y))
            painter.drawLine(QPointF(cx, base_y), QPointF(cx + rx, base_y))
            painter.setPen(solid)
            painter.drawArc(QRectF(cx - rx, base_y - ry, rx * 2, ry * 2), 180 * 16, 180 * 16)
            painter.drawLine(apex, QPointF(cx - rx, base_y))
            painter.drawLine(apex, QPointF(cx + rx, base_y))
            painter.setPen(label_pen)
            painter.drawText(QPointF(cx - 12, cy + 2), "h")
            painter.drawText(QPointF(cx + rx / 2 - 4, base_y - 4), "r")

        elif sid == "pyramid":
            n = self._num_sides
            base_y = cy + 30
            apex = QPointF(cx, cy - 44)
            ring = self._polygon_ring(cx, base_y, 44, 15, n)

            # Draw height line
            painter.setPen(dashed)
            painter.drawLine(apex, QPointF(cx, base_y))

            # Draw base edges & lateral edges (back dashed, front solid)
            for i in range(n):
                p1, d1 = ring[i]
                p2, d2 = ring[(i + 1) % n]
                painter.setPen(solid if (d1 + d2) >= -0.05 else dashed)
                painter.drawLine(p1, p2)

            for p, d in ring:
                painter.setPen(solid if d >= -0.15 else dashed)
                painter.drawLine(apex, p)

            painter.setPen(label_pen)
            painter.drawText(QPointF(cx + 5, cy - 6), "h")
            painter.drawText(QPointF(cx - 18, base_y + 28), f"{n}-Eck")

        elif sid == "prism":
            n = self._num_sides
            edge_len = 62.0
            alpha = math.radians(max(15.0, min(90.0, self._tilt_angle)))
            dx = edge_len * math.cos(alpha) * 0.75
            dy = edge_len * math.sin(alpha)

            bot_cx = cx - dx / 2.0
            bot_cy = cy + dy / 2.0 + 4.0
            top_cx = cx + dx / 2.0
            top_cy = cy - dy / 2.0 + 4.0

            bot_ring = self._polygon_ring(bot_cx, bot_cy, 36, 12, n)
            top_ring = self._polygon_ring(top_cx, top_cy, 36, 12, n)

            # Bottom base edges
            for i in range(n):
                p1, d1 = bot_ring[i]
                p2, d2 = bot_ring[(i + 1) % n]
                painter.setPen(solid if (d1 + d2) >= -0.05 else dashed)
                painter.drawLine(p1, p2)

            # Connecting lateral edges
            for (pb, db), (pt, _dt) in zip(bot_ring, top_ring):
                painter.setPen(solid if db >= -0.15 else dashed)
                painter.drawLine(pb, pt)

            # Top base polygon (always visible)
            painter.setPen(solid)
            painter.drawPolygon(QPolygonF([pt for pt, _ in top_ring]))

            # Show angle reference if tilted
            painter.setPen(label_pen)
            if self._tilt_angle < 89.5:
                painter.drawText(QPointF(bot_cx - 46, bot_cy - 4), f"α={self._tilt_angle:.0f}°")
            painter.drawText(QPointF(top_cx + 38, (top_cy + bot_cy) / 2 + 4), "l")

        elif sid == "sphere":
            r = 42
            painter.setPen(dashed)
            painter.drawArc(QRectF(cx - r, cy - 13, r * 2, 26), 0, 180 * 16)
            painter.drawLine(QPointF(cx, cy), QPointF(cx + r, cy))
            painter.setPen(solid)
            painter.drawEllipse(QPointF(cx, cy), r, r)
            painter.drawArc(QRectF(cx - r, cy - 13, r * 2, 26), 180 * 16, 180 * 16)
            painter.setPen(label_pen)
            painter.drawText(QPointF(cx + r / 2 - 4, cy - 5), "r")

        painter.end()


def _format_number(value: float) -> str:
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._theme_name = "dark"
        self._current_shape: ShapeSpec = SHAPES[0]
        self._inputs: dict[str, QLineEdit] = {}
        self._base_side_inputs: list[QLineEdit] = []

        # Per-shape remembered polygon/angle settings
        self._side_counts: dict[str, int] = {
            s.id: s.default_sides for s in SHAPES if s.supports_polygon_base
        }
        self._irregular_modes: dict[str, bool] = {
            s.id: False for s in SHAPES if s.supports_polygon_base
        }
        self._tilt_angles: dict[str, float] = {
            s.id: 90.0 for s in SHAPES if s.supports_tilt_angle
        }

        self.setWindowTitle("Körper Rechner")
        self.resize(880, 640)
        self.setMinimumSize(740, 540)

        self._build_ui()
        self._apply_theme()
        self._shape_list.setCurrentRow(0)

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Sidebar ---
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(18, 22, 18, 18)
        sb_layout.setSpacing(14)

        brand_title = QLabel("Körper Rechner")
        brand_title.setObjectName("brandTitle")
        brand_sub = QLabel("Volumen & Oberfläche")
        brand_sub.setObjectName("brandSubtitle")

        brand_box = QVBoxLayout()
        brand_box.setSpacing(2)
        brand_box.addWidget(brand_title)
        brand_box.addWidget(brand_sub)
        sb_layout.addLayout(brand_box)

        self._shape_list = QListWidget()
        self._shape_list.setObjectName("shapeList")
        for shape in SHAPES:
            self._shape_list.addItem(QListWidgetItem(shape.name))
        self._shape_list.currentRowChanged.connect(self._on_shape_changed)
        sb_layout.addWidget(self._shape_list, stretch=1)

        self._theme_btn = QPushButton("☀  Helles Design")
        self._theme_btn.setObjectName("themeBtn")
        self._theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._theme_btn.clicked.connect(self._toggle_theme)
        sb_layout.addWidget(self._theme_btn)

        layout.addWidget(sidebar)

        # --- Scrollable Main Content ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("scrollContent")
        scroll.setWidget(content)

        c_layout = QVBoxLayout(content)
        c_layout.setContentsMargins(28, 24, 28, 24)
        c_layout.setSpacing(16)

        # Header + Diagram card
        header_card = QFrame()
        header_card.setObjectName("card")
        hc_layout = QHBoxLayout(header_card)
        hc_layout.setContentsMargins(20, 16, 20, 16)
        hc_layout.setSpacing(16)

        header_text = QVBoxLayout()
        header_text.setSpacing(6)
        self._shape_title = QLabel()
        self._shape_title.setObjectName("shapeTitle")
        self._shape_subtitle = QLabel()
        self._shape_subtitle.setObjectName("shapeSubtitle")
        self._shape_subtitle.setWordWrap(True)

        formula_row = QHBoxLayout()
        formula_row.setSpacing(8)
        self._formula_v = QLabel()
        self._formula_v.setObjectName("formulaPill")
        self._formula_o = QLabel()
        self._formula_o.setObjectName("formulaPill")
        formula_row.addWidget(self._formula_v)
        formula_row.addWidget(self._formula_o)
        formula_row.addStretch()

        header_text.addWidget(self._shape_title)
        header_text.addWidget(self._shape_subtitle)
        header_text.addSpacing(6)
        header_text.addLayout(formula_row)
        header_text.addStretch()

        self._diagram = ShapeDiagram()
        hc_layout.addLayout(header_text, stretch=1)
        hc_layout.addWidget(self._diagram)
        c_layout.addWidget(header_card)

        # Optional note banner
        self._note_banner = QLabel()
        self._note_banner.setObjectName("noteBanner")
        self._note_banner.setWordWrap(True)
        self._note_banner.hide()
        c_layout.addWidget(self._note_banner)

        # Input card
        input_card = QFrame()
        input_card.setObjectName("card")
        ic_layout = QVBoxLayout(input_card)
        ic_layout.setContentsMargins(20, 16, 20, 18)
        ic_layout.setSpacing(12)

        inp_header = QLabel("EINGABEWERTE")
        inp_header.setObjectName("sectionLabel")
        ic_layout.addWidget(inp_header)

        # Polygon base options (shown for Pyramide & Prisma)
        self._polygon_panel = QWidget()
        poly_layout = QHBoxLayout(self._polygon_panel)
        poly_layout.setContentsMargins(0, 0, 0, 4)
        poly_layout.setSpacing(14)

        sides_lbl = QLabel("Seiten der Grundfläche (n)")
        sides_lbl.setObjectName("fieldLabel")
        self._sides_spin = QSpinBox()
        self._sides_spin.setRange(3, 12)
        self._sides_spin.setFixedWidth(74)
        self._sides_spin.valueChanged.connect(self._on_sides_count_changed)

        self._irregular_cb = QCheckBox("Unterschiedliche Seitenlängen")
        self._irregular_cb.toggled.connect(self._on_irregular_toggled)

        poly_layout.addWidget(sides_lbl)
        poly_layout.addWidget(self._sides_spin)
        poly_layout.addSpacing(8)
        poly_layout.addWidget(self._irregular_cb)
        poly_layout.addStretch()
        self._polygon_panel.hide()
        ic_layout.addWidget(self._polygon_panel)

        # Base side inputs grid (shown for Pyramide & Prisma)
        self._base_sides_widget = QWidget()
        self._base_sides_grid = QGridLayout(self._base_sides_widget)
        self._base_sides_grid.setContentsMargins(0, 0, 0, 4)
        self._base_sides_grid.setHorizontalSpacing(14)
        self._base_sides_grid.setVerticalSpacing(8)
        self._base_sides_widget.hide()
        ic_layout.addWidget(self._base_sides_widget)

        # Standard scalar fields container
        self._fields_container = QVBoxLayout()
        self._fields_container.setSpacing(10)
        ic_layout.addLayout(self._fields_container)

        # Tilt angle panel (shown for Prisma)
        self._angle_panel = QWidget()
        angle_layout = QHBoxLayout(self._angle_panel)
        angle_layout.setContentsMargins(0, 4, 0, 0)
        angle_layout.setSpacing(10)

        angle_lbl = QLabel("Neigungswinkel α")
        angle_lbl.setObjectName("fieldLabel")
        angle_lbl.setFixedWidth(130)

        self._angle_slider = QSlider(Qt.Orientation.Horizontal)
        self._angle_slider.setRange(10, 90)
        self._angle_slider.setValue(90)
        self._angle_slider.valueChanged.connect(self._on_angle_slider_changed)

        self._angle_spin = QDoubleSpinBox()
        self._angle_spin.setRange(1.0, 90.0)
        self._angle_spin.setDecimals(1)
        self._angle_spin.setSingleStep(1.0)
        self._angle_spin.setSuffix("°")
        self._angle_spin.setFixedWidth(88)
        self._angle_spin.valueChanged.connect(self._on_angle_spin_changed)

        angle_layout.addWidget(angle_lbl)
        angle_layout.addWidget(self._angle_slider, stretch=1)
        angle_layout.addWidget(self._angle_spin)
        self._angle_panel.hide()
        ic_layout.addWidget(self._angle_panel)

        self._error_banner = QLabel()
        self._error_banner.setObjectName("errorBanner")
        self._error_banner.setWordWrap(True)
        self._error_banner.hide()
        ic_layout.addWidget(self._error_banner)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self._calc_btn = QPushButton("Berechnen")
        self._calc_btn.setObjectName("primaryBtn")
        self._calc_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._calc_btn.clicked.connect(self._on_calculate)

        self._reset_btn = QPushButton("Zurücksetzen")
        self._reset_btn.setObjectName("secondaryBtn")
        self._reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._reset_btn.clicked.connect(self._on_reset)

        btn_row.addWidget(self._calc_btn)
        btn_row.addWidget(self._reset_btn)
        btn_row.addStretch()
        ic_layout.addLayout(btn_row)

        c_layout.addWidget(input_card)

        # Results row
        results_row = QHBoxLayout()
        results_row.setSpacing(14)

        self._vol_value = self._create_metric_card(results_row, "VOLUMEN")
        self._area_value = self._create_metric_card(results_row, "OBERFLÄCHENINHALT")
        c_layout.addLayout(results_row)

        self._extra_info = QLabel()
        self._extra_info.setObjectName("extraInfo")
        self._extra_info.hide()
        c_layout.addWidget(self._extra_info)

        c_layout.addStretch()

        layout.addWidget(scroll, stretch=1)

    def _create_metric_card(self, parent_layout: QHBoxLayout, title: str) -> QLabel:
        card = QFrame()
        card.setObjectName("metricCard")
        v = QVBoxLayout(card)
        v.setContentsMargins(18, 14, 18, 14)
        v.setSpacing(4)

        lbl = QLabel(title)
        lbl.setObjectName("metricTitle")
        val = QLabel("—")
        val.setObjectName("metricValue")
        val.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        v.addWidget(lbl)
        v.addWidget(val)
        parent_layout.addWidget(card, stretch=1)
        return val

    def _clear_layout(self, target_layout) -> None:
        while target_layout.count():
            item = target_layout.takeAt(0)
            if item.layout():
                self._clear_layout(item.layout())
            elif item.widget():
                item.widget().deleteLater()

    def _rebuild_base_side_inputs(self) -> None:
        previous_values = [edit.text() for edit in self._base_side_inputs]
        self._base_side_inputs.clear()
        self._clear_layout(self._base_sides_grid)

        if not self._current_shape.supports_polygon_base:
            self._base_sides_widget.hide()
            return

        n = self._sides_spin.value()
        irregular = self._irregular_cb.isChecked()
        self._base_sides_widget.show()

        if not irregular:
            lbl = QLabel(f"Grundseite a ({n}×)")
            lbl.setObjectName("fieldLabel")
            lbl.setFixedWidth(130)

            edit = QLineEdit()
            edit.setPlaceholderText("z. B. 5,0")
            if previous_values:
                edit.setText(previous_values[0])
            edit.returnPressed.connect(self._on_calculate)

            unit = QLabel("cm")
            unit.setObjectName("unitLabel")
            unit.setFixedWidth(30)

            row = QHBoxLayout()
            row.setSpacing(10)
            row.addWidget(lbl)
            row.addWidget(edit, stretch=1)
            row.addWidget(unit)
            self._base_sides_grid.addLayout(row, 0, 0, 1, 2)
            self._base_side_inputs.append(edit)
        else:
            for idx in range(n):
                r, c = divmod(idx, 2)
                cell = QHBoxLayout()
                cell.setSpacing(8)

                lbl = QLabel(f"Seite a{idx + 1}")
                lbl.setObjectName("fieldLabel")
                lbl.setFixedWidth(68)

                edit = QLineEdit()
                edit.setPlaceholderText("z. B. 5,0")
                if idx < len(previous_values) and previous_values[idx]:
                    edit.setText(previous_values[idx])
                elif previous_values and previous_values[0]:
                    edit.setText(previous_values[0])
                edit.returnPressed.connect(self._on_calculate)

                unit = QLabel("cm")
                unit.setObjectName("unitLabel")
                unit.setFixedWidth(26)

                cell.addWidget(lbl)
                cell.addWidget(edit, stretch=1)
                cell.addWidget(unit)
                self._base_sides_grid.addLayout(cell, r, c)
                self._base_side_inputs.append(edit)

    def _on_sides_count_changed(self, value: int) -> None:
        if self._current_shape.supports_polygon_base:
            self._side_counts[self._current_shape.id] = value
            self._diagram.set_polygon_sides(value)
            self._rebuild_base_side_inputs()

    def _on_irregular_toggled(self, checked: bool) -> None:
        if self._current_shape.supports_polygon_base:
            self._irregular_modes[self._current_shape.id] = checked
            self._rebuild_base_side_inputs()

    def _on_angle_slider_changed(self, value: int) -> None:
        self._angle_spin.blockSignals(True)
        self._angle_spin.setValue(float(value))
        self._angle_spin.blockSignals(False)
        self._update_tilt_angle(float(value))

    def _on_angle_spin_changed(self, value: float) -> None:
        self._angle_slider.blockSignals(True)
        self._angle_slider.setValue(max(10, int(round(value))))
        self._angle_slider.blockSignals(False)
        self._update_tilt_angle(value)

    def _update_tilt_angle(self, angle: float) -> None:
        if self._current_shape.supports_tilt_angle:
            self._tilt_angles[self._current_shape.id] = angle
            self._diagram.set_tilt_angle(angle)

    def _on_shape_changed(self, row: int) -> None:
        if row < 0 or row >= len(SHAPES):
            return
        shape = SHAPES[row]
        self._current_shape = shape

        self._shape_title.setText(shape.name)
        self._shape_subtitle.setText(shape.subtitle)
        self._formula_v.setText(shape.formula_volume)
        self._formula_o.setText(shape.formula_surface)

        if shape.note:
            self._note_banner.setText(f"Hinweis: {shape.note}")
            self._note_banner.show()
        else:
            self._note_banner.hide()

        # Polygon options
        if shape.supports_polygon_base:
            n = self._side_counts.get(shape.id, shape.default_sides)
            irregular = self._irregular_modes.get(shape.id, False)
            self._sides_spin.blockSignals(True)
            self._sides_spin.setValue(n)
            self._sides_spin.blockSignals(False)
            self._irregular_cb.blockSignals(True)
            self._irregular_cb.setChecked(irregular)
            self._irregular_cb.blockSignals(False)
            self._polygon_panel.show()
            self._base_side_inputs.clear()
            self._rebuild_base_side_inputs()
        else:
            self._polygon_panel.hide()
            self._base_sides_widget.hide()
            self._base_side_inputs.clear()
            self._clear_layout(self._base_sides_grid)

        # Tilt angle options
        angle = 90.0
        if shape.supports_tilt_angle:
            angle = self._tilt_angles.get(shape.id, 90.0)
            self._angle_slider.blockSignals(True)
            self._angle_slider.setValue(max(10, int(round(angle))))
            self._angle_slider.blockSignals(False)
            self._angle_spin.blockSignals(True)
            self._angle_spin.setValue(angle)
            self._angle_spin.blockSignals(False)
            self._angle_panel.show()
        else:
            self._angle_panel.hide()

        self._diagram.set_shape(
            shape.id,
            num_sides=self._side_counts.get(shape.id, shape.default_sides),
            tilt_angle=angle,
        )

        # Scalar fields
        self._inputs.clear()
        self._clear_layout(self._fields_container)
        for field in shape.fields:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(10)

            lbl = QLabel(field.label)
            lbl.setObjectName("fieldLabel")
            lbl.setFixedWidth(130)

            edit = QLineEdit()
            edit.setPlaceholderText("z. B. 5,0")
            edit.returnPressed.connect(self._on_calculate)

            unit = QLabel(field.unit)
            unit.setObjectName("unitLabel")
            unit.setFixedWidth(30)

            row_layout.addWidget(lbl)
            row_layout.addWidget(edit, stretch=1)
            row_layout.addWidget(unit)
            self._fields_container.addLayout(row_layout)
            self._inputs[field.key] = edit

        self._error_banner.hide()
        self._set_result(None)
        if self._base_side_inputs:
            self._base_side_inputs[0].setFocus()
        elif shape.fields:
            self._inputs[shape.fields[0].key].setFocus()

    def _parse_float(self, edit: QLineEdit, label: str) -> float:
        raw = edit.text().strip().replace(",", ".")
        if not raw:
            raise ValueError(f"Bitte gib einen Wert für '{label}' ein.")
        try:
            return float(raw)
        except ValueError as exc:
            raise ValueError(f"'{edit.text().strip()}' ist keine gültige Zahl.") from exc

    def _on_calculate(self) -> None:
        kwargs: dict[str, object] = {}
        try:
            if self._current_shape.supports_polygon_base:
                n = self._sides_spin.value()
                if not self._irregular_cb.isChecked():
                    val = self._parse_float(self._base_side_inputs[0], "Grundseite a")
                    kwargs["sides"] = [val] * n
                else:
                    kwargs["sides"] = [
                        self._parse_float(edit, f"Seite a{idx + 1}")
                        for idx, edit in enumerate(self._base_side_inputs)
                    ]

            for field in self._current_shape.fields:
                kwargs[field.key] = self._parse_float(self._inputs[field.key], field.label)

            if self._current_shape.supports_tilt_angle:
                kwargs["angle_deg"] = self._angle_spin.value()

            result = self._current_shape.calculate(**kwargs)
        except ValueError as err:
            self._error_banner.setText(str(err))
            self._error_banner.show()
            self._set_result(None)
            return

        self._error_banner.hide()
        self._set_result(result)

    def _on_reset(self) -> None:
        for edit in self._base_side_inputs:
            edit.clear()
        for edit in self._inputs.values():
            edit.clear()
        if self._current_shape.supports_tilt_angle:
            self._angle_spin.setValue(90.0)
        self._error_banner.hide()
        self._set_result(None)
        if self._base_side_inputs:
            self._base_side_inputs[0].setFocus()
        elif self._current_shape.fields:
            self._inputs[self._current_shape.fields[0].key].setFocus()

    def _set_result(self, result: CalculationResult | None) -> None:
        if result is None:
            self._vol_value.setText("—")
            self._vol_value.setToolTip("")
            self._area_value.setText("—")
            self._area_value.setToolTip("")
            self._extra_info.hide()
            return
        self._vol_value.setText(f"{_format_number(result.volume)} cm³")
        self._vol_value.setToolTip(f"Exakt: {result.volume:.6f} cm³")
        self._area_value.setText(f"{_format_number(result.surface_area)} cm²")
        self._area_value.setToolTip(f"Exakt: {result.surface_area:.6f} cm²")
        if result.extra:
            self._extra_info.setText(result.extra)
            self._extra_info.show()
        else:
            self._extra_info.hide()

    def _toggle_theme(self) -> None:
        self._theme_name = "light" if self._theme_name == "dark" else "dark"
        self._apply_theme()

    def _apply_theme(self) -> None:
        colors = THEMES[self._theme_name]
        self.setStyleSheet(build_stylesheet(colors))
        self._diagram.set_theme(colors)
        if self._theme_name == "dark":
            self._theme_btn.setText("☀  Helles Design")
        else:
            self._theme_btn.setText("☾  Dunkles Design")


def launch() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
