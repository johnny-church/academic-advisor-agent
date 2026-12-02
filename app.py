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
    
    avg=result_df["marks"].mean()
    great=result_df["marks"].idxmax()
    least=result_df["marks"].idxmin()
    best_subject=result_df.loc[great, "subject"]
    best_marks=result_df.loc[great, "marks"]

    worst_subject=result_df.loc[least,"subject"]
    worst_marks=result_df.loc[least,"marks"]
    if result_df.empty:
        st.write("enter valid data")
    else:
        st.write(result_df)
        st.write(f"average is : {avg:.2f}")
        
        
        st.write(f"your best performed subject is : {best_subject} with {best_marks} marks")
        st.write(f"your least performed subject is : {worst_subject} with {worst_marks} marks")