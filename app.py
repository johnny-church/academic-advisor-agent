import streamlit as st
import pandas as pd
from logic import classify, clean_marks,find_duplicates,summarise,find_weak_subjects,risk_level,get_mode,final_mark,needed_to_pass,get_tips,build_report,build_pdf,answer_question,chart_data,semester_data,mark_colour



st.title("grade advisory agent")

starter_df = pd.DataFrame({
    "subject": ["BIT 316", "REL 215", "UCC 100"],
    "marks": [60.0, None, None],
    "cat1":[None,13.00,None],
    "cat2":[None,None,11.00]
})


if "analysed" not in st.session_state:
    st.session_state["analysed"]=False
if "messages" not in st.session_state:
    st.session_state["messages"] = []


if not st.session_state["analysed"]:
    name = st.text_input("Student name")
    reg_no = st.text_input("Registration number")
    course = st.text_input("Course")    

    st.caption("Enter CATs out of 15 each and the exam out of 70. Leave blank anything you don't have yet.")
    edited_df = st.data_editor(
            starter_df,
            num_rows="dynamic",
            column_config={
                "marks": st.column_config.NumberColumn(
                    "Mark (0-70)", min_value=0, max_value=70,
                    help="Enter your exam mark out of 70 only, not your unit total."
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
        if not name.strip() or not reg_no.strip() or not course.strip():
            st.warning("Fill in your name, registration number and course.")
        elif result_df.empty:
            st.warning("Enter at least one subject with a mark.")
        elif not dup_sub.empty:
            st.warning(f"These subjects were entered more than once: {', '.join(dup_sub)}")
        else:
            st.session_state["details"] = {"name": name, "reg_no": reg_no, "course": course}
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
    d = st.session_state["details"]
    st.subheader(f"{d['name']} | {d['reg_no']} | {d['course']}")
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
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Average", value=f"{avg:.2f}", delta=f"({classify(avg)})",
                      delta_color=mark_colour(avg), delta_arrow="off", border=True)
        with col2:
            st.metric(label="Best subject", value=f"{best_subject}", delta=f"{best_marks:.1f} total",
                      delta_color=mark_colour(best_marks), delta_arrow="off", border=True)
        with col3:
            st.metric(label="Weakest subject", value=f"{worst_subject}", delta=f"{worst_marks:.1f} total",
                      delta_color=mark_colour(worst_marks), delta_arrow="off", border=True)
    st.subheader("Risk level")
    if level=="low":
        st.success(f"{level.upper()}: {reason}")
    elif level=="medium":
        st.warning(f"{level.upper()}: {reason}")
    else:
        st.error(f"{level.upper()}: {reason}")

    if rows:
            st.subheader("What you need in the exam")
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
    report_text = build_report(d, result_df, avg, level, reason, weak_df, rows)

    st.subheader("Performance chart")
    subject = st.selectbox("Choose a subject", result_df["subject"])
    chart_row = result_df[result_df["subject"] == subject].iloc[0]
    
    st.bar_chart(chart_data(chart_row), x_label="Stage", y_label="Percentage (%)")
    st.caption("Dark = actual mark, light = predicted exam. All values are percentages of the paper's total.")
    st.caption(chart_row["analysis type"])

    st.subheader("Totals by subject")
    chart_type = st.radio("Chart type", ["Bar", "Line", "Area"], horizontal=True)
    sem_df = semester_data(result_df)

    if chart_type == "Line":
        st.line_chart(sem_df, x_label="Subject", y_label="Total (%)")
    elif chart_type == "Bar":
        st.bar_chart(sem_df, x_label="Subject", y_label="Total (%)")
    else:
        st.area_chart(sem_df, x_label="Subject", y_label="Total (%)")
    
            
    st.subheader("Ask the advisor")
    st.caption("Try: how am I doing? / what should I improve? / what do I need to pass?")
    
    with st.container():
        for m in st.session_state["messages"]:
                with st.chat_message(m["role"]):
                    st.write(m["content"])
        question = st.chat_input("Ask about your results")
        if question:
            answer = answer_question(question, avg, level, reason, weak_df, rows, result_df)
            st.session_state["messages"].append({"role": "user", "content": question})
            st.session_state["messages"].append({"role": "assistant", "content": answer})
            st.rerun()


    st.download_button(
    "Download report (PDF)",
    data=build_pdf(report_text),
    file_name="performance_report.pdf",
    mime="application/pdf",
)
        
    if st.button("start over"):
        st.session_state["analysed"] = False
        st.session_state["messages"] = []
        st.rerun()
    