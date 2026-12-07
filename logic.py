import pandas as pd
import numpy as np
from fpdf import FPDF  
PASS_MARK=40
WARN_MARK=50
tips_by_severity = {
    "critical": [
        "talk to your lecturer for guidance",
        "spend more time re-reading your course work to understand the basics",
        "visit the library for past papers and reading materials",
    ],
    "weak": [
        "do more revision questions",
        "try group discussions",
        "visit the library for past papers and reading materials",
    ],
}

def classify(total):
    if pd.isna(total):
        return "pending"
    if total < 0 or total > 100:
        return "invalid marks"
    elif total >= 70:
        return "A"
    elif total >= 60:
        return "B"
    elif total >= 50:
        return "C"
    elif total >= 40:
        return "pass"
    else:
        return "you fail"
        
def mark_colour(total):
    if total >= 60:
        return "green"
    elif total >= PASS_MARK:
        return "orange"
    else:
        return "red"
def clean_marks(df):
    result_df = df.copy().dropna(subset=["subject"])
    result_df = result_df.dropna(subset=["marks", "cat1", "cat2"], how="all")
    result_df["subject"] = result_df["subject"].str.strip().str.upper()
    return result_df
def find_duplicates(df):
    dup_sub=df.loc[df["subject"].duplicated(), "subject"]
    return dup_sub
def summarise(df):
    avg =df["total"].mean()
    best_row =df["total"].idxmax()
    worst_row =df["total"].idxmin()
    best_subject =df.loc[best_row, "subject"]
    best_marks =df.loc[best_row, "total"]
    worst_subject =df.loc[worst_row, "subject"]
    worst_marks =df.loc[worst_row, "total"]

    return avg,best_subject,best_marks,worst_subject,worst_marks
def severity(total):
    if total < PASS_MARK:
        return "critical"
    else :
        return"weak"
    

def find_weak_subjects(df):
    weak_df=df[df["total"]<WARN_MARK].copy()
    weak_df["severity"] = weak_df["total"].apply(severity)
    return weak_df


def mark_risk(mark):
    if mark >=PASS_MARK:
        return 0
    else:
        return max(0,(PASS_MARK-mark)/PASS_MARK)
def risk_score(df):
    risk=df["total"].apply(mark_risk).mean()
    return risk

def rating(risk):
    if risk <=0.25:
        return "low"
    elif risk <= 0.5:
        return "medium"
    else:
        return"high"

def risk_level(df):
    total=len(df["total"])
    average= df["total"].mean()
    failed=len(df[df["total"]<PASS_MARK])
    if failed >= total/2 or average< PASS_MARK:
        return "high", f"{failed} of {total} subjects below {PASS_MARK}"
    level=rating(risk_score(df))
    if failed >= 1 and level=="low":
        level="medium"
    if failed == 0:
        return level , f"no subjects are below {PASS_MARK}"
    reason=f"{failed} of {total} subjects below {PASS_MARK}"
    return level, reason
def get_mode(row):
    has_exam = not pd.isna(row["marks"])
    cats = row[["cat1", "cat2"]].notna().sum()

    if has_exam and cats == 2:
        return "Final (full)"
    elif has_exam and cats==1:
        return "Final (1 CAT)"
    elif cats==2 and not has_exam:
        return "Estimate"
    elif cats == 1 and not has_exam:
         return "Estimate (1 CAT)"
    elif cats ==0 and has_exam:
        return "exam only"
    else:
        return "partial review"
    
   
def final_mark(row):
    present = row[["cat1", "cat2"]].dropna()
    n = len(present)          
    cat_sum = present.sum()   
    has_exam = not pd.isna(row["marks"])
    if has_exam and n>0:
        return  (cat_sum/(15*n)*30) + row["marks"]
    elif has_exam and n==0:
        return row["marks"]/70 * 100
    elif not has_exam and n > 0:
        return cat_sum/(15*n)*100
    else:
        return None
def needed_to_pass(row):
    present = row[["cat1", "cat2"]].dropna()
    n = len(present)          
    cat_sum = present.sum()   
    cat_part= cat_sum/(15*n)*30
    needed=max(0,PASS_MARK-cat_part)
    verdict = needed/70
    if verdict <= 0.4:
        return f"{needed:.1f}/70", "safe"
    elif verdict <= 0.5:
        return f"{needed:.1f}/70", "tight"
    else:
        return f"{needed:.1f}/70", "at risk"

def get_tips(row):
    tips = list(tips_by_severity[row["severity"]])
    present = row[["cat1", "cat2"]].dropna()
    if len(present) > 0 and not pd.isna(row["marks"]):
        cat_pct = present.sum() / (15 * len(present)) * 100
        exam_pct = row["marks"] / 70 * 100
        if cat_pct - exam_pct >= 15:
            tips.append("your CATs were stronger than your exam, so practise timed past papers")
    return tips
def build_report(details, result_df, avg, level, reason, weak_df, rows):
    lines=[]
    lines.append("ACADEMIC PERFORMANCE REPORT")
    lines.append("")
    lines.append(f"Name: {details['name']}")
    lines.append(f"Registration number: {details['reg_no']}")
    lines.append(f"Course: {details['course']}")
    lines.append("")
    lines.append("RESULTS")
    for _, row in result_df.iterrows():
        lines.append(f"{row['subject']}: {row['total']:.1f} ({row['grade']}) - {row['analysis type']}")
    lines.append("")
    lines.append(f"Average: {avg:.1f}")
    lines.append(f"Risk level: {level.upper()} - {reason}")
    lines.append("")
    lines.append("SUBJECTS NEEDING ATTENTION")
    if weak_df.empty:
        lines.append("None, well done.")
    else:
        for _, row in weak_df.iterrows():
            lines.append(f"{row['subject']} ({row['severity']})")
            for tip in get_tips(row):
                lines.append("  - " + tip)
    lines.append("")
    if rows:
        lines.append("WHAT YOU NEED IN THE EXAM")
        for r in rows:
            lines.append(f"{r['subject']}: {r['needed in exam (/70)']} ({r['verdict']})")
    return "\n".join(lines)
def build_pdf(report_text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in report_text.split("\n"):
        pdf.multi_cell(0, 6, line if line else " ", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
average_words = ["average", "overall", "doing", "result", "gpa", "avg"]
risk_words = ["risk", "fail", "danger", "safe"]
weak_words = ["weak", "failing", "struggling", "poor", "below"]
best_words = ["best", "strongest", "worst", "weakest", "lowest", "highest"]
exam_words = ["need", "pass", "exam", "target", "required"]
improve_words = ["improve", "tips", "advice", "study", "revise", "help me"]
greeting_words = ["hi", "hello", "hey"]


def answer_question(question, avg, level, reason, weak_df, rows, result_df):
    q = question.lower()
    words = q.split()

    if any(word in q for word in improve_words):
        if weak_df.empty:
            return "You have no weak subjects right now. Keep up your study habits and revise a little every week."
        parts = []
        for _, row in weak_df.iterrows():
            parts.append(f"**{row['subject']}**")
            for tip in get_tips(row):
                parts.append("- " + tip)
            parts.append("")
        return "\n".join(parts)

    if any(word in q for word in exam_words):
        if not rows:
            return "All your exam marks are already in, so there is no exam target to work out."
        parts = []
        for r in rows:
            parts.append(f"- {r['subject']}: {r['needed in exam (/70)']} ({r['verdict']})")
        return "To pass, you need at least:\n" + "\n".join(parts)

    if any(word in q for word in best_words):
        best = result_df.loc[result_df["total"].idxmax()]
        worst = result_df.loc[result_df["total"].idxmin()]
        return (f"Your best subject is {best['subject']} ({best['total']:.1f}) "
                f"and your weakest is {worst['subject']} ({worst['total']:.1f}).")


    if any(word in q for word in weak_words):
        if weak_df.empty:
            return "You have no weak subjects."
        return "Your weak subjects are: " + ", ".join(weak_df["subject"])

    if any(word in q for word in risk_words):
        return f"Your risk level is {level.upper()}: {reason}."

    if any(word in q for word in average_words):
        return f"Your average is {avg:.1f} and your risk level is {level.upper()} ({reason})."

    if any(w in words for w in greeting_words) or "what can you do" in q or "help" in words:
        return ("Hello! I can tell you your average, risk level, weak subjects, best and weakest "
                "subjects, what you need in the exam, and tips to improve.")

    return "I can only help with your academic results. Try asking about your average, weak subjects, or what you need to pass."


def chart_data(row):
    c1_pct= None if  pd.isna(row["cat1"]) else row["cat1"]/15*100
    c2_pct=None if pd.isna(row["cat2"]) else row["cat2"]/15*100
    exam_pct=None if pd.isna(row["marks"]) else row["marks"]/70*100
    cat_pcts = [p for p in [c1_pct, c2_pct] if p is not None]
    
    predicted_pct = None

    if exam_pct is None:                    
        if len(cat_pcts) == 2:              
            slope, intercept = np.polyfit([1, 2], cat_pcts, 1)
            predicted_pct = max(0, min(100, slope * 3 + intercept))
        elif len(cat_pcts) == 1:            
            predicted_pct = cat_pcts[0]

    df = pd.DataFrame(
        {
            "actual": [c1_pct, c2_pct, exam_pct],
            "predicted": [None, None, predicted_pct],
        },
        index=["cat 1", "cat 2", "exam"],
    )
    return df.astype(float)
def semester_data(result_df):
    data = {}
    for _, row in result_df.iterrows():
        data[row["subject"]] = chart_data(row)["actual"]
    return result_df.set_index("subject")[["total"]]
