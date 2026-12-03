import streamlit as st
import pandas as pd
import numpy as np
from logic import classify, clean_marks,find_duplicates,summarise,find_weak_subjects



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
    result_df = clean_marks(edited_df)
    result_df = edited_df.copy().dropna()
    result_df["subject"] = result_df["subject"].str.strip()
    weak_df=find_weak_subjects(result_df)
    
    dup_sub = find_duplicates(result_df)
    if result_df.empty:
        st.warning("Enter at least one subject with a mark.")
    elif not dup_sub.empty:
        st.warning(f"These subjects were entered more than once: {', '.join(dup_sub)}")
    else:
        result_df["grade"] = result_df["marks"].apply(classify)
        avg, best_subject, best_marks, worst_subject, worst_marks = summarise(result_df)

        st.write(result_df)
        st.write(f"Average: {avg:.2f} (grade {classify(avg)})")
        st.write(f"Best subject: {best_subject} with {best_marks:.1f} marks")
        st.write(f"Weakest subject: {worst_subject} with {worst_marks:.1f} marks")

    if weak_df.empty:
                    st.success("no weak subject , well done")
    else:
                    st.subheader("subject rating")
                    st.dataframe(weak_df)