# Usability Testing Tool - HCI Project 1
# Run: streamlit run app.py

import os
import random
import time

import altair as alt
import pandas as pd
import streamlit as st


# Config (change tasks and questions here)

STUDY_TITLE = "Usability Testing Tool"
PRODUCT_NAME = "the product under test"

CONSENT_TEXT = f"""
**Purpose of the study.** You are invited to take part in a usability test of
{PRODUCT_NAME}. We are evaluating the product, **not you**. There are no right
or wrong answers.

**What you will do.** You will answer a short demographic questionnaire, try to
complete a few tasks while an observer takes notes, and answer a final
questionnaire about your experience. The session takes about 15-20 minutes.

**Data collected.** Task completion time, task success, observer notes, and
your questionnaire answers. Your data is stored **anonymously** under a
participant ID and is used only for this study.

**Voluntary participation.** Participation is voluntary. You can skip any
question or stop at any time without penalty.
"""

# placeholder tasks (real ones in Project 3)
TASKS = [
    {
        "name": "Task 1: Find information",
        "description": "Locate a specific piece of information in the product.",
        "success_criteria": "The participant reaches the correct page/section.",
    },
    {
        "name": "Task 2: Complete a form",
        "description": "Fill out and submit the main form of the product.",
        "success_criteria": "The form is submitted without errors.",
    },
    {
        "name": "Task 3: Change a setting",
        "description": "Change one of the product's settings or filters.",
        "success_criteria": "The setting is changed and the result is visible.",
    },
]

AGE_RANGES = ["18-24", "25-34", "35-44", "45-54", "55+", "Prefer not to say"]
OCCUPATIONS = ["Student", "Software / IT", "Education", "Healthcare",
               "Business / Finance", "Other"]
DEVICES = ["Laptop / Desktop", "Smartphone", "Tablet"]

# Likert questions (1-5)
LIKERT_SCALE = [1, 2, 3, 4, 5]
LIKERT_ITEMS = {
    "satisfaction": "Overall, I am satisfied with the product.",
    "ease_of_use": "The product was easy to use.",
    "confidence": "I felt confident while completing the tasks.",
    "recommend": "I would recommend this product to others.",
}

# SUS questions
SUS_ITEMS = [
    "I think that I would like to use this system frequently.",
    "I found the system unnecessarily complex.",
    "I thought the system was easy to use.",
    "I think that I would need the support of a technical person to use this system.",
    "I found the various functions in this system were well integrated.",
    "I thought there was too much inconsistency in this system.",
    "I would imagine that most people would learn to use this system very quickly.",
    "I found the system very cumbersome to use.",
    "I felt very confident using the system.",
    "I needed to learn a lot of things before I could get going with this system.",
]
SUS_BENCHMARK = 68  # average SUS score

PAGES = ["Home", "Consent", "Demographics", "Tasks", "Exit Questionnaire", "Report"]

# chart colors
COLOR_PRIMARY = "#2a78d6"
SUCCESS_COLORS = {"Yes": "#0ca30c", "Partial": "#fab219", "No": "#d03b3b"}


# Data files

DATA_FOLDER = "data"
os.makedirs(DATA_FOLDER, exist_ok=True)

CONSENT_CSV = os.path.join(DATA_FOLDER, "consent_data.csv")
DEMOGRAPHIC_CSV = os.path.join(DATA_FOLDER, "demographic_data.csv")
TASK_CSV = os.path.join(DATA_FOLDER, "task_data.csv")
EXIT_CSV = os.path.join(DATA_FOLDER, "exit_data.csv")
ALL_CSVS = [CONSENT_CSV, DEMOGRAPHIC_CSV, TASK_CSV, EXIT_CSV]


def save_to_csv(data_dict, csv_file):
    # add one row, write header only the first time
    df_new = pd.DataFrame([data_dict])
    if not os.path.isfile(csv_file):
        df_new.to_csv(csv_file, mode="w", header=True, index=False)
    else:
        # keep same column order as the file
        existing_cols = pd.read_csv(csv_file, nrows=0).columns
        df_new = df_new.reindex(columns=existing_cols)
        df_new.to_csv(csv_file, mode="a", header=False, index=False)


def load_from_csv(csv_file):
    if os.path.isfile(csv_file):
        return pd.read_csv(csv_file)
    return pd.DataFrame()


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def next_participant_id():
    # P001, P002, ...
    consent_df = load_from_csv(CONSENT_CSV)
    if consent_df.empty:
        return "P001"
    numbers = consent_df["participant_id"].str[1:].astype(int)
    return f"P{numbers.max() + 1:03d}"


def compute_sus_score(answers):
    # odd items: x - 1, even items: 5 - x, then times 2.5
    total = 0
    for i, answer in enumerate(answers, start=1):
        total += (answer - 1) if i % 2 == 1 else (5 - answer)
    return total * 2.5


# Session state

def init_session():
    defaults = {
        "page": "Home",
        "participant_id": None,
        "demographics_done": False,
        "completed_tasks": [],
        "exit_done": False,
        "start_time": None,
        "task_duration": None,
        "task_form_id": 0,  # used to reset the task inputs
        "flash": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# change page from a button
def go_to(page):
    st.session_state.page = page


# clear everything for the next person
def new_participant():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session()


def show_flash():
    if st.session_state.flash:
        st.success(st.session_state.flash)
        st.session_state.flash = None


# block pages until consent is given
def require_consent():
    if st.session_state.participant_id is None:
        st.warning("Please complete the **Consent** form first.")
        st.button("Go to Consent", on_click=go_to, args=("Consent",))
        return False
    return True


def render_sidebar():
    with st.sidebar:
        st.title("Navigation")
        st.radio("Go to", PAGES, key="page", label_visibility="collapsed")

        st.divider()
        st.subheader("Session progress")
        pid = st.session_state.participant_id
        st.write(f"**Participant:** {pid if pid else 'not started'}")
        steps = [
            ("Consent", pid is not None),
            ("Demographics", st.session_state.demographics_done),
            (f"Tasks ({len(st.session_state.completed_tasks)}/{len(TASKS)})",
             len(st.session_state.completed_tasks) == len(TASKS)),
            ("Exit Questionnaire", st.session_state.exit_done),
        ]
        for label, done in steps:
            st.write(f"{'✅' if done else '⬜'} {label}")

        st.divider()
        st.button("Start new participant", on_click=new_participant,
                  width="stretch")


# Pages

def page_home():
    st.header("Welcome")
    st.write(f"""
    This tool guides a usability test of **{PRODUCT_NAME}** and collects the
    data needed for a usability report.

    **Steps for the participant**
    1. **Consent** - read and accept the terms of the study.
    2. **Demographics** - a short questionnaire about you.
    3. **Tasks** - complete each task while the observer records time,
       success, and notes.
    4. **Exit Questionnaire** - rate your experience (Likert + SUS) and
       leave feedback.

    **For the facilitator**
    - The **Report** page aggregates the results of all participants.
    - Use **Start new participant** in the sidebar between sessions.
    """)
    st.info("Usability is measured on three dimensions: **effectiveness** "
            "(task success), **efficiency** (time on task), and "
            "**satisfaction** (questionnaires).")
    st.button("Begin →", type="primary", on_click=go_to, args=("Consent",))


def page_consent():
    st.header("Consent Form")

    if st.session_state.participant_id:
        st.success(f"Consent recorded. Your participant ID is "
                   f"**{st.session_state.participant_id}**.")
        st.button("Continue to Demographics →", type="primary",
                  on_click=go_to, args=("Demographics",))
        return

    with st.container(border=True):
        st.markdown(CONSENT_TEXT)

    consent_given = st.checkbox(
        "I have read the information above and I agree to participate.")

    if st.button("Submit Consent", type="primary"):
        if not consent_given:
            st.warning("You must agree to the consent terms before proceeding.")
        else:
            # new id for this participant
            pid = next_participant_id()
            save_to_csv({"participant_id": pid, "timestamp": now(),
                         "consent_given": consent_given}, CONSENT_CSV)
            st.session_state.participant_id = pid
            st.rerun()


def page_demographics():
    st.header("Demographic Questionnaire")
    if not require_consent():
        return

    if st.session_state.demographics_done:
        st.success("Demographic questionnaire saved. Thank you!")
        st.button("Continue to Tasks →", type="primary",
                  on_click=go_to, args=("Tasks",))
        return

    with st.form("demographic_form"):
        age = st.selectbox("Age range *", AGE_RANGES, index=None,
                           placeholder="Select your age range")
        occupation = st.selectbox("Occupation *", OCCUPATIONS, index=None,
                                  placeholder="Select your occupation")
        occupation_other = st.text_input("If you selected 'Other', please specify")
        device = st.radio("Which device do you use most? *", DEVICES,
                          index=None, horizontal=True)
        familiarity = st.radio(
            "How familiar are you with similar tools? * "
            "(1 = Not at all familiar, 5 = Very familiar)",
            LIKERT_SCALE, index=None, horizontal=True)
        tech_hours = st.slider("Hours per day you spend using a computer or phone",
                               0, 16, 4)

        submitted = st.form_submit_button("Submit Demographics", type="primary")
        if submitted:
            # check required fields
            if None in (age, occupation, device, familiarity):
                st.error("Please answer all required questions (*).")
            else:
                if occupation == "Other" and occupation_other.strip():
                    occupation = occupation_other.strip()
                save_to_csv({
                    "participant_id": st.session_state.participant_id,
                    "timestamp": now(),
                    "age_range": age,
                    "occupation": occupation,
                    "device": device,
                    "familiarity": familiarity,
                    "tech_hours_per_day": tech_hours,
                }, DEMOGRAPHIC_CSV)
                st.session_state.demographics_done = True
                st.rerun()


# updates the elapsed time every second
@st.fragment(run_every=1)
def live_timer():
    if st.session_state.start_time is None:
        return
    elapsed = int(time.time() - st.session_state.start_time)
    st.info(f"⏱ Timer running: {elapsed // 60:02d}:{elapsed % 60:02d}")


def page_tasks():
    st.header("Task Page")
    if not require_consent():
        return
    show_flash()

    task_names = [t["name"] for t in TASKS]
    done = st.session_state.completed_tasks
    selected_task = st.selectbox(
        "Select Task", task_names,
        format_func=lambda name: f"✅ {name}" if name in done else name)
    task = TASKS[task_names.index(selected_task)]

    with st.container(border=True):
        st.markdown(f"**Description:** {task['description']}")
        st.markdown(f"**Success criteria (observer):** {task['success_criteria']}")

    # Timer
    st.subheader("Timer")
    col_start, col_stop, col_status = st.columns([1, 1, 2])
    if col_start.button("▶ Start Task Timer", width="stretch"):
        st.session_state.start_time = time.time()
        st.session_state.task_duration = None
    if col_stop.button("■ Stop Task Timer", width="stretch"):
        if st.session_state.start_time is None:
            st.warning("Start the timer first.")
        else:
            st.session_state.task_duration = time.time() - st.session_state.start_time
            st.session_state.start_time = None

    with col_status:
        if st.session_state.start_time is not None:
            live_timer()
        elif st.session_state.task_duration is not None:
            st.metric("Time on task", f"{st.session_state.task_duration:.1f} s")
        else:
            st.caption("Timer not started.")

    # Results
    st.subheader("Results")
    form_id = st.session_state.task_form_id
    success = st.radio("Was the task completed successfully?",
                       ["Yes", "Partial", "No"], index=None, horizontal=True,
                       key=f"success_{form_id}")
    errors = st.number_input("Number of errors observed", min_value=0, step=1,
                             key=f"errors_{form_id}")
    seq = st.radio("Participant: Overall, how easy or difficult was this task? "
                   "(1 = Very difficult, 7 = Very easy)",
                   list(range(1, 8)), index=None, horizontal=True,
                   key=f"seq_{form_id}")
    notes = st.text_area("Observer Notes", key=f"notes_{form_id}")

    # save only if timer was used and answers are filled
    if st.button("Save Task Results", type="primary"):
        if st.session_state.start_time is not None:
            st.error("Stop the timer before saving.")
        elif st.session_state.task_duration is None:
            st.error("Please time the task with Start/Stop before saving.")
        elif success is None or seq is None:
            st.error("Please select the task outcome and the difficulty rating.")
        else:
            save_to_csv({
                "participant_id": st.session_state.participant_id,
                "timestamp": now(),
                "task_name": selected_task,
                "success": success,
                "duration_seconds": round(st.session_state.task_duration, 1),
                "errors": errors,
                "seq_ease": seq,
                "notes": notes,
            }, TASK_CSV)
            if selected_task not in done:
                done.append(selected_task)
            st.session_state.task_duration = None
            st.session_state.task_form_id += 1
            st.session_state.flash = f"Results for '{selected_task}' saved."
            st.rerun()

    if len(done) == len(TASKS):
        st.success("All tasks completed!")
        st.button("Continue to Exit Questionnaire →", type="primary",
                  on_click=go_to, args=("Exit Questionnaire",))


def page_exit():
    st.header("Exit Questionnaire")
    if not require_consent():
        return

    if st.session_state.exit_done:
        st.success("Thank you for participating! Your answers have been saved.")
        st.button("View Report →", on_click=go_to, args=("Report",))
        return

    with st.form("exit_form"):
        st.subheader("Your experience")
        st.caption("1 = Strongly disagree · 5 = Strongly agree")
        likert_answers = {}
        for key, question in LIKERT_ITEMS.items():
            likert_answers[key] = st.radio(question, LIKERT_SCALE, index=None,
                                           horizontal=True, key=f"likert_{key}")

        st.subheader("System Usability Scale (SUS)")
        st.caption("1 = Strongly disagree · 5 = Strongly agree")
        sus_answers = []
        for i, question in enumerate(SUS_ITEMS, start=1):
            sus_answers.append(st.radio(f"{i}. {question}", LIKERT_SCALE,
                                        index=None, horizontal=True,
                                        key=f"sus_{i}"))

        st.subheader("Open feedback")
        liked = st.text_area("What did you like most about the product?")
        frustrating = st.text_area("What was the most frustrating or confusing part?")
        suggestions = st.text_area("Do you have any suggestions for improvement?")

        submitted_exit = st.form_submit_button("Submit Exit Questionnaire",
                                               type="primary")
        if submitted_exit:
            if None in likert_answers.values() or None in sus_answers:
                st.error("Please answer all rating questions.")
            else:
                data_dict = {"participant_id": st.session_state.participant_id,
                             "timestamp": now(), **likert_answers}
                for i, answer in enumerate(sus_answers, start=1):
                    data_dict[f"sus_{i}"] = answer
                data_dict["sus_score"] = compute_sus_score(sus_answers)
                data_dict["liked"] = liked
                data_dict["frustrating"] = frustrating
                data_dict["suggestions"] = suggestions
                save_to_csv(data_dict, EXIT_CSV)
                st.session_state.exit_done = True
                st.rerun()


# Report

def bar_chart(df, x, y, x_title, y_title, tooltip, rule_value=None):
    # simple horizontal bar chart
    x = alt.X(x) if isinstance(x, str) else x
    y = alt.Y(y, sort="-x", axis=alt.Axis(labelLimit=200)) if isinstance(y, str) else y
    bars = alt.Chart(df).mark_bar(color=COLOR_PRIMARY, cornerRadiusEnd=4,
                                  size=22).encode(
        x=x.title(x_title),
        y=y.title(y_title),
        tooltip=tooltip,
    )
    if rule_value is None:
        return bars
    rule = alt.Chart(pd.DataFrame({"v": [rule_value]})).mark_rule(
        strokeDash=[4, 4], color="gray").encode(x="v:Q")
    return bars + rule


def generate_sample_data(n=5):
    # fake participants for the demo
    rng = random.Random()
    for _ in range(n):
        pid = next_participant_id()
        save_to_csv({"participant_id": pid, "timestamp": now(),
                     "consent_given": True}, CONSENT_CSV)
        save_to_csv({
            "participant_id": pid, "timestamp": now(),
            "age_range": rng.choice(AGE_RANGES[:5]),
            "occupation": rng.choice(OCCUPATIONS[:5]),
            "device": rng.choice(DEVICES),
            "familiarity": rng.randint(1, 5),
            "tech_hours_per_day": rng.randint(2, 12),
        }, DEMOGRAPHIC_CSV)
        for task in TASKS:
            outcome = rng.choices(["Yes", "Partial", "No"], weights=[6, 2, 2])[0]
            save_to_csv({
                "participant_id": pid, "timestamp": now(),
                "task_name": task["name"], "success": outcome,
                "duration_seconds": round(rng.uniform(20, 180), 1),
                "errors": rng.randint(0, 3) if outcome != "Yes" else rng.randint(0, 1),
                "seq_ease": rng.randint(3, 7) if outcome == "Yes" else rng.randint(1, 4),
                "notes": rng.choice(["Hesitated on the menu.", "Completed smoothly.",
                                     "Used search instead of navigation.", ""]),
            }, TASK_CSV)
        sus = [rng.randint(3, 5) if i % 2 == 1 else rng.randint(1, 3)
               for i in range(1, 11)]
        data_dict = {"participant_id": pid, "timestamp": now()}
        for key in LIKERT_ITEMS:
            data_dict[key] = rng.randint(2, 5)
        for i, answer in enumerate(sus, start=1):
            data_dict[f"sus_{i}"] = answer
        data_dict["sus_score"] = compute_sus_score(sus)
        data_dict["liked"] = rng.choice(["Clean layout.", "Fast to learn.", ""])
        data_dict["frustrating"] = rng.choice(["Labels were unclear.",
                                               "Too many clicks.", ""])
        data_dict["suggestions"] = rng.choice(["Add a search bar.",
                                               "Bigger buttons.", ""])
        save_to_csv(data_dict, EXIT_CSV)


def page_report():
    st.header("Usability Report - Aggregated Results")

    consent_df = load_from_csv(CONSENT_CSV)
    demographic_df = load_from_csv(DEMOGRAPHIC_CSV)
    task_df = load_from_csv(TASK_CSV)
    exit_df = load_from_csv(EXIT_CSV)

    with st.expander("Facilitator tools"):
        col_a, col_b = st.columns(2)
        if col_a.button("Load 5 sample participants"):
            generate_sample_data()
            st.rerun()
        confirm = col_b.checkbox("I want to delete all collected data")
        if col_b.button("Clear all data", disabled=not confirm):
            for csv_file in ALL_CSVS:
                if os.path.isfile(csv_file):
                    os.remove(csv_file)
            st.rerun()

    if consent_df.empty:
        st.info("No data collected yet. Run a session or load sample data "
                "from *Facilitator tools*.")
        return

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Participants", consent_df["participant_id"].nunique())
    if not task_df.empty:
        col2.metric("Task success rate", f"{(task_df['success'] == 'Yes').mean():.0%}")
        col3.metric("Avg. time on task", f"{task_df['duration_seconds'].mean():.1f} s")
    if not exit_df.empty:
        avg_sus = exit_df["sus_score"].mean()
        col4.metric("Avg. SUS score", f"{avg_sus:.1f}",
                    f"{avg_sus - SUS_BENCHMARK:+.1f} vs. benchmark {SUS_BENCHMARK}")

    # Effectiveness & efficiency
    st.subheader("Task Performance")
    if task_df.empty:
        st.info("No task data available yet.")
    else:
        summary = task_df.groupby("task_name").agg(
            attempts=("success", "size"),
            success_rate=("success", lambda s: (s == "Yes").mean() * 100),
            avg_time=("duration_seconds", "mean"),
            avg_errors=("errors", "mean"),
            avg_seq=("seq_ease", "mean"),
        ).round(1).reset_index()

        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown("**Outcome by task** (effectiveness)")
            outcome_chart = alt.Chart(task_df).mark_bar(size=22).encode(
                x=alt.X("count():Q", title="Attempts"),
                y=alt.Y("task_name:N", title=None, axis=alt.Axis(labelLimit=200)),
                color=alt.Color("success:N", title="Outcome",
                                scale=alt.Scale(domain=list(SUCCESS_COLORS),
                                                range=list(SUCCESS_COLORS.values())),
                                legend=alt.Legend(orient="bottom")),
                order=alt.Order("success_order:Q"),
                tooltip=["task_name", "success", "count()"],
            ).transform_calculate(
                success_order="indexof(['Yes', 'Partial', 'No'], datum.success)")
            st.altair_chart(outcome_chart, width="stretch")
        with col_right:
            st.markdown("**Average time on task** (efficiency)")
            st.altair_chart(bar_chart(
                summary, "avg_time:Q", "task_name:N", "Seconds", None,
                ["task_name", alt.Tooltip("avg_time:Q", title="Avg. seconds")]),
                width="stretch")

        st.markdown("**Summary per task**")
        st.dataframe(summary.rename(columns={
            "task_name": "Task", "attempts": "Attempts",
            "success_rate": "Success rate (%)", "avg_time": "Avg. time (s)",
            "avg_errors": "Avg. errors", "avg_seq": "Avg. ease (1-7)"}),
            hide_index=True, width="stretch")

    # Satisfaction
    st.subheader("Satisfaction")
    if exit_df.empty:
        st.info("No exit questionnaire data available yet.")
    else:
        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown("**Likert averages** (1-5)")
            likert_avg = pd.DataFrame({
                "item": [key.replace("_", " ").capitalize() for key in LIKERT_ITEMS],
                "question": list(LIKERT_ITEMS.values()),
                "average": [exit_df[key].mean() for key in LIKERT_ITEMS],
            })
            st.altair_chart(bar_chart(
                likert_avg, alt.X("average:Q", scale=alt.Scale(domain=[0, 5])),
                "item:N", "Average rating", None,
                ["question", alt.Tooltip("average:Q", format=".2f")]),
                width="stretch")
        with col_right:
            st.markdown(f"**SUS score per participant** (dashed line = "
                        f"benchmark {SUS_BENCHMARK})")
            st.altair_chart(bar_chart(
                exit_df, alt.X("sus_score:Q", scale=alt.Scale(domain=[0, 100])),
                "participant_id:N", "SUS score", None,
                ["participant_id", "sus_score"], rule_value=SUS_BENCHMARK),
                width="stretch")

        st.markdown("**Open feedback**")
        feedback_cols = ["participant_id", "liked", "frustrating", "suggestions"]
        st.dataframe(exit_df[feedback_cols].fillna(""),
                     hide_index=True, width="stretch")

    # Demographics
    st.subheader("Participants")
    if demographic_df.empty:
        st.info("No demographic data available yet.")
    else:
        col_left, col_right = st.columns(2)
        for col, field, title in [(col_left, "age_range", "Age range"),
                                  (col_right, "familiarity", "Familiarity (1-5)")]:
            counts = demographic_df[field].astype(str).value_counts().reset_index()
            counts.columns = [field, "participants"]
            with col:
                st.markdown(f"**{title}**")
                st.altair_chart(bar_chart(
                    counts, "participants:Q", alt.Y(f"{field}:N", sort="ascending"),
                    "Participants", None, [field, "participants"]),
                    width="stretch")

    if not task_df.empty:
        st.markdown("**Observer notes**")
        notes_df = task_df[task_df["notes"].fillna("").str.strip() != ""]
        st.dataframe(notes_df[["participant_id", "task_name", "notes"]],
                     hide_index=True, width="stretch")

    # Raw data
    st.subheader("Raw Data")
    for label, df, filename in [("Consent", consent_df, "consent_data.csv"),
                                ("Demographics", demographic_df, "demographic_data.csv"),
                                ("Tasks", task_df, "task_data.csv"),
                                ("Exit Questionnaire", exit_df, "exit_data.csv")]:
        with st.expander(f"{label} data ({len(df)} rows)"):
            if df.empty:
                st.info(f"No {label.lower()} data available yet.")
            else:
                st.dataframe(df, hide_index=True, width="stretch")
                st.download_button(f"Download {filename}",
                                   df.to_csv(index=False), filename, "text/csv")


# Main

def main():
    st.set_page_config(page_title=STUDY_TITLE, page_icon="🧪", layout="wide")
    init_session()
    render_sidebar()
    st.title(STUDY_TITLE)

    pages = {
        "Home": page_home,
        "Consent": page_consent,
        "Demographics": page_demographics,
        "Tasks": page_tasks,
        "Exit Questionnaire": page_exit,
        "Report": page_report,
    }
    pages[st.session_state.page]()


if __name__ == "__main__":
    main()
