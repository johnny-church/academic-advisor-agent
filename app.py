import streamlit as st
import pandas as pd
import numpy as np
from logic import classify, clean_marks,find_duplicates,summarise,find_weak_subjects,mark_risk,rating,risk_score,risk_level,get_mode,final_mark,needed_to_pass,get_tips



st.title("grade advisory agent")
details_df=pd.DataFrame({
    "name":pd.Series(dtype="str"),
    "reg_no":pd.Series(dtype="str"),
    "course":pd.Series(dtype="str"),
})
starter_df = pd.DataFrame({
    "subject": ["BIT 316", "REL 215", "UCC 100"],
    "marks": [60.0, None, None],
    "cat1":[None,13.00,None],
    "cat2":[None,None,11.00]
})


if "analysed" not in st.session_state:
    st.session_state["analysed"]=False

if not st.session_state["analysed"]:
    student_df=st.data_editor(
        details_df,
        num_rows="dynamic", 
        column_config={
            "name":st.column_config.TextColumn(
                "student name",
                required=True,
                help="enter student's name"
            ),
            "reg_no":st.column_config.TextColumn(
                "registratiion number",
                required=True,
                help="enter student's registration number"
            ),
            "course":st.column_config.TextColumn(
                "course name",
                required=True,
                help="enter student's course name"
            )

        }

    )
    edited_df = st.data_editor(
            starter_df,
            num_rows="dynamic",
            column_config={
                "marks": st.column_config.NumberColumn(
                    "Mark (0-70)", min_value=0, max_value=70
                ),
                "cat1": st.column_config.NumberColumn(
                    "cat1(0-15)",min_value=0,max_value=15
                ),
                "cat2": st.column_config.NumberColumn(
                    "cat2(0-15)",min_value=0,max_value=15
                )

            }
            
        )
    if st.button("analyse"):
        result_df = clean_marks(edited_df)
        dup_sub = find_duplicates(result_df)

        if result_df.empty:
            st.warning("Enter at least one subject with a mark.")
        elif not dup_sub.empty:
            st.warning(f"These subjects were entered more than once: {', '.join(dup_sub)}")
        else:
            st.session_state["details"] = student_df
            st.session_state["results"] = result_df
            st.session_state["analysed"] = True
            st.rerun()
    


else:
    result_df = st.session_state["results"].copy()
    
    result_df["total"] = result_df.apply(final_mark, axis=1)
    result_df["grade"] = result_df["total"].apply(classify)
    result_df["analysis type"]=result_df.apply(get_mode, axis=1)
    est_df = result_df[result_df["analysis type"].str.startswith("Estimate")]
    avg, best_subject, best_marks, worst_subject, worst_marks = summarise(result_df)
    st.write(st.session_state["details"])
    st.dataframe(
        result_df,
        column_config={
            "total": st.column_config.NumberColumn("total", format="%.1f"),
        },
    )
    rows = []
    for _, row in est_df.iterrows():
        needed, verdict = needed_to_pass(row)
        rows.append({"subject": row["subject"], "needed in exam (/70)": needed, "verdict": verdict})
    weak_df = find_weak_subjects(result_df)
    level, reason = risk_level(result_df)
    
    with st.container():
        col1,col2,col3=st.columns(3)
        with col1:
            st.metric(label="Average",value= f"{avg:.2f} ",delta= f"({classify(avg)})",delta_color="orange",delta_arrow="off",border=True)      
        with col2:
            st.metric(label="Best subject" , value= f"{best_subject}" ,delta= f"{best_marks:.1f} total",delta_color="green",delta_arrow="off",border=True)
        with col3:
            st.metric(label="Weakest subject",value= f"{worst_subject}",delta= f"{worst_marks:.1f} total",delta_color="red",delta_arrow="off",border=True)

    st.subheader("Risk level")
    if level=="low":
        st.success(f"{level.upper()}: {reason}")
    elif level=="medium":
        st.warning(f"{level.upper()}: {reason}")
    else:
        st.error(f"{level.upper()}: {reason}")

    if rows:
            st.dataframe(pd.DataFrame(rows))
    
    
    st.subheader("Subjects needing immediate attention")
    if weak_df.empty:
        st.success("No weak subjects, well done.")
    else:
        st.dataframe(weak_df)
        st.subheader("study tips")
        for _, row in weak_df.iterrows():
                with st.expander(f"{row['subject']}: {row['total']:.1f}"):
                    for tip in get_tips(row):
                        st.write("- " + tip)
    if st.button("start over"):
        st.session_state["analysed"] = False
        st.rerun()
