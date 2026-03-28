import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from pandas.io.formats.style import Styler

RACE_DAY = date(2026, 4, 25)

PHASES = [
    ("Phase 1: Base Building Block", 7),
    ("Phase 2: Lactic Tolerance", 7),
    ("Phase 3: Peaking", 7),
    ("Phase 4: Taper", 7),
]

STANDARD_PLAN_START_DATE = RACE_DAY - timedelta(days=sum(length for _, length in PHASES) - 1)
CUSTOM_START_DATE: date | None = None
RUNNER_1_NAME = "James"
RUNNER_2_NAME = "Ali"
ACTUAL_RESULTS_PATH = Path(__file__).with_name("actual_results.json")

PLAN_OVERRIDES: dict[str, dict[str, str]] = {
        "2026-03-23": {
            "Workout Type": "Easy Run",
            "Session Type": "30 min",
            "Runner 1 Pace": "7:00/km",
            "Runner 2 Pace": "7:00/km",
        },
        "2026-03-24": {
            "Workout Type": "Interval",
            "Session Type": "6x400m @ 3k pace with 90s rest",
            "Runner 1 Pace": "1:26 - 1:32/400m",
            "Runner 2 Pace": "1:52 - 1:58/400m",
        },
        "2026-03-25": {
            "Workout Type": "Recovery Run",
            "Session Type": "30 min",
            "Runner 1 Pace": "8:00/km",
            "Runner 2 Pace": "8:00/km",
            },
        "2026-03-26": {
            "Workout Type": "Tempo + Intervals",
            "Session Type": "20 min + 4x200m @ 1500m pace with 60s rest",
            "Runner 1 Pace": "4:20 - 4:40/km + 36s - 39s/200m",
            "Runner 2 Pace": "5:50 - 6:20/km + 49s - 53s/200m",
            },
        "2026-03-27": {
            "Workout Type": "Rest",
            "Session Type": "Rest Day",
            "Runner 1 Pace": "/",
            "Runner 2 Pace": "/",
            },
        "2026-03-28": {
            "Workout Type": "Long Run",
            "Session Type": "60 min",
            "Runner 1 Pace": "5:15 - 5:45/km",
            "Runner 2 Pace": "6:45 - 7:30/km",
            },
        "2026-03-29": {
            "Workout Type": "Rest",
            "Session Type": "Rest Day",
            "Runner 1 Pace": "/",
            "Runner 2 Pace": "/",
            },
        "2026-03-30": {
            "Workout Type": "Easy",
            "Session Type": "35 min",
            "Runner 1 Pace": "6:45 - 7:15/km",
            "Runner 2 Pace": "6:45 - 7:15/km",
            },  
        "2026-03-31": {
            "Workout Type": "Interval",
            "Session Type": "8x300m @ 1500m pace with 60s rest",
            "Runner 1 Pace": "1:00 - 1:05/300m",
            "Runner 2 Pace": "1:20 - 1:24/300m",
            },
        "2026-04-01": {
            "Workout Type": "Recovery Run",
            "Session Type": "30 min",  
            "Runner 1 Pace": "8:00/km",
            "Runner 2 Pace": "8:00/km",
            },
        "2026-04-02": {
            "Workout Type": "Interval",
            "Session Type": "5x600m @ 1500m pace with 90s rest",
            "Runner 1 Pace": "2:09 - 2:18/600m", 
            "Runner 2 Pace": "2:48 - 2:57/600m",
            },  
        "2026-04-03": {
            "Workout Type": "Rest",
            "Session Type": "Rest Day",
            "Runner 1 Pace": "/",
            "Runner 2 Pace": "/",
            },
        "2026-04-04": {
            "Workout Type": "Long Run",
            "Session Type": "60 min",
            "Runner 1 Pace": "5:15 - 5:45/km",
            "Runner 2 Pace": "6:45 - 7:30/km",
            },
        "2026-04-05": {
            "Workout Type": "Rest",
            "Session Type": "Rest Day",
            "Runner 1 Pace": "/",
            "Runner 2 Pace": "/",
            },
        "2026-04-06": {
            "Workout Type": "Easy",
            "Session Type": "30 min",
            "Runner 1 Pace": "6:45 - 7:15/km", 
            "Runner 2 Pace": "6:45 - 7:15/km",
            },
        "2026-04-07": {
            "Workout Type": "Interval",
            "Session Type": "800m +400m + 300m",
            "Runner 1 Pace": "2:42-54 + 1:21-27 + 不限",
            "Runner 2 Pace": "3:34-44 + 1:47-52 + 不限",
            },
        "2026-04-08": {
            "Workout Type": "Recovery Run",
            "Session Type": "30 min",
            "Runner 1 Pace": "8:00/km",
            "Runner 2 Pace": "8:00/km",
            },
        "2026-04-09": {
            "Workout Type": "Interval",
            "Session Type": "25 min",
            "Runner 1 Pace": "4:20 - 4:40/km",
            "Runner 2 Pace": "5:50 - 6:20/km",
            },
} 

PHASE_COLOR_MAP = {
    "Phase 1: Base Building Block": "#d2ead6",
    "Phase 2: Lactic Tolerance": "#f2e9de",
    "Phase 3: Peaking": "#efe4e8",
    "Phase 4: Taper": "#e3eaf3",
}

TARGET_COLUMNS = [
    "Status",
    "Date",
    "Phase",
    "Workout Type",
    "Session Type",
    "Runner 1 Pace",
    "Runner 2 Pace",
]
ACTUAL_COLUMNS = ["Runner 1 Actual Splits", "Runner 2 Actual Splits"]
STATUS_COLUMN = "Status"
STATUS_OPTIONS = ["Planned", "Complete"]


def load_actual_results() -> dict[str, dict[str, Any]]:
    if not ACTUAL_RESULTS_PATH.exists():
        return {}

    try:
        raw_data = json.loads(ACTUAL_RESULTS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

    return raw_data if isinstance(raw_data, dict) else {}


def save_actual_results(results: dict[str, dict[str, Any]]) -> None:
    ACTUAL_RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True), encoding="utf-8")


def normalize_status(value: Any) -> str:
    text = str(value).strip().title()
    return text if text in STATUS_OPTIONS else STATUS_OPTIONS[0]


def get_plan_start_date() -> date:
    if CUSTOM_START_DATE is not None:
        return CUSTOM_START_DATE

    if not PLAN_OVERRIDES:
        return STANDARD_PLAN_START_DATE

    earliest_override = min(date.fromisoformat(item) for item in PLAN_OVERRIDES)
    return min(earliest_override, STANDARD_PLAN_START_DATE)


def get_standard_phase_ranges() -> list[tuple[str, date, date]]:
    phase_ranges: list[tuple[str, date, date]] = []
    phase_start = STANDARD_PLAN_START_DATE

    for phase_name, phase_length in PHASES:
        phase_end = phase_start + timedelta(days=phase_length - 1)
        phase_ranges.append((phase_name, phase_start, phase_end))
        phase_start = phase_end + timedelta(days=1)

    return phase_ranges


def phase_for_date(session_date: date, phase_ranges: list[tuple[str, date, date]]) -> str:
    if session_date < phase_ranges[0][1]:
        return phase_ranges[0][0]

    for phase_name, phase_start, phase_end in phase_ranges:
        if phase_start <= session_date <= phase_end:
            return phase_name

    return phase_ranges[-1][0]


def generate_timetable(plan_start_date: date, actual_results: dict[str, dict[str, Any]]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    session_date = plan_start_date
    phase_ranges = get_standard_phase_ranges()

    while session_date <= RACE_DAY:
        row = {
            "Date": session_date,
            "Day": session_date.strftime("%A"),
            "Phase": phase_for_date(session_date, phase_ranges),
            STATUS_COLUMN: "Planned",
            "Workout Type": "",
            "Session Type": "",
            "Runner 1 Pace": "",
            "Runner 2 Pace": "",
            ACTUAL_COLUMNS[0]: "",
            ACTUAL_COLUMNS[1]: "",
        }
        row.update(PLAN_OVERRIDES.get(session_date.isoformat(), {}))
        result_entry = actual_results.get(session_date.isoformat(), {})
        if result_entry:
            row[ACTUAL_COLUMNS[0]] = str(result_entry.get(ACTUAL_COLUMNS[0], row[ACTUAL_COLUMNS[0]]))
            row[ACTUAL_COLUMNS[1]] = str(result_entry.get(ACTUAL_COLUMNS[1], row[ACTUAL_COLUMNS[1]]))
            if STATUS_COLUMN in result_entry:
                row[STATUS_COLUMN] = normalize_status(result_entry[STATUS_COLUMN])
            elif result_entry.get("completed"):
                row[STATUS_COLUMN] = "Complete"
        rows.append(row)
        session_date += timedelta(days=1)

    return pd.DataFrame(rows)


def get_focus_date(plan_df: pd.DataFrame, current_date: date) -> date:
    available_dates = plan_df["Date"].tolist()
    if current_date in available_dates:
        return current_date

    upcoming = plan_df.loc[plan_df["Date"] > current_date, "Date"]
    if not upcoming.empty:
        return upcoming.iloc[0]

    return available_dates[-1]


def format_date_column(frame: pd.DataFrame) -> pd.DataFrame:
    display_frame = frame.copy()
    display_frame["Date"] = display_frame["Date"].apply(lambda item: item.strftime("%Y-%m-%d"))
    return display_frame


def get_runner_label_maps(runner_1_name: str, runner_2_name: str) -> tuple[dict[str, str], dict[str, str]]:
    goal_map = {
        "Runner 1 Pace": f"{runner_1_name} Goal Pace",
        "Runner 2 Pace": f"{runner_2_name} Goal Pace",
    }
    actual_map = {
        ACTUAL_COLUMNS[0]: f"{runner_1_name} Actual Splits",
        ACTUAL_COLUMNS[1]: f"{runner_2_name} Actual Splits",
    }
    return goal_map, actual_map


def workout_type_bucket(workout_type: str) -> str:
    value = workout_type.strip().lower()
    if not value:
        return "other"
    if any(keyword in value for keyword in ("easy", "recovery", "shakeout")):
        return "easy"
    if any(keyword in value for keyword in ("interval", "speed", "rep", "track")):
        return "interval"
    if "tempo" in value:
        return "tempo"
    if any(keyword in value for keyword in ("threshold", "lactate")):
        return "threshold"
    if any(keyword in value for keyword in ("race", "meet", "time trial", "tune-up")):
        return "race"
    if "long" in value:
        return "long"
    if any(keyword in value for keyword in ("rest", "off")):
        return "rest"
    if any(keyword in value for keyword in ("strength", "gym", "lift")):
        return "strength"
    if any(keyword in value for keyword in ("hill", "sprint")):
        return "hill"
    if any(keyword in value for keyword in ("cross", "bike", "swim", "elliptical")):
        return "cross-training"
    return "other"


def style_phase_row(row: pd.Series) -> list[str]:
    color = PHASE_COLOR_MAP.get(row["Phase"], "#ffffff")
    return [f"background-color: {color}" for _ in row.index]


def style_workout_type_cell(workout_type: Any) -> str | None:
    return None


def style_status_cell(status: Any) -> str | None:
    if status is None:
        return None
    if str(status).strip().lower() == "complete":
        return "background-color: #f6df84; color: #6a4b00; font-weight: 700"
    return "background-color: #eef2f6; color: #4a5868"


def build_goal_styler(plan_df: pd.DataFrame, runner_1_name: str, runner_2_name: str) -> Styler:
    goal_map, _ = get_runner_label_maps(runner_1_name, runner_2_name)
    display_df = format_date_column(plan_df[TARGET_COLUMNS]).rename(columns=goal_map)
    return (
        display_df.style.apply(style_phase_row, axis=1)
        .map(style_status_cell, subset=[STATUS_COLUMN])
        .map(style_workout_type_cell, subset=["Workout Type"])
    )


def build_status_editor_display(plan_df: pd.DataFrame) -> pd.DataFrame:
    return format_date_column(plan_df[[STATUS_COLUMN, "Date", "Phase", "Workout Type", "Session Type"]])


def build_actual_display(plan_df: pd.DataFrame, runner_1_name: str, runner_2_name: str) -> pd.DataFrame:
    _, actual_map = get_runner_label_maps(runner_1_name, runner_2_name)
    return format_date_column(plan_df[["Date", "Phase", "Workout Type", STATUS_COLUMN, *ACTUAL_COLUMNS]]).rename(
        columns=actual_map
    )


def persist_actual_log_edits(edited_df: pd.DataFrame, runner_1_name: str, runner_2_name: str) -> None:
    _, actual_map = get_runner_label_maps(runner_1_name, runner_2_name)
    updated_results: dict[str, dict[str, Any]] = {}

    for _, row in edited_df.iterrows():
        session_key = str(row["Date"]).strip()
        runner_1_actual = str(row[actual_map[ACTUAL_COLUMNS[0]]]).strip()
        runner_2_actual = str(row[actual_map[ACTUAL_COLUMNS[1]]]).strip()
        status = normalize_status(row[STATUS_COLUMN])

        if status == "Planned" and not runner_1_actual and not runner_2_actual:
            continue

        updated_results[session_key] = {
            ACTUAL_COLUMNS[0]: runner_1_actual,
            ACTUAL_COLUMNS[1]: runner_2_actual,
            STATUS_COLUMN: status,
            "completed": status == "Complete",
        }

    save_actual_results(updated_results)


def persist_status_edits(edited_df: pd.DataFrame) -> None:
    updated_results = load_actual_results()

    for _, row in edited_df.iterrows():
        session_key = str(row["Date"]).strip()
        status = normalize_status(row[STATUS_COLUMN])
        existing_entry = updated_results.get(session_key, {})
        runner_1_actual = str(existing_entry.get(ACTUAL_COLUMNS[0], "")).strip()
        runner_2_actual = str(existing_entry.get(ACTUAL_COLUMNS[1], "")).strip()

        if status == "Planned" and not runner_1_actual and not runner_2_actual:
            updated_results.pop(session_key, None)
            continue

        updated_results[session_key] = {
            ACTUAL_COLUMNS[0]: runner_1_actual,
            ACTUAL_COLUMNS[1]: runner_2_actual,
            STATUS_COLUMN: status,
            "completed": status == "Complete",
        }

    save_actual_results(updated_results)


def display_value(value: str) -> str:
    text = value.strip()
    return text if text else "Blank"


PAGE_OPTIONS = {
    "Today's Session": "today",
    "Full Timetable": "timetable",
    "Actual Pace Log": "actual-log",
}
PAGE_LABELS = {value: key for key, value in PAGE_OPTIONS.items()}
PAGE_ORDER = list(PAGE_OPTIONS.items())


def get_page_view() -> str:
    view = st.query_params.get("view", "today")
    return view if view in PAGE_LABELS else "today"


def set_page_view(view: str) -> None:
    if view == "today":
        st.query_params.clear()
    else:
        st.query_params["view"] = view
    st.rerun()


def render_timetable_stack(plan_df: pd.DataFrame) -> None:
    stack_df = format_date_column(plan_df[["Date", STATUS_COLUMN, "Workout Type", "Session Type"]])

    for _, row in stack_df.iterrows():
        st.markdown(
            (
                "<div style='padding:0.85rem 0.95rem;border:1px solid #d6dee7;border-radius:0.95rem;"
                "margin-bottom:0.6rem;background:#fbfcfe;box-shadow:0 10px 26px rgba(30, 46, 68, 0.06);'>"
                f"<div style='font-size:0.82rem;color:#6b7785;margin-bottom:0.28rem;letter-spacing:0.01em;'>{row['Date']} · {row[STATUS_COLUMN]}</div>"
                f"<div style='font-weight:700;color:#223247;margin-bottom:0.22rem;'>{display_value(str(row['Workout Type']))}</div>"
                f"<div style='font-size:0.92rem;color:#415064;line-height:1.4;'>{display_value(str(row['Session Type']))}</div>"
                "</div>"
            ),
            unsafe_allow_html=True,
        )


def render_actual_log_stack(plan_df: pd.DataFrame, runner_1_name: str, runner_2_name: str) -> None:
    actual_map = {
        ACTUAL_COLUMNS[0]: f"{runner_1_name} Actual Splits",
        ACTUAL_COLUMNS[1]: f"{runner_2_name} Actual Splits",
    }
    stack_df = format_date_column(plan_df[["Date", "Phase", "Workout Type", *ACTUAL_COLUMNS]]).rename(columns=actual_map)

    for _, row in stack_df.iterrows():
        st.markdown(
            (
                "<div style='padding:0.85rem 0.95rem;border:1px solid #d6dee7;border-radius:0.95rem;"
                "margin-bottom:0.6rem;background:#fbfcfe;box-shadow:0 10px 26px rgba(30, 46, 68, 0.06);'>"
                f"<div style='font-size:0.82rem;color:#6b7785;margin-bottom:0.16rem;letter-spacing:0.01em;'>{row['Date']}</div>"
                f"<div style='font-size:0.82rem;color:#6b7785;margin-bottom:0.34rem;'>{row['Phase']}</div>"
                f"<div style='font-weight:700;color:#223247;margin-bottom:0.22rem;'>{display_value(str(row['Workout Type']))}</div>"
                f"<div style='font-size:0.9rem;color:#415064;margin-bottom:0.16rem;'>{runner_1_name}: {display_value(str(row[actual_map[ACTUAL_COLUMNS[0]]]))}</div>"
                f"<div style='font-size:0.9rem;color:#415064;'>{runner_2_name}: {display_value(str(row[actual_map[ACTUAL_COLUMNS[1]]]))}</div>"
                "</div>"
            ),
            unsafe_allow_html=True,
        )


def render_session_summary(
    session_row: pd.Series,
    focus_date: date,
    current_date: date,
    runner_1_name: str,
    runner_2_name: str,
    compact: bool = False,
) -> None:
    if focus_date == current_date:
        st.caption("This is the session scheduled for today.")
    else:
        st.caption(f"There is no session scheduled for today. The next planned day is {focus_date:%Y-%m-%d}.")

    if compact:
        st.markdown(f"**Workout Type**: {display_value(session_row['Workout Type'])}")
        st.markdown(f"**Session**: {display_value(session_row['Session Type'])}")
        st.markdown(f"**{runner_1_name} Goal Pace**: {display_value(session_row['Runner 1 Pace'])}")
        st.markdown(f"**{runner_2_name} Goal Pace**: {display_value(session_row['Runner 2 Pace'])}")
        return

    session_col_1, session_col_2 = st.columns(2)
    with session_col_1:
        st.markdown(f"**Workout Type**: {display_value(session_row['Workout Type'])}")
        st.markdown(f"**Session**: {display_value(session_row['Session Type'])}")
    with session_col_2:
        st.markdown(f"**{runner_1_name} Goal Pace**: {display_value(session_row['Runner 1 Pace'])}")
        st.markdown(f"**{runner_2_name} Goal Pace**: {display_value(session_row['Runner 2 Pace'])}")


@st.dialog("Complete Session")
def complete_session_dialog(
    session_date: date,
    session_row: pd.Series,
    runner_1_name: str,
    runner_2_name: str,
    existing_result: dict[str, Any],
) -> None:
    st.write(f"Log actual splits for {session_date:%Y-%m-%d}.")
    st.write(f"Session: {display_value(session_row['Session Type'])}")

    with st.form("complete_session_form"):
        runner_1_actual = st.text_area(
            f"{runner_1_name} Actual Splits",
            value=str(existing_result.get(ACTUAL_COLUMNS[0], session_row[ACTUAL_COLUMNS[0]])),
            placeholder="e.g. 72, 73, 73, 74",
        )
        runner_2_actual = st.text_area(
            f"{runner_2_name} Actual Splits",
            value=str(existing_result.get(ACTUAL_COLUMNS[1], session_row[ACTUAL_COLUMNS[1]])),
            placeholder="e.g. 78, 79, 79, 80",
        )
        submit = st.form_submit_button("Save Completion", type="primary")

    if submit:
        updated_results = load_actual_results()
        updated_results[session_date.isoformat()] = {
            ACTUAL_COLUMNS[0]: runner_1_actual.strip(),
            ACTUAL_COLUMNS[1]: runner_2_actual.strip(),
            STATUS_COLUMN: "Complete",
            "completed": True,
        }
        save_actual_results(updated_results)
        st.session_state["session_save_notice"] = f"Saved completion for {session_date:%Y-%m-%d}."
        st.rerun()


st.set_page_config(page_title="1500m Training Timetable", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(219, 229, 239, 0.42), transparent 34%),
            linear-gradient(180deg, #f6f8fb 0%, #eef2f7 100%);
        color: #223247;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #eef2f6 0%, #e7edf3 100%);
        border-right: 1px solid #d7dfe8;
    }
    [data-testid="stMetric"] {
        background: rgba(251, 252, 254, 0.88);
        border: 1px solid #d6dee7;
        border-radius: 1rem;
        padding: 0.8rem 0.95rem;
        box-shadow: 0 10px 26px rgba(30, 46, 68, 0.06);
    }
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: #223247;
    }
    div[data-testid="stSidebar"] div[data-testid="stButton"] > button {
        display: flex !important;
        align-items: center;
        width: 100%;
        height: 4rem;
        min-width: 0 !important;
        justify-content: center;
        border-radius: 0.85rem;
        border: 1px solid #cfd8e2;
        background: #f8fafc;
        color: #304255;
        box-shadow: 0 4px 12px rgba(30, 46, 68, 0.04);
        padding: 0.45rem 0.5rem;
        text-align: center;
    }
    div[data-testid="stSidebar"] div[data-testid="stButton"] > button p {
        width: 100%;
        margin: 0;
        text-align: center;
        white-space: normal;
        line-height: 1.15;
        font-size: 0.8rem;
    }
    div[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {
        background: linear-gradient(180deg, #314760 0%, #26384d 100%);
        border-color: #26384d;
        color: #f8fafc;
        box-shadow: 0 10px 24px rgba(30, 46, 68, 0.18);
    }
    div[data-testid="stButton"] > button {
        border-radius: 0.9rem;
        border: 1px solid #314760;
        background: linear-gradient(180deg, #314760 0%, #26384d 100%);
        color: #f8fafc;
        box-shadow: 0 10px 24px rgba(30, 46, 68, 0.14);
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #223247;
        background: linear-gradient(180deg, #39526e 0%, #2b3f56 100%);
        color: #ffffff;
    }
    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        border-radius: 1rem;
        overflow: hidden;
        border: 1px solid #d6dee7;
        background: #fbfcfe;
        box-shadow: 0 14px 32px rgba(30, 46, 68, 0.08);
    }
    div[data-testid="stProgressBar"] > div > div {
        background: linear-gradient(90deg, #839ab5 0%, #314760 100%);
    }
    h1, h2, h3 {
        color: #223247;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("1500m Training Timetable")

plan_start_date = get_plan_start_date()
actual_results = load_actual_results()
plan_df = generate_timetable(plan_start_date, actual_results)
runner_1_name = RUNNER_1_NAME
runner_2_name = RUNNER_2_NAME
today = date.today()
days_left = max((RACE_DAY - today).days, 0)
countdown_span = max((RACE_DAY - plan_start_date).days, 1)
remaining_fraction = min(days_left / countdown_span, 1.0) if today <= RACE_DAY else 0.0
focus_date = get_focus_date(plan_df, today)
focus_row = plan_df.loc[plan_df["Date"] == focus_date].iloc[0]
goal_styler = build_goal_styler(plan_df, runner_1_name, runner_2_name)
actual_display = build_actual_display(plan_df, runner_1_name, runner_2_name)
page_view = get_page_view()

st.progress(remaining_fraction, text=f"{days_left} days left until April 25, 2026")

metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
metric_col_1.metric("Race Day", RACE_DAY.strftime("%Y-%m-%d"))
metric_col_2.metric("Days Remaining", days_left)

with st.sidebar:
    for label, view_value in PAGE_ORDER:
        if st.button(
            label,
            key=f"nav_{view_value}",
            use_container_width=True,
            type="primary" if page_view == view_value else "secondary",
        ):
            if page_view != view_value:
                set_page_view(view_value)

if page_view == "timetable":
    header_col_1, header_col_2 = st.columns([4, 1])
    with header_col_1:
        st.subheader("Full Timetable")
    with header_col_2:
        if st.button("Back", use_container_width=True):
            set_page_view("today")

    st.dataframe(goal_styler, use_container_width=True, hide_index=True, height=720)
    st.caption("Update session status below.")
    edited_status_display = st.data_editor(
        build_status_editor_display(plan_df),
        use_container_width=True,
        hide_index=True,
        height=320,
        disabled=["Date", "Phase", "Workout Type", "Session Type"],
        column_config={
            STATUS_COLUMN: st.column_config.SelectboxColumn("Status", options=STATUS_OPTIONS, required=True),
        },
        key="status_editor",
    )
    persist_status_edits(edited_status_display)
elif page_view == "actual-log":
    header_col_1, header_col_2 = st.columns([4, 1])
    with header_col_1:
        st.subheader("Actual Pace Log")
    with header_col_2:
        if st.button("Back", key="back_actual", use_container_width=True):
            set_page_view("today")

    edited_actual_display = st.data_editor(
        actual_display,
        use_container_width=True,
        hide_index=True,
        height=720,
        disabled=["Date", "Phase", "Workout Type"],
        column_config={
            STATUS_COLUMN: st.column_config.SelectboxColumn("Status", options=STATUS_OPTIONS, required=True),
        },
        key="actual_log_editor",
    )
    persist_actual_log_edits(edited_actual_display, runner_1_name, runner_2_name)
else:
    st.subheader(f"Today's Session - {today:%Y-%m-%d}")
    render_session_summary(focus_row, focus_date, today, runner_1_name, runner_2_name)

    if "session_save_notice" in st.session_state:
        st.success(st.session_state.pop("session_save_notice"))

    if focus_date == today:
        button_label = "Update Session Completion" if focus_row[STATUS_COLUMN] == "Complete" else "Session Complete"
        if st.button(button_label, type="primary"):
            complete_session_dialog(
                focus_date,
                focus_row,
                runner_1_name,
                runner_2_name,
                actual_results.get(focus_date.isoformat(), {}),
            )
    else:
        st.info("The completion dialog becomes available on the scheduled session day.")

if page_view != "today":
    with st.expander("Phase Layout", expanded=True):
        phase_rows: list[dict[str, object]] = []
        for index, (phase_name, phase_length) in enumerate(PHASES):
            standard_phase_start, standard_phase_end = get_standard_phase_ranges()[index][1:]
            phase_start = plan_start_date if index == 0 and plan_start_date < standard_phase_start else standard_phase_start
            phase_end = standard_phase_end
            if phase_start > phase_end:
                continue
            phase_rows.append(
                {
                    "Phase": phase_name,
                    "Dates": f"{phase_start:%Y-%m-%d} to {phase_end:%Y-%m-%d}",
                    "Days": (phase_end - phase_start).days + 1,
                }
            )
        st.table(pd.DataFrame(phase_rows))
