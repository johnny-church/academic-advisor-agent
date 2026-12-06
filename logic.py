import pandas as pd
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
