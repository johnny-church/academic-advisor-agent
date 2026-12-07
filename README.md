# Academic Advisor Agent

A rule-based academic advisory agent built with Python, Streamlit and pandas. A student enters their details, CAT marks and exam marks, and the agent analyses their performance, predicts where they are heading, and gives personalised advice, all from a single page.

## Features

- **Flexible marks entry:** enter whatever you have per unit: CATs only, CATs and exam, or exam only. The agent decides how to treat each unit (final result or estimate).
- **Performance analysis:** totals out of 100, grades, average, best and weakest unit, and weak units flagged as critical or weak.
- **Risk level:** a low, medium or high rating with a stated reason, from rules on the pass mark and the share of failed units.
- **Exam prediction:** for units without an exam, the agent shows the exam mark needed to pass (out of 70) and a verdict of safe, tight or at risk, plus a predicted exam score from the CAT trend.
- **Study tips:** advice chosen by severity and by pattern, for example CATs much stronger than the exam suggests practising timed past papers.
- **Charts:** a per-unit chart (CAT 1, CAT 2, actual or predicted exam) and a totals-by-unit chart.
- **Chat advisor:** ask about your average, weak units, what you need to pass or how to improve. Questions outside the student's results get a polite fallback.
- **Downloadable report:** a personalised PDF summary of results, risk, tips and exam targets.

## How the agent works

The agent is a rule-based expert system:

- **Knowledge base:** the pass mark and thresholds, study tips by severity, and keyword lists for chat topics.
- **Inference rules:** functions that combine the marks into a risk level, choose tips, and decide whether a unit is a final result or an estimate.
- **Prediction:** a simple linear trend (`np.polyfit`) through the two CAT scores, extended to the exam and kept between 0 and 100.

**Limitations:** thresholds are chosen by hand, the trend uses only two data points, and the chat matches keywords, so it answers only the topics it was designed for.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit page: input, results, charts, chat, report download |
| `logic.py` | Rules and calculations: grading, risk, prediction, tips, chat answers, report |

## Screenshots

![input page](screenshots/p8.png)
![output  page](screenshots/p1.png)
![studytips and performance graph page](screenshots/p2.png)
![graphs 1 page](screenshots/p3.png)
![graphs 2 page](screenshots/p4.png)
![graphs 3 page](screenshots/p5.png)
![chat advisor page](screenshots/p6.png)