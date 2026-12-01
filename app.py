import streamlit as st
import pandas as pd
st.title("grade advisory agent")

starter_df = pd.DataFrame({
    "subject":['BIT 316', 'REL 215', 'UCC 100'],
    "marks":[70,91, 80]
})
edited_df=st.data_editor(starter_df,num_rows="dynamic")

st.write(edited_df)