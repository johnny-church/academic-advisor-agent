def classify(mark):
    if mark < 0 or mark > 100:
        return "invalid marks"
    elif mark >= 75:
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
    result_df = df.copy().dropna(subset=["subject","marks"])
    result_df["subject"] = df["subject"].str.strip().str.upper()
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
    if mark < 40:
        return "critical"
    else :
        return"weak"
    

def find_weak_subjects(df):
    weak_df=df[df["marks"]<50].copy()
    weak_df["severity"] = weak_df["marks"].apply(severity)
    return weak_df