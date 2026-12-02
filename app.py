import streamlit as st
import pandas as pd
import numpy as np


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


st.title("grade advisory agent")

starter_df = pd.DataFrame({
    "subject": ["BIT 316", "REL 215", "UCC 100"],
    "marks": [70.0, 91.0, 80.0],
})

edited_df = st.data_editor(
    starter_df,
    num_rows="dynamic",
    column_config={
        "marks": st.column_config.NumberColumn(
            "Mark (0-100)", min_value=0, max_value=100
        )
    },
)

if st.button("analyse"):
    result_df = edited_df.copy().dropna()
    result_df["subject"] = result_df["subject"].str.strip()

    dup_sub = result_df.loc[result_df["subject"].duplicated(), "subject"]

    if result_df.empty:
        st.warning("Enter at least one subject with a mark.")
    elif not dup_sub.empty:
        st.warning(f"These subjects were entered more than once: {', '.join(dup_sub)}")
    else:
        result_df["grade"] = result_df["marks"].apply(classify)

        avg = result_df["marks"].mean()
        best_row = result_df["marks"].idxmax()
        worst_row = result_df["marks"].idxmin()

        best_subject = result_df.loc[best_row, "subject"]
        best_marks = result_df.loc[best_row, "marks"]
        worst_subject = result_df.loc[worst_row, "subject"]
        worst_marks = result_df.loc[worst_row, "marks"]

        st.write(result_df)
        st.write(f"Average: {avg:.2f} (grade {classify(avg)})")
        st.write(f"Best subject: {best_subject} with {best_marks:.1f} marks")
        st.write(f"Weakest subject: {worst_subject} with {worst_marks:.1f} marks")