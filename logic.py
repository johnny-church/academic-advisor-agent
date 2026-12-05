import pandas as pd
PASS_MARK=40
WARN_MARK=50

def classify(mark):
    if pd.isna(mark):
        return "pending"
    if mark < 0 or mark > 100:
        return "invalid marks"
    elif mark >= 70:
        return "A"
    elif mark >= 60:
        return "B"
    elif mark >= 50:
        return "C"
    elif mark >= 40:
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
    avg =df["marks"].mean()
    best_row =df["marks"].idxmax()
    worst_row =df["marks"].idxmin()
    best_subject =df.loc[best_row, "subject"]
    best_marks =df.loc[best_row, "marks"]
    worst_subject =df.loc[worst_row, "subject"]
    worst_marks =df.loc[worst_row, "marks"]

    return avg,best_subject,best_marks,worst_subject,worst_marks
def severity(mark):
    if mark < PASS_MARK:
        return "critical"
    else :
        return"weak"
    

def find_weak_subjects(df):
    weak_df=df[df["marks"]<WARN_MARK].copy()
    weak_df["severity"] = weak_df["marks"].apply(severity)
    return weak_df


def mark_risk(mark):
    if mark >=PASS_MARK:
        return 0
    else:
        return max(0,(PASS_MARK-mark)/PASS_MARK)
def risk_score(df):
    risk=df["marks"].apply(mark_risk).mean()
    return risk

def rating(risk):
    if risk <=0.25:
        return "low"
    elif risk <= 0.5:
        return "medium"
    else:
        return"high"

def risk_level(df):
    total=len(df["marks"])
    average= df["marks"].mean()
    failed=len(df[df["marks"]<PASS_MARK])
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
        return "final (1 CAT)"
    elif cats==2 and not has_exam:
        return "Estimate"
    elif cats == 1 and not has_exam:
         return "Estimate (1 CAT)"
    elif cats ==0 and has_exam:
        return "exam review"
    else:
        return "partial review"
    
   

