"""
HeartBeat v4.0 - Refined Brutalism Design

DESIGN PHILOSOPHY:
- Refined Brutalism: raw concrete aesthetics meets elegant minimalism
- Monochromatic palette with surgical accent colors
- Bold typography, sharp edges, no rounded corners
- Grid-based layout with intentional asymmetry
- High contrast, maximum readability
"""

import flet as ft
from flet import Colors, BorderSide, BoxShadow, Offset
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from models.user_profile import UserProfile, Sex, FitnessLevel, MedicalConditions
from models.activity import (
    create_rest_activity,
    create_walk_activity,
    create_run_activity,
    Activity,
    ActivityType,
    SwimParameters,
    BoxingParameters,
)
from simulation.engine import SimulationEngine
from utils.signal_generator import generate_ecg_with_peaks
from signal_analysis.peak_detector import PeakDetector
from signal_analysis.quality_metrics import calculate_detection_metrics, calculate_hr_error


# === BRUTALIST COLOR PALETTE ===
class BrutalistColors:
    """Refined Brutalism color scheme"""
    # Base
    CONCRETE = "#1a1a1a"        # Deep black concrete
    CONCRETE_LIGHT = "#2d2d2d"  # Lighter concrete
    CONCRETE_MEDIUM = "#3d3d3d" # Medium concrete
    RAW_WHITE = "#f5f5f5"       # Off-white, not pure
    STEEL = "#8a8a8a"           # Steel gray

    # Accents - surgical precision
    BLOOD = "#ff3b3b"           # Heart/danger - pure red
    PULSE = "#00ff88"           # Life/success - neon green
    OXYGEN = "#00d4ff"          # Breathing - cyan
    WARNING = "#ffcc00"         # Warning - yellow

    # Functional
    GRID_LINE = "#333333"       # Grid lines
    BORDER = "#4a4a4a"          # Borders


class HeartBeatApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "HEARTBEAT // CARDIAC SIMULATION SYSTEM"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.bgcolor = BrutalistColors.CONCRETE
        self.page.padding = 0

        # Window settings
        self.page.window.width = 1800
        self.page.window.height = 1000
        self.page.window.min_width = 1400
        self.page.window.min_height = 800

        # Engine
        self.engine = None
        self.current_activity_type = "rest"

        # User parameters
        self.height_val = 175
        self.weight_val = 70.0
        self.age_val = 30
        self.sex_val = "male"
        self.fitness_val = "intermediate"
        self.stress_val = 0
        self.fatigue_val = 0
        self.speed_val = 10.0

        # NEW: Simulation time settings
        self.target_duration_minutes = 30  # Target simulation duration
        self.elapsed_time = 0

        # History for charts
        self.history_size = 60
        self.time_history = []
        self.hr_history = []
        self.breathing_history = []

        # Session timing
        self.session_start_time = None
        self.calculated_fatigue = 0

        # ECG analysis
        self.ecg_time = []
        self.ecg_signal = []
        self.peak_detector = PeakDetector(sampling_rate=250)

        # Validation metrics
        self.sensitivity = 0.0
        self.precision = 0.0
        self.hr_error_percent = 0.0

        # Time-based analysis data
        self.interval_stats = {
            'intervals': [],  # List of interval data
            'current_interval': 0,
            'interval_duration': 60  # 1 minute intervals
        }

        self.build_ui()

    def brutalist_container(self, content, **kwargs):
        """Create a brutalist-style container"""
        defaults = {
            'bgcolor': BrutalistColors.CONCRETE_LIGHT,
            'border': ft.border.all(2, BrutalistColors.BORDER),
            'border_radius': 0,  # NO rounded corners - brutalism!
            'padding': 20,
        }
        defaults.update(kwargs)
        return ft.Container(content=content, **defaults)

    def brutalist_text(self, text, size=14, color=BrutalistColors.RAW_WHITE, weight=ft.FontWeight.NORMAL, **kwargs):
        """Create brutalist typography"""
        return ft.Text(
            text,
            size=size,
            color=color,
            weight=weight,
            font_family="Consolas",  # Monospace for brutalist feel
            **kwargs
        )

    def build_ui(self):
        """Build the brutalist interface"""

        # === HEADER BAR ===
        header = ft.Container(
            content=ft.Row([
                ft.Container(
                    content=self.brutalist_text(
                        "HEARTBEAT",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=BrutalistColors.BLOOD
                    ),
                    padding=ft.padding.only(left=30)
                ),
                ft.Container(
                    content=self.brutalist_text(
                        "// CARDIAC SIMULATION SYSTEM v4.0",
                        size=16,
                        color=BrutalistColors.STEEL
                    ),
                ),
                ft.Container(expand=True),
                # Timer display in header
                ft.Container(
                    content=ft.Row([
                        self.brutalist_text("ELAPSED:", size=12, color=BrutalistColors.STEEL),
                        ft.Container(width=10),
                    ]),
                ),
            ], alignment=ft.MainAxisAlignment.START),
            bgcolor=BrutalistColors.CONCRETE,
            height=60,
            border=ft.border.only(bottom=BorderSide(3, BrutalistColors.BLOOD)),
            padding=ft.padding.symmetric(horizontal=20, vertical=10)
        )

        # Create timer text separately for updating
        self.timer_display = self.brutalist_text(
            "00:00:00",
            size=24,
            weight=ft.FontWeight.BOLD,
            color=BrutalistColors.PULSE
        )

        # Target time display
        self.target_display = self.brutalist_text(
            f"/ {self.target_duration_minutes:02d}:00",
            size=16,
            color=BrutalistColors.STEEL
        )

        # Progress indicator
        self.progress_bar = ft.ProgressBar(
            value=0,
            width=200,
            height=4,
            color=BrutalistColors.PULSE,
            bgcolor=BrutalistColors.GRID_LINE
        )

        # Update header with timer
        header = ft.Container(
            content=ft.Row([
                ft.Container(
                    content=self.brutalist_text(
                        "HEARTBEAT",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=BrutalistColors.BLOOD
                    ),
                    padding=ft.padding.only(left=10)
                ),
                self.brutalist_text(
                    "// CARDIAC SIMULATION SYSTEM v4.0",
                    size=14,
                    color=BrutalistColors.STEEL
                ),
                ft.Container(expand=True),
                ft.Column([
                    ft.Row([
                        self.timer_display,
                        self.target_display,
                    ], spacing=5),
                    self.progress_bar,
                ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.END),
                ft.Container(width=20),
            ], alignment=ft.MainAxisAlignment.START),
            bgcolor=BrutalistColors.CONCRETE,
            height=70,
            border=ft.border.only(bottom=BorderSide(3, BrutalistColors.BLOOD)),
            padding=ft.padding.symmetric(horizontal=20, vertical=10)
        )

        # === LEFT PANEL - PARAMETERS ===
        left_panel = self.build_parameters_panel()

        # === CENTER - MAIN DISPLAY ===
        center_panel = self.build_main_display()

        # === RIGHT PANEL - ANALYSIS ===
        right_panel = self.build_analysis_panel()

        # === MAIN LAYOUT ===
        main_content = ft.Row([
            ft.Container(content=left_panel, width=320),
            ft.Container(content=center_panel, expand=True),
            ft.Container(content=right_panel, width=350),
        ], spacing=0, expand=True)

        # Full layout
        self.page.add(
            ft.Column([
                header,
                ft.Container(content=main_content, expand=True, padding=0),
            ], spacing=0, expand=True)
        )

    def build_parameters_panel(self):
        """Build the left parameters panel"""

        # Section header
        def section_header(text):
            return ft.Container(
                content=self.brutalist_text(text, size=12, color=BrutalistColors.STEEL, weight=ft.FontWeight.BOLD),
                bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                padding=ft.padding.symmetric(horizontal=15, vertical=8),
                border=ft.border.only(left=BorderSide(4, BrutalistColors.BLOOD)),
                margin=ft.margin.only(bottom=10)
            )

        # Parameter row
        def param_row(label, control, value_text):
            return ft.Column([
                ft.Row([
                    self.brutalist_text(label, size=11, color=BrutalistColors.STEEL),
                    ft.Container(expand=True),
                    value_text,
                ]),
                control,
            ], spacing=5)

        # Height
        self.height_label = self.brutalist_text(f"{self.height_val} CM", size=14, color=BrutalistColors.RAW_WHITE, weight=ft.FontWeight.BOLD)
        self.height_slider = ft.Slider(
            min=140, max=220, value=175,
            active_color=BrutalistColors.BLOOD,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_height
        )

        # Weight
        self.weight_label = self.brutalist_text(f"{self.weight_val:.1f} KG", size=14, color=BrutalistColors.RAW_WHITE, weight=ft.FontWeight.BOLD)
        self.weight_slider = ft.Slider(
            min=40, max=150, value=70,
            active_color=BrutalistColors.BLOOD,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_weight
        )

        # Age
        self.age_label = self.brutalist_text(f"{self.age_val} YRS", size=14, color=BrutalistColors.RAW_WHITE, weight=ft.FontWeight.BOLD)
        self.age_slider = ft.Slider(
            min=18, max=80, value=30,
            active_color=BrutalistColors.BLOOD,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_age
        )

        # Stress
        self.stress_label = self.brutalist_text(f"{self.stress_val}%", size=14, color=BrutalistColors.WARNING, weight=ft.FontWeight.BOLD)
        self.stress_slider = ft.Slider(
            min=0, max=100, value=0,
            active_color=BrutalistColors.WARNING,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_stress
        )

        # === NEW: TARGET DURATION ===
        self.duration_label = self.brutalist_text(f"{self.target_duration_minutes} MIN", size=14, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)
        self.duration_slider = ft.Slider(
            min=5, max=120, value=30,
            divisions=23,  # 5-minute steps
            active_color=BrutalistColors.PULSE,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_duration
        )

        # Fatigue indicator (auto-calculated)
        self.fatigue_indicator = ft.Container(
            content=ft.Row([
                self.brutalist_text("FATIGUE:", size=11, color=BrutalistColors.STEEL),
                ft.Container(expand=True),
                self.brutalist_text("0%", size=14, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD),
            ]),
            bgcolor=BrutalistColors.CONCRETE_MEDIUM,
            padding=10,
            border=ft.border.all(1, BrutalistColors.GRID_LINE)
        )
        self.fatigue_text = self.fatigue_indicator.content.controls[2]

        # Activity selection
        self.activity_radio = ft.RadioGroup(
            content=ft.Column([
                ft.Radio(value="rest", label="REST", fill_color=BrutalistColors.PULSE, label_style=ft.TextStyle(color=BrutalistColors.RAW_WHITE, size=12)),
                ft.Radio(value="walk", label="WALK", fill_color=BrutalistColors.PULSE, label_style=ft.TextStyle(color=BrutalistColors.RAW_WHITE, size=12)),
                ft.Radio(value="run", label="RUN", fill_color=BrutalistColors.PULSE, label_style=ft.TextStyle(color=BrutalistColors.RAW_WHITE, size=12)),
                ft.Radio(value="swim", label="SWIM", fill_color=BrutalistColors.PULSE, label_style=ft.TextStyle(color=BrutalistColors.RAW_WHITE, size=12)),
                ft.Radio(value="boxing", label="BOXING", fill_color=BrutalistColors.PULSE, label_style=ft.TextStyle(color=BrutalistColors.RAW_WHITE, size=12)),
            ], spacing=2),
            value="rest",
            on_change=self.activity_changed
        )

        # Speed/Intensity slider
        self.speed_label = self.brutalist_text(f"{self.speed_val:.1f} KM/H", size=14, color=BrutalistColors.OXYGEN, weight=ft.FontWeight.BOLD)
        self.speed_slider = ft.Slider(
            min=2, max=25, value=10,
            active_color=BrutalistColors.OXYGEN,
            inactive_color=BrutalistColors.GRID_LINE,
            thumb_color=BrutalistColors.RAW_WHITE,
            on_change=self.update_speed
        )

        # Control buttons
        self.start_btn = ft.Container(
            content=self.brutalist_text("START", size=16, weight=ft.FontWeight.BOLD, color=BrutalistColors.CONCRETE),
            bgcolor=BrutalistColors.PULSE,
            padding=ft.padding.symmetric(horizontal=40, vertical=15),
            on_click=self.start_simulation,
            ink=True,
            border=ft.border.all(2, BrutalistColors.PULSE)
        )

        self.stop_btn = ft.Container(
            content=self.brutalist_text("STOP", size=16, weight=ft.FontWeight.BOLD, color=BrutalistColors.RAW_WHITE),
            bgcolor=BrutalistColors.BLOOD,
            padding=ft.padding.symmetric(horizontal=40, vertical=15),
            on_click=self.stop_simulation,
            ink=True,
            border=ft.border.all(2, BrutalistColors.BLOOD)
        )

        return ft.Container(
            content=ft.Column([
                section_header("SUBJECT PARAMETERS"),
                param_row("HEIGHT", self.height_slider, self.height_label),
                param_row("WEIGHT", self.weight_slider, self.weight_label),
                param_row("AGE", self.age_slider, self.age_label),
                param_row("STRESS LEVEL", self.stress_slider, self.stress_label),
                ft.Container(height=10),

                section_header("SIMULATION TIME"),
                param_row("TARGET DURATION", self.duration_slider, self.duration_label),
                self.fatigue_indicator,
                ft.Container(height=10),

                section_header("ACTIVITY MODE"),
                self.activity_radio,
                ft.Container(height=10),
                param_row("INTENSITY", self.speed_slider, self.speed_label),
                ft.Container(height=20),

                section_header("CONTROL"),
                ft.Row([self.start_btn, self.stop_btn], spacing=10),
            ], spacing=5, scroll=ft.ScrollMode.AUTO),
            bgcolor=BrutalistColors.CONCRETE_LIGHT,
            border=ft.border.only(right=BorderSide(2, BrutalistColors.BORDER)),
            padding=15,
            expand=True
        )

    def build_main_display(self):
        """Build the main display with charts"""

        # HR Chart
        self.hr_chart = ft.LineChart(
            data_series=[
                ft.LineChartData(
                    data_points=[],
                    stroke_width=2,
                    color=BrutalistColors.BLOOD,
                    curved=False,  # Brutalist - no curves!
                    stroke_cap_round=False,
                )
            ],
            border=ft.border.all(1, BrutalistColors.GRID_LINE),
            horizontal_grid_lines=ft.ChartGridLines(
                interval=20, color=BrutalistColors.GRID_LINE, width=1
            ),
            vertical_grid_lines=ft.ChartGridLines(
                interval=5, color=BrutalistColors.GRID_LINE, width=1
            ),
            left_axis=ft.ChartAxis(
                labels_size=35,
                title=ft.Text("BPM", size=10, color=BrutalistColors.STEEL),
                title_size=30,
            ),
            bottom_axis=ft.ChartAxis(labels_size=0),
            tooltip_bgcolor=BrutalistColors.CONCRETE,
            min_y=40,
            max_y=200,
            min_x=0,
            max_x=30,
            bgcolor=BrutalistColors.CONCRETE,
        )

        # Breathing Chart
        self.breathing_chart = ft.LineChart(
            data_series=[
                ft.LineChartData(
                    data_points=[],
                    stroke_width=2,
                    color=BrutalistColors.OXYGEN,
                    curved=False,
                    stroke_cap_round=False,
                )
            ],
            border=ft.border.all(1, BrutalistColors.GRID_LINE),
            horizontal_grid_lines=ft.ChartGridLines(
                interval=10, color=BrutalistColors.GRID_LINE, width=1
            ),
            vertical_grid_lines=ft.ChartGridLines(
                interval=5, color=BrutalistColors.GRID_LINE, width=1
            ),
            left_axis=ft.ChartAxis(
                labels_size=35,
                title=ft.Text("BR/M", size=10, color=BrutalistColors.STEEL),
                title_size=30,
            ),
            bottom_axis=ft.ChartAxis(labels_size=0),
            tooltip_bgcolor=BrutalistColors.CONCRETE,
            min_y=0,
            max_y=80,
            min_x=0,
            max_x=30,
            bgcolor=BrutalistColors.CONCRETE,
        )

        # ECG Chart - main feature
        self.ecg_chart = ft.LineChart(
            data_series=[
                ft.LineChartData(
                    data_points=[],
                    stroke_width=1.5,
                    color=BrutalistColors.PULSE,
                    curved=False,
                    stroke_cap_round=False,
                )
            ],
            border=ft.border.all(2, BrutalistColors.PULSE),
            horizontal_grid_lines=ft.ChartGridLines(
                interval=0.5, color=BrutalistColors.GRID_LINE, width=1
            ),
            vertical_grid_lines=ft.ChartGridLines(
                interval=1.0, color=BrutalistColors.GRID_LINE, width=1
            ),
            left_axis=ft.ChartAxis(
                labels_size=35,
                title=ft.Text("mV", size=12, color=BrutalistColors.STEEL),
                title_size=35,
            ),
            bottom_axis=ft.ChartAxis(
                labels_size=30,
                title=ft.Text("TIME (s)", size=10, color=BrutalistColors.STEEL),
                title_size=25,
            ),
            tooltip_bgcolor=BrutalistColors.CONCRETE,
            min_y=-0.5,
            max_y=1.5,
            min_x=0,
            max_x=10.0,
            bgcolor=BrutalistColors.CONCRETE,
        )

        # Metrics bar
        self.hr_value = self.brutalist_text("---", size=48, color=BrutalistColors.BLOOD, weight=ft.FontWeight.BOLD)
        self.breathing_value = self.brutalist_text("---", size=32, color=BrutalistColors.OXYGEN, weight=ft.FontWeight.BOLD)
        self.vo2_value = self.brutalist_text("---", size=24, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)
        self.calories_value = self.brutalist_text("---", size=24, color=BrutalistColors.WARNING, weight=ft.FontWeight.BOLD)
        self.zone_text = self.brutalist_text("---", size=14, color=BrutalistColors.STEEL)

        metrics_bar = ft.Container(
            content=ft.Row([
                ft.Column([
                    self.brutalist_text("HEART RATE", size=10, color=BrutalistColors.STEEL),
                    ft.Row([self.hr_value, self.brutalist_text("BPM", size=14, color=BrutalistColors.STEEL)], spacing=5),
                ], spacing=0),
                ft.VerticalDivider(width=2, color=BrutalistColors.GRID_LINE),
                ft.Column([
                    self.brutalist_text("BREATHING", size=10, color=BrutalistColors.STEEL),
                    ft.Row([self.breathing_value, self.brutalist_text("BR/M", size=12, color=BrutalistColors.STEEL)], spacing=5),
                ], spacing=0),
                ft.VerticalDivider(width=2, color=BrutalistColors.GRID_LINE),
                ft.Column([
                    self.brutalist_text("VO2", size=10, color=BrutalistColors.STEEL),
                    ft.Row([self.vo2_value, self.brutalist_text("L/MIN", size=10, color=BrutalistColors.STEEL)], spacing=5),
                ], spacing=0),
                ft.VerticalDivider(width=2, color=BrutalistColors.GRID_LINE),
                ft.Column([
                    self.brutalist_text("CALORIES", size=10, color=BrutalistColors.STEEL),
                    ft.Row([self.calories_value, self.brutalist_text("KCAL", size=10, color=BrutalistColors.STEEL)], spacing=5),
                ], spacing=0),
                ft.Container(expand=True),
                ft.Column([
                    self.brutalist_text("ZONE", size=10, color=BrutalistColors.STEEL),
                    self.zone_text,
                ], spacing=0),
            ], spacing=30, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=BrutalistColors.CONCRETE_MEDIUM,
            padding=20,
            border=ft.border.all(1, BrutalistColors.GRID_LINE)
        )

        # Warning display
        self.warning_container = ft.Container(
            content=self.brutalist_text("", size=14, color=BrutalistColors.BLOOD),
            bgcolor=BrutalistColors.CONCRETE,
            padding=10,
            visible=False,
            border=ft.border.all(2, BrutalistColors.BLOOD)
        )
        self.warning_text = self.warning_container.content

        return ft.Container(
            content=ft.Column([
                # Metrics bar at top
                metrics_bar,
                self.warning_container,

                # HR and Breathing charts side by side
                ft.Row([
                    ft.Column([
                        ft.Container(
                            content=self.brutalist_text("HEART RATE // REAL-TIME", size=11, color=BrutalistColors.BLOOD),
                            bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                            padding=ft.padding.symmetric(horizontal=10, vertical=5),
                            border=ft.border.only(left=BorderSide(3, BrutalistColors.BLOOD))
                        ),
                        ft.Container(
                            content=self.hr_chart,
                            expand=True,
                            bgcolor=BrutalistColors.CONCRETE,
                            border=ft.border.all(1, BrutalistColors.GRID_LINE),
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        ),
                    ], expand=True, spacing=5),
                    ft.Column([
                        ft.Container(
                            content=self.brutalist_text("BREATHING RATE // REAL-TIME", size=11, color=BrutalistColors.OXYGEN),
                            bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                            padding=ft.padding.symmetric(horizontal=10, vertical=5),
                            border=ft.border.only(left=BorderSide(3, BrutalistColors.OXYGEN))
                        ),
                        ft.Container(
                            content=self.breathing_chart,
                            expand=True,
                            bgcolor=BrutalistColors.CONCRETE,
                            border=ft.border.all(1, BrutalistColors.GRID_LINE),
                            clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        ),
                    ], expand=True, spacing=5),
                ], spacing=10, expand=True),

                # ECG chart
                ft.Container(
                    content=self.brutalist_text("ECG SIGNAL // MEDICAL ANALYSIS [10s WINDOW]", size=11, color=BrutalistColors.PULSE),
                    bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                    padding=ft.padding.symmetric(horizontal=10, vertical=5),
                    border=ft.border.only(left=BorderSide(3, BrutalistColors.PULSE))
                ),
                ft.Container(
                    content=self.ecg_chart,
                    height=250,
                    bgcolor=BrutalistColors.CONCRETE,
                    border=ft.border.all(2, BrutalistColors.PULSE),
                    clip_behavior=ft.ClipBehavior.HARD_EDGE,
                ),
            ], spacing=10, expand=True),
            bgcolor=BrutalistColors.CONCRETE,
            padding=15,
            expand=True
        )

    def build_analysis_panel(self):
        """Build the right analysis panel with time-based stats"""

        def section_header(text, color=BrutalistColors.PULSE):
            return ft.Container(
                content=self.brutalist_text(text, size=11, color=color, weight=ft.FontWeight.BOLD),
                bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                padding=ft.padding.symmetric(horizontal=10, vertical=8),
                border=ft.border.only(left=BorderSide(4, color)),
                margin=ft.margin.only(bottom=10)
            )

        # Validation metrics
        self.sensitivity_text = self.brutalist_text("---%", size=20, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)
        self.precision_text = self.brutalist_text("---%", size=20, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)
        self.f1_text = self.brutalist_text("---", size=20, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)
        self.hr_error_text = self.brutalist_text("---%", size=20, color=BrutalistColors.PULSE, weight=ft.FontWeight.BOLD)

        validation_grid = ft.Column([
            ft.Row([
                ft.Column([
                    self.brutalist_text("SENSITIVITY", size=9, color=BrutalistColors.STEEL),
                    self.sensitivity_text,
                ], spacing=2, expand=True),
                ft.Column([
                    self.brutalist_text("PRECISION", size=9, color=BrutalistColors.STEEL),
                    self.precision_text,
                ], spacing=2, expand=True),
            ]),
            ft.Row([
                ft.Column([
                    self.brutalist_text("F1 SCORE", size=9, color=BrutalistColors.STEEL),
                    self.f1_text,
                ], spacing=2, expand=True),
                ft.Column([
                    self.brutalist_text("HR ERROR", size=9, color=BrutalistColors.STEEL),
                    self.hr_error_text,
                ], spacing=2, expand=True),
            ]),
        ], spacing=15)

        # === TIME-BASED ANALYSIS ===
        self.interval_analysis_text = self.brutalist_text(
            "Waiting for data...",
            size=11,
            color=BrutalistColors.STEEL
        )

        # Average stats container
        self.avg_hr_text = self.brutalist_text("---", size=16, color=BrutalistColors.BLOOD, weight=ft.FontWeight.BOLD)
        self.max_hr_text = self.brutalist_text("---", size=16, color=BrutalistColors.BLOOD, weight=ft.FontWeight.BOLD)
        self.min_hr_text = self.brutalist_text("---", size=16, color=BrutalistColors.BLOOD, weight=ft.FontWeight.BOLD)
        self.avg_breathing_text = self.brutalist_text("---", size=16, color=BrutalistColors.OXYGEN, weight=ft.FontWeight.BOLD)

        stats_grid = ft.Column([
            ft.Row([
                ft.Column([
                    self.brutalist_text("AVG HR", size=9, color=BrutalistColors.STEEL),
                    self.avg_hr_text,
                ], spacing=2, expand=True),
                ft.Column([
                    self.brutalist_text("MAX HR", size=9, color=BrutalistColors.STEEL),
                    self.max_hr_text,
                ], spacing=2, expand=True),
            ]),
            ft.Row([
                ft.Column([
                    self.brutalist_text("MIN HR", size=9, color=BrutalistColors.STEEL),
                    self.min_hr_text,
                ], spacing=2, expand=True),
                ft.Column([
                    self.brutalist_text("AVG BREATH", size=9, color=BrutalistColors.STEEL),
                    self.avg_breathing_text,
                ], spacing=2, expand=True),
            ]),
        ], spacing=15)

        # Interval breakdown
        self.intervals_container = ft.Column([
            self.brutalist_text("No intervals recorded", size=10, color=BrutalistColors.STEEL)
        ], spacing=5, scroll=ft.ScrollMode.AUTO)

        # Formula display
        self.formula_container = ft.Container(
            content=ft.Column([
                self.brutalist_text("KARVONEN METHOD:", size=10, color=BrutalistColors.OXYGEN, weight=ft.FontWeight.BOLD),
                self.brutalist_text("HR = HRrest + (Reserve x Intensity)", size=9, color=BrutalistColors.STEEL),
                ft.Container(height=5),
                self.brutalist_text("", size=9, color=BrutalistColors.RAW_WHITE),  # Dynamic formula
            ], spacing=3),
            bgcolor=BrutalistColors.CONCRETE_MEDIUM,
            padding=10,
            border=ft.border.all(1, BrutalistColors.GRID_LINE)
        )
        self.formula_text = self.formula_container.content.controls[3]

        return ft.Container(
            content=ft.Column([
                section_header("SIGNAL VALIDATION", BrutalistColors.PULSE),
                validation_grid,
                ft.Container(height=15),

                section_header("SESSION STATISTICS", BrutalistColors.OXYGEN),
                stats_grid,
                ft.Container(height=15),

                section_header("TIME INTERVAL ANALYSIS", BrutalistColors.WARNING),
                self.interval_analysis_text,
                ft.Container(
                    content=self.intervals_container,
                    height=150,
                    bgcolor=BrutalistColors.CONCRETE_MEDIUM,
                    padding=10,
                    border=ft.border.all(1, BrutalistColors.GRID_LINE)
                ),
                ft.Container(height=15),

                section_header("CALCULATION", BrutalistColors.STEEL),
                self.formula_container,
            ], spacing=5, scroll=ft.ScrollMode.AUTO),
            bgcolor=BrutalistColors.CONCRETE_LIGHT,
            border=ft.border.only(left=BorderSide(2, BrutalistColors.BORDER)),
            padding=15,
            expand=True
        )

    # === EVENT HANDLERS ===

    def update_height(self, e):
        self.height_val = int(e.control.value)
        self.height_label.value = f"{self.height_val} CM"
        self.page.update()
        self.recreate_profile()

    def update_weight(self, e):
        self.weight_val = float(e.control.value)
        self.weight_label.value = f"{self.weight_val:.1f} KG"
        self.page.update()
        self.recreate_profile()

    def update_age(self, e):
        self.age_val = int(e.control.value)
        self.age_label.value = f"{self.age_val} YRS"
        self.page.update()
        self.recreate_profile()

    def update_stress(self, e):
        self.stress_val = int(e.control.value)
        self.stress_label.value = f"{self.stress_val}%"
        self.page.update()
        self.recreate_profile()

    def update_duration(self, e):
        self.target_duration_minutes = int(e.control.value)
        self.duration_label.value = f"{self.target_duration_minutes} MIN"
        self.target_display.value = f"/ {self.target_duration_minutes:02d}:00"
        self.page.update()

    def update_speed(self, e):
        self.speed_val = float(e.control.value)
        self.speed_label.value = f"{self.speed_val:.1f} KM/H"
        self.page.update()
        if self.engine and self.engine.running:
            self.change_activity()

    def activity_changed(self, e):
        self.current_activity_type = e.control.value
        if self.engine and self.engine.running:
            self.change_activity()

    def recreate_profile(self):
        """Recreate profile with new parameters"""
        if not self.engine or not self.engine.running:
            return

        old_current_hr = self.engine.current_hr if self.engine else None
        old_current_breathing = self.engine.current_breathing if self.engine else None
        current_activity = self.engine.activity if self.engine else create_rest_activity()

        self.engine.stop()

        profile = UserProfile(
            height=self.height_val,
            weight=self.weight_val,
            age=self.age_val,
            sex=Sex.MALE if self.sex_val == "male" else Sex.FEMALE,
            fitness_level=FitnessLevel.INTERMEDIATE,
            stress_level=self.stress_val,
            fatigue_level=self.fatigue_val,
            medical_conditions=MedicalConditions()
        )

        self.engine = SimulationEngine(profile, current_activity, update_interval=0.5)

        if old_current_hr is not None:
            self.engine.current_hr = old_current_hr
            self.engine.current_breathing = old_current_breathing

        self.engine.subscribe(self.update_display)
        self.engine.start()

    def start_simulation(self, e):
        """Start the simulation"""
        self.session_start_time = time.time()
        self.elapsed_time = 0
        self.time_history = []
        self.hr_history = []
        self.breathing_history = []
        self.calculated_fatigue = 0

        # Reset interval analysis
        self.interval_stats = {
            'intervals': [],
            'current_interval': 0,
            'interval_duration': 60,
            'current_data': {'hr': [], 'breathing': []}
        }

        # Clear charts
        self.hr_chart.data_series[0].data_points = []
        self.breathing_chart.data_series[0].data_points = []
        self.ecg_chart.data_series[0].data_points = []

        # Reset metrics
        self.sensitivity = 0.0
        self.precision = 0.0
        self.hr_error_percent = 0.0

        # Reset displays
        self.timer_display.value = "00:00:00"
        self.progress_bar.value = 0
        self.warning_container.visible = False

        # Disable parameter sliders during simulation
        self.height_slider.disabled = True
        self.weight_slider.disabled = True
        self.age_slider.disabled = True
        self.duration_slider.disabled = True

        self.page.update()

        # Create profile
        profile = UserProfile(
            height=self.height_val,
            weight=self.weight_val,
            age=self.age_val,
            sex=Sex.MALE if self.sex_val == "male" else Sex.FEMALE,
            fitness_level=FitnessLevel.INTERMEDIATE,
            stress_level=self.stress_val,
            fatigue_level=self.fatigue_val,
            medical_conditions=MedicalConditions()
        )

        activity = create_rest_activity()

        self.engine = SimulationEngine(profile, activity, update_interval=0.5)
        self.engine.subscribe(self.update_display)
        self.engine.start()

        # Snackbar notification
        snack = ft.SnackBar(
            content=ft.Text(f"SIMULATION STARTED // TARGET: {self.target_duration_minutes} MINUTES", color=BrutalistColors.CONCRETE),
            bgcolor=BrutalistColors.PULSE
        )
        self.page.overlay.append(snack)
        snack.open = True
        self.page.update()

    def stop_simulation(self, e):
        """Stop the simulation"""
        if self.engine:
            summary = self.engine.get_summary()
            self.engine.stop()

            # Clear histories
            self.time_history = []
            self.hr_history = []
            self.breathing_history = []

            # Clear charts
            self.hr_chart.data_series[0].data_points = []
            self.breathing_chart.data_series[0].data_points = []
            self.ecg_chart.data_series[0].data_points = []

            # Reset timer
            self.timer_display.value = "00:00:00"
            self.progress_bar.value = 0

            # Enable sliders
            self.height_slider.disabled = False
            self.weight_slider.disabled = False
            self.age_slider.disabled = False
            self.duration_slider.disabled = False

            if summary:
                msg = (
                    f"SIMULATION COMPLETE // "
                    f"DURATION: {summary['total_duration']:.1f}s // "
                    f"CALORIES: {summary['total_calories']} KCAL // "
                    f"AVG HR: {summary['avg_heart_rate']:.0f} BPM"
                )
                snack = ft.SnackBar(
                    content=ft.Text(msg, color=BrutalistColors.CONCRETE),
                    bgcolor=BrutalistColors.OXYGEN
                )
                self.page.overlay.append(snack)
                snack.open = True

            self.page.update()

    def change_activity(self):
        """Change activity type"""
        if not self.engine:
            return

        if self.current_activity_type == "rest":
            activity = create_rest_activity()
        elif self.current_activity_type == "walk":
            activity = create_walk_activity(speed=self.speed_val, incline=0)
        elif self.current_activity_type == "run":
            activity = create_run_activity(speed=self.speed_val, incline=0)
        elif self.current_activity_type == "swim":
            intensity_map = {
                range(2, 5): "easy",
                range(5, 10): "medium",
                range(10, 26): "hard"
            }
            intensity = "medium"
            for speed_range, intensity_val in intensity_map.items():
                if int(self.speed_val) in speed_range:
                    intensity = intensity_val
                    break
            activity = Activity(
                type=ActivityType.SWIM,
                parameters=SwimParameters(style="crawl", intensity=intensity)
            )
        elif self.current_activity_type == "boxing":
            pace = int(20 + (self.speed_val / 25) * 80)
            activity = Activity(
                type=ActivityType.BOXING,
                parameters=BoxingParameters(intensity="bag", pace=pace)
            )
        else:
            activity = create_rest_activity()

        self.engine.set_activity(activity)

    def update_interval_analysis(self, hr, breathing, current_time):
        """Update time-based interval analysis"""
        interval_duration = self.interval_stats['interval_duration']
        current_interval = int(current_time / interval_duration)

        # Initialize current data if needed
        if 'current_data' not in self.interval_stats:
            self.interval_stats['current_data'] = {'hr': [], 'breathing': []}

        # Add current data
        self.interval_stats['current_data']['hr'].append(hr)
        self.interval_stats['current_data']['breathing'].append(breathing)

        # Check if we've completed an interval
        if current_interval > self.interval_stats['current_interval']:
            # Calculate stats for completed interval
            if len(self.interval_stats['current_data']['hr']) > 0:
                import numpy as np
                hr_data = self.interval_stats['current_data']['hr']
                breathing_data = self.interval_stats['current_data']['breathing']

                interval_data = {
                    'interval': self.interval_stats['current_interval'] + 1,
                    'avg_hr': np.mean(hr_data),
                    'max_hr': np.max(hr_data),
                    'min_hr': np.min(hr_data),
                    'avg_breathing': np.mean(breathing_data),
                    'start_time': self.interval_stats['current_interval'] * interval_duration,
                    'end_time': (self.interval_stats['current_interval'] + 1) * interval_duration
                }

                self.interval_stats['intervals'].append(interval_data)

            # Reset for new interval
            self.interval_stats['current_interval'] = current_interval
            self.interval_stats['current_data'] = {'hr': [], 'breathing': []}

        # Update interval display
        self.update_interval_display()

    def update_interval_display(self):
        """Update the interval analysis display"""
        intervals = self.interval_stats['intervals']

        if not intervals:
            self.intervals_container.controls = [
                self.brutalist_text("Recording interval 1...", size=10, color=BrutalistColors.STEEL)
            ]
            return

        # Build interval list
        interval_controls = []
        for interval in intervals[-5:]:  # Show last 5 intervals
            start_min = int(interval['start_time'] / 60)
            end_min = int(interval['end_time'] / 60)

            interval_row = ft.Container(
                content=ft.Row([
                    self.brutalist_text(f"{start_min:02d}-{end_min:02d}m", size=9, color=BrutalistColors.STEEL),
                    ft.Container(expand=True),
                    self.brutalist_text(f"{interval['avg_hr']:.0f}", size=11, color=BrutalistColors.BLOOD, weight=ft.FontWeight.BOLD),
                    self.brutalist_text("BPM", size=8, color=BrutalistColors.STEEL),
                    ft.Container(width=10),
                    self.brutalist_text(f"{interval['avg_breathing']:.0f}", size=11, color=BrutalistColors.OXYGEN, weight=ft.FontWeight.BOLD),
                    self.brutalist_text("BR", size=8, color=BrutalistColors.STEEL),
                ]),
                padding=ft.padding.symmetric(vertical=3),
                border=ft.border.only(bottom=BorderSide(1, BrutalistColors.GRID_LINE))
            )
            interval_controls.append(interval_row)

        self.intervals_container.controls = interval_controls

    def check_danger_zones(self, metrics, profile):
        """Check for dangerous HR zones"""
        hr = metrics['heart_rate']
        max_hr = metrics['max_heart_rate']
        bmi = profile.bmi

        warnings = []

        critical_state = metrics.get('critical_state', {})
        risk_level = critical_state.get('risk_level', 'NORM')
        time_to_collapse = critical_state.get('time_to_collapse_minutes')

        if time_to_collapse is not None:
            if risk_level == "CRITICAL":
                warnings.append(f"CRITICAL STATE! TIME TO COLLAPSE: {time_to_collapse:.1f} MIN! STOP IMMEDIATELY!")
            elif risk_level == "DANGER":
                warnings.append(f"DANGER ZONE! Time to critical: {time_to_collapse:.1f} MIN. Reduce intensity!")
            elif risk_level == "EXHAUSTION":
                warnings.append(f"HIGH FATIGUE! Time to exhaustion: {time_to_collapse:.1f} MIN")

        hr_percent = (hr / max_hr) * 100
        if bmi >= 30 and hr_percent > 85:
            warnings.append(f"HR AT {hr_percent:.0f}% MAX! HIGH RISK FOR OBESITY!")

        if hr_percent > 95:
            warnings.append("CRITICAL HR ZONE! STOP NOW!")

        return " | ".join(warnings) if warnings else ""

    def update_display(self, metrics):
        """Update display with new metrics"""

        # Check for collapse
        if metrics.get("collapsed", False):
            collapse_reason = metrics.get("collapse_reason", "Cardiovascular collapse!")

            def close_dialog(e):
                self.page.close(dialog)

            dialog = ft.AlertDialog(
                modal=True,
                title=ft.Text("CARDIOVASCULAR COLLAPSE", color=BrutalistColors.BLOOD, size=24, weight=ft.FontWeight.BOLD),
                content=ft.Text(collapse_reason, size=14, color=BrutalistColors.RAW_WHITE),
                actions=[
                    ft.TextButton("UNDERSTOOD", on_click=close_dialog),
                ],
                bgcolor=BrutalistColors.CONCRETE,
            )

            self.page.open(dialog)
            self.page.update()
            return

        # Update timer
        current_time = time.time() - self.session_start_time if self.session_start_time else 0
        self.elapsed_time = current_time
        hours = int(current_time // 3600)
        minutes = int((current_time % 3600) // 60)
        seconds = int(current_time % 60)
        self.timer_display.value = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

        # Update progress
        target_seconds = self.target_duration_minutes * 60
        progress = min(1.0, current_time / target_seconds) if target_seconds > 0 else 0
        self.progress_bar.value = progress

        # Check if target reached
        if current_time >= target_seconds and self.engine and self.engine.running:
            self.progress_bar.color = BrutalistColors.WARNING

        # Update fatigue
        self.calculated_fatigue = metrics.get('fatigue', 0)
        self.fatigue_val = int(self.calculated_fatigue)

        if self.calculated_fatigue < 30:
            fatigue_color = BrutalistColors.PULSE
        elif self.calculated_fatigue < 60:
            fatigue_color = BrutalistColors.WARNING
        else:
            fatigue_color = BrutalistColors.BLOOD

        self.fatigue_text.value = f"{self.calculated_fatigue:.0f}%"
        self.fatigue_text.color = fatigue_color

        # Add to history
        self.time_history.append(current_time)
        self.hr_history.append(metrics['heart_rate'])
        self.breathing_history.append(metrics['breathing_rate'])

        # Limit history size
        if len(self.time_history) > self.history_size:
            self.time_history.pop(0)
            self.hr_history.pop(0)
            self.breathing_history.pop(0)

        # Update time-based analysis
        self.update_interval_analysis(metrics['heart_rate'], metrics['breathing_rate'], current_time)

        # Update charts
        if len(self.time_history) > 0:
            if current_time > 30:
                time_offset = self.time_history[-1] - 30
                normalized_time = [t - time_offset for t in self.time_history]
            else:
                normalized_time = self.time_history

            self.hr_chart.min_x = 0
            self.hr_chart.max_x = 30
            self.breathing_chart.min_x = 0
            self.breathing_chart.max_x = 30

            # Filter out points with X < 0 to prevent drawing in axis area
            self.hr_chart.data_series[0].data_points = [
                ft.LineChartDataPoint(t, hr) for t, hr in zip(normalized_time, self.hr_history) if t >= 0
            ]

            self.breathing_chart.data_series[0].data_points = [
                ft.LineChartDataPoint(t, br) for t, br in zip(normalized_time, self.breathing_history) if t >= 0
            ]

        # Update ECG
        if self.engine and self.engine.running:
            current_hr = metrics['heart_rate']

            try:
                ecg_data = generate_ecg_with_peaks(
                    heart_rate=current_hr,
                    duration=10.0,
                    sampling_rate=250,
                    hrv=0.05,
                    snr_db=None
                )

                detected_peaks, detected_peak_times, detected_hr = self.peak_detector.detect(ecg_data['ecg_signal'])

                true_peaks = ecg_data['r_peak_indices']
                detection_metrics = calculate_detection_metrics(true_peaks, detected_peaks, tolerance=5)
                hr_error_metrics = calculate_hr_error(ecg_data['true_hr'], detected_hr)

                self.sensitivity = detection_metrics['sensitivity']
                self.precision = detection_metrics['precision']
                self.hr_error_percent = hr_error_metrics['error_percent']

                ecg_time = ecg_data['time']
                ecg_signal = ecg_data['ecg_signal']

                self.ecg_chart.data_series[0].data_points = [
                    ft.LineChartDataPoint(t, v) for t, v in zip(ecg_time, ecg_signal)
                ]

                # Update validation metrics
                f1_score = detection_metrics['f1_score']
                self.sensitivity_text.value = f"{self.sensitivity:.1f}%"
                self.precision_text.value = f"{self.precision:.1f}%"
                self.f1_text.value = f"{f1_score:.3f}"
                self.hr_error_text.value = f"{self.hr_error_percent:.2f}%"

                # Color based on quality
                if self.sensitivity >= 95.0 and self.precision >= 95.0:
                    quality_color = BrutalistColors.PULSE
                elif self.sensitivity >= 90.0 and self.precision >= 90.0:
                    quality_color = BrutalistColors.WARNING
                else:
                    quality_color = BrutalistColors.BLOOD

                self.sensitivity_text.color = quality_color
                self.precision_text.color = quality_color
                self.f1_text.color = quality_color
                self.hr_error_text.color = quality_color

            except Exception as e:
                pass

        # Update main metrics display
        self.hr_value.value = str(metrics['heart_rate'])
        self.breathing_value.value = f"{metrics['breathing_rate']:.1f}"
        self.vo2_value.value = f"{metrics['vo2']:.2f}"
        self.calories_value.value = str(metrics['calories'])

        # Zone display
        zone_name = metrics['zone_name'].upper()
        zone_colors = {
            'REST': BrutalistColors.OXYGEN,
            'FAT BURN': BrutalistColors.PULSE,
            'AEROBIC': BrutalistColors.WARNING,
            'ANAEROBIC': BrutalistColors.BLOOD,
            'MAXIMUM': BrutalistColors.BLOOD,
        }
        self.zone_text.value = zone_name
        self.zone_text.color = zone_colors.get(zone_name, BrutalistColors.STEEL)

        # Update session statistics
        if len(self.hr_history) > 0:
            import numpy as np
            self.avg_hr_text.value = f"{np.mean(self.hr_history):.0f}"
            self.max_hr_text.value = f"{np.max(self.hr_history):.0f}"
            self.min_hr_text.value = f"{np.min(self.hr_history):.0f}"
            self.avg_breathing_text.value = f"{np.mean(self.breathing_history):.1f}"

        # Warnings
        if self.engine and self.engine.profile:
            warning = self.check_danger_zones(metrics, self.engine.profile)
            if warning:
                self.warning_text.value = warning
                self.warning_container.visible = True
            else:
                self.warning_container.visible = False

        # Update formula display
        reserve = metrics['max_heart_rate'] - metrics['resting_heart_rate']
        activity = self.engine.activity if self.engine else None
        intensity = activity.get_intensity_multiplier() if activity else 0

        self.formula_text.value = (
            f"HR = {metrics['resting_heart_rate']} + ({reserve} x {intensity:.3f}) = {metrics['heart_rate']} BPM"
        )

        self.page.update()


def main(page: ft.Page):
    app = HeartBeatApp(page)


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.FLET_APP)
