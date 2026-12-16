
import pandas as pd
import streamlit as st
from activity_database import ActivityDatabase


class studentsFeedback:

    def __init__(self):
        self.db = ActivityDatabase("feedback")

    def calculateCredits(self, score):
        if score >= 90:
            return 4
        if score >= 80:
            return 3
        if score >= 70:
            return 2
        return 0

    def getSections(self, df):
        sections = set()

        if df.empty:
            return []

        for value in df["alloted_section"].dropna():
            sections.update(
                x.strip()
                for x in str(value).split(",")
                if x.strip()
            )

        return sorted(sections)

    def checkDocument(self, semester, subject_type, subject, section):
        try:
            df = st.session_state.get(
                "handling_subjects",
                pd.DataFrame()
            )

            if df.empty:
                return False

            data = df[
                (df["subject_semister"] == semester)
                & (df["subject_type"] == subject_type)
                & (df["subject_name"] == subject)
            ]

            for _, row in data.iterrows():
                available = {
                    x.strip()
                    for x in str(row["alloted_section"]).split(",")
                    if x.strip()
                }

                if section in available:
                    return True

            return False

        except Exception as e:
            st.error(f"Subject Validation Error: {e}")
            return False

    def insertDocuments(self, df):
        return self.db.insert(df)

    def deleteAllRows(self):
        return self.db.delete_pending()

    def edit_document(self):
        try:
            columns = (
                "subject_name,subject_semester,subject_type,"
                "feed_back_score,awarded_credits"
            )

            df = self.db.editable_dataframe(columns)

            if df.empty:
                st.info(
                    "No student feedback entries are available for editing."
                )
                return

            config = {
                "subject_name": "Subject",
                "subject_semester": "Semester",
                "subject_type": "Subject Type",
                "feed_back_score": st.column_config.NumberColumn(
                    "Feedback Score",
                    min_value=0,
                    max_value=100,
                    step=1
                ),
                "awarded_credits": "Awarded Credits"
            }

            disabled = [
                "subject_name",
                "subject_semester",
                "subject_type",
                "awarded_credits"
            ]

            edited_df = st.data_editor(
                df,
                num_rows="fixed",
                use_container_width=True,
                hide_index=True,
                disabled=disabled,
                column_config=config,
                key="students_feedback_editor"
            )

            if st.toggle(
                "Update",
                key="students_feedback_update"
            ):

                edited_df["awarded_credits"] = (
                    edited_df["feed_back_score"]
                    .apply(self.calculateCredits)
                )

                edited_df = edited_df[
                    [
                        "subject_name",
                        "subject_semester",
                        "subject_type",
                        "feed_back_score",
                        "awarded_credits"
                    ]
                ]

                if self.db.replace_pending(edited_df):
                    st.success(
                        "Student Feedback Updated Successfully."
                    )
                else:
                    st.warning(
                        "Student Feedback Could Not Be Updated."
                    )

        except Exception as e:
            st.error(f"Feedback Edit Error: {e}")

    def viewDocuments(self):
        try:
            columns = (
                "subject_name,subject_semester,subject_type,"
                "feed_back_score,awarded_credits,hod_approval,admin_approval"
            )

            df = self.db.dataframe(columns)

            if df.empty:
                st.info("No Student Feedback Found.")
                return

            for _, row in df.iterrows():
                with st.container(border=True):

                    st.subheader(
                        str(row["subject_name"]),
                        divider=True,
                        text_alignment="center"
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write(
                            f"**Semester:** {row['subject_semester']}"
                        )
                        st.write(
                            f"**Subject Type:** {row['subject_type']}"
                        )

                    with col2:
                        st.write(
                            f"**Feedback Score:** {row['feed_back_score']}"
                        )
                        st.write(
                            f"**Awarded Credits:** {row['awarded_credits']}"
                        )

                    with col3:
                        st.write(
                            f"**HoD Approval:** {row['hod_approval']}"
                        )
                        st.write(
                            f"**Admin Approval:** {row['admin_approval']}"
                        )

        except Exception as e:
            st.error(f"Feedback View Error: {e}")

    def main_layout(self):

        if st.session_state.pop("students_feedback_reset", False):

            st.session_state["students_feedback_section"] = None
            st.session_state["students_feedback_subject"] = None
            st.session_state["students_feedback_score"] = 0

            st.toast(
                "Student Feedback Added Successfully!",
                icon="✅"
            )

        tab_entry, tab_edit, tab_view = st.tabs(
            ["Entry", "Edit", "View"]
        )

        with tab_entry:

            col1, col2 = st.columns(
                [1, 2],
                border=True,
                gap="small"
            )

            selected_section = None
            subject_type = None
            subject = None
            proceed = False

            subjects_df = st.session_state.get(
                "handling_subjects",
                pd.DataFrame()
            )

            with col1:

                st.subheader("Student Feedback Entry")

                semester = st.slider(
                    "Select Semester",
                    min_value=1,
                    max_value=8,
                    value=1,
                    step=1,
                    key="students_feedback_semester"
                )

                if subjects_df.empty:

                    st.warning(
                        "No subjects are assigned to this faculty."
                    )

                else:

                    semester_df = subjects_df[
                        subjects_df["subject_semister"] == semester
                    ]

                    if semester_df.empty:

                        st.info(
                            "You do not handle any subject in this semester."
                        )

                    else:

                        sections = self.getSections(semester_df)

                        if not sections:

                            st.warning(
                                "No sections are assigned to this faculty."
                            )

                        else:

                            selected_section = st.pills(
                                "Select Section",
                                sections,
                                selection_mode="single",
                                wrap=True,
                                key="students_feedback_section"
                            )

                            if selected_section:

                                section_df = semester_df[
                                    semester_df["alloted_section"].apply(
                                        lambda x: selected_section in {
                                            s.strip()
                                            for s in str(x).split(",")
                                            if s.strip()
                                        }
                                    )
                                ]

                                subject_options = (
                                    section_df[
                                        ["subject_name", "subject_type"]
                                    ]
                                    .dropna(
                                        subset=[
                                            "subject_name",
                                            "subject_type"
                                        ]
                                    )
                                    .drop_duplicates()
                                    .reset_index(drop=True)
                                )

                                if subject_options.empty:

                                    st.warning(
                                        "No subjects are assigned to this section."
                                    )

                                else:

                                    subject_labels = [
                                        f"{row['subject_name']} "
                                        f"({row['subject_type']})"
                                        for _, row in subject_options.iterrows()
                                    ]

                                    selected_subject = st.radio(
                                        "Select Subject",
                                        subject_labels,
                                        index=None,
                                        key="students_feedback_subject"
                                    )

                                    if selected_subject:

                                        selected_index = subject_labels.index(
                                            selected_subject
                                        )

                                        subject = subject_options.iloc[
                                            selected_index
                                        ]["subject_name"]

                                        subject_type = subject_options.iloc[
                                            selected_index
                                        ]["subject_type"]

                                        proceed = self.checkDocument(
                                            semester,
                                            subject_type,
                                            subject,
                                            selected_section
                                        )

                                        if proceed:
                                            st.success(
                                                "Subject assignment verified."
                                            )
                                        else:
                                            st.error(
                                                "You are not assigned to this subject."
                                            )

            with col2:

                if proceed:

                    st.subheader("Feedback Details")

                    feed_back_score = st.number_input(
                        "Enter Feedback Score",
                        min_value=0,
                        max_value=100,
                        value=0,
                        step=1,
                        key="students_feedback_score"
                    )

                    awarded_credits = self.calculateCredits(
                        feed_back_score
                    )

                    st.write(f"**Section:** {selected_section}")
                    st.write(f"**Semester:** {semester}")
                    st.write(f"**Subject Type:** {subject_type}")
                    st.write(f"**Subject:** {subject}")
                    st.write(f"**Feedback Score:** {feed_back_score}")

                    st.info(
                        f"Awarded Credits: {awarded_credits}"
                    )

                    if st.button(
                        "Add Entry",
                        key="students_feedback_add_entry",
                        type="secondary",
                        width="stretch"
                    ):

                        df = pd.DataFrame([{
                            "subject_name": subject,
                            "subject_semester": semester,
                            "subject_type": subject_type,
                            "feed_back_score": feed_back_score,
                            "awarded_credits": awarded_credits
                        }])

                        if self.insertDocuments(df):

                            st.session_state[
                                "students_feedback_reset"
                            ] = True

                            st.rerun()

                        else:

                            st.warning(
                                "Student Feedback Could Not Be Added."
                            )

        with tab_edit:
            self.edit_document()

        with tab_view:
            self.viewDocuments()
