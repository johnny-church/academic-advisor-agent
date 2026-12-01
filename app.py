import streamlit as st
import pandas as pd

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
    "subject":['BIT 316', 'REL 215', 'UCC 100'],
    "marks":[70,91, 80]
    })

edited_df=st.data_editor(starter_df,num_rows="dynamic")
if st.button("analyse"):
    result_df= edited_df.copy()
    result_df=result_df.dropna()
    result_df["grade"]=result_df["marks"].apply(classify)
    st.write(result_df)