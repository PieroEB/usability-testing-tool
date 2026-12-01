<div align="center">

# 🧪 Usability Testing Tool

### *Run a usability test, collect the data, get the report — all in one app.*

A Streamlit app that guides a facilitator and a participant through a full usability test and turns the results into charts automatically.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Altair](https://img.shields.io/badge/Altair-charts-1F77B4?style=for-the-badge)
![SUS](https://img.shields.io/badge/SUS-score-0CA30C?style=for-the-badge)

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://usability-testing-toolfiu.streamlit.app)

**👉 [Try it live: usability-testing-toolfiu.streamlit.app](https://usability-testing-toolfiu.streamlit.app)**

<img src="screenshots/report.jpg" alt="Usability report" width="85%">

</div>

---

## 📑 Contents
- [✨ Features](#-features)
- [🧭 Test flow](#-test-flow)
- [📊 What it measures](#-what-it-measures)
- [🚀 Run it](#-run-it)
- [🛠️ Customize it](#️-customize-it)
- [🖼️ Screenshots](#️-screenshots)
- [🎓 About](#-about)

---

## ✨ Features

| | Feature | What it does |
|:-:|---|---|
| ✅ | **Consent** | Participant reads the study terms and agrees before anything is recorded |
| 👤 | **Demographics** | Age range, occupation, device, familiarity, daily tech use |
| ⏱️ | **Task timer** | Start/stop timer per task with a live clock |
| 📝 | **Observer notes** | Success (Yes / Partial / No), errors, ease rating (1-7) and notes |
| 💬 | **Exit questionnaire** | Likert questions, the 10-item **SUS**, and open feedback |
| 📊 | **Automatic report** | Success rate, time on task, SUS vs. benchmark, feedback tables |
| 💾 | **CSV export** | Every form is saved to CSV and downloadable from the report |
| 🔒 | **Anonymous IDs** | Participants are stored as `P001`, `P002`… never by name |

---

## 🧭 Test flow

```mermaid
flowchart LR
    H([🏠 Home]) --> C[✅ Consent]
    C --> D[👤 Demographics]
    D --> T[⏱️ Tasks<br/>timer + notes]
    T --> E[💬 Exit<br/>questionnaire]
    E --> R[📊 Report]
    E -.->|Start new participant| C
```

> 💡 Pages after Consent stay locked until the participant agrees.

---

## 📊 What it measures

| Dimension | Metric | Where it comes from |
|---|---|---|
| 🎯 **Effectiveness** | Task success rate, errors | Observer marks each task |
| ⚡ **Efficiency** | Average time on task | Built-in timer |
| 😊 **Satisfaction** | Likert averages, **SUS score** (benchmark 68), ease (1-7) | Questionnaires |

---

## 🚀 Run it

**Online:** open **[usability-testing-toolfiu.streamlit.app](https://usability-testing-toolfiu.streamlit.app)** — nothing to install.

> ⚠️ The online demo is shared: anyone with the link sees the saved data, and it resets when the app restarts. For real tests, run it locally.

**Locally:**

```bash
git clone https://github.com/PieroEB/usability-testing-tool.git
cd usability-testing-tool
pip install -r requirements.txt
streamlit run app.py
```

Then open **http://localhost:8501** 🎉

> 🧪 Want to see the report without running a test? Go to **Report → Facilitator tools → Load 5 sample participants**.

---

## 🛠️ Customize it

Everything you need to adapt the tool to a new product is at the **top of `app.py`**:

| Setting | What to change |
|---|---|
| `PRODUCT_NAME` | The name of the product being tested |
| `CONSENT_TEXT` | The consent form |
| `TASKS` | Task name, description and success criteria |
| `LIKERT_ITEMS` | Your own 1-5 questions |
| `SUS_ITEMS` | The standard SUS (usually leave as is) |

Collected data is saved in `data/` as CSV files (ignored by Git to keep responses private).

---

## 🖼️ Screenshots

<table>
  <tr>
    <td align="center"><b>🏠 Home</b><br><img src="screenshots/home.jpg" width="100%"></td>
    <td align="center"><b>😊 Satisfaction & SUS</b><br><img src="screenshots/satisfaction.jpg" width="100%"></td>
  </tr>
</table>

---

## 🎓 About

Built for **HCI — Project 1**: an automated tool that supports the full usability testing process — consent, demographics, tasks, exit questionnaire and data analysis.

<div align="center">

Made with ❤️ by **Piero Espinoza**

</div>
