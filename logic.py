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
    result_df = df.copy().dropna()
    result_df["subject"] = df["subject"].str.strip()
    return result_df
def find_duplicates(df):
    dup_sub=df.loc[df["subject"].duplicated(), "subject"]
    return dup_sub

    