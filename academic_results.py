
import pandas as pd
import streamlit as st
from activity_database import ActivityDatabase


class academicResults:

    def __init__(self):
        self.db = ActivityDatabase("academic_results")

    def calculateCredits(self, pass_percent):
        if pass_percent == 100:
            return 10
        if pass_percent >= 95:
            return 9
        if pass_percent >= 90:
            return 8
        if pass_percent >= 80:
            return 7
        if pass_percent >= 70:
            return 5
        if pass_percent >= 60:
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

    def checkDocument(self, semister, subject_type, subject, selected_section):
        try:
            df = st.session_state.get(
                "handling_subjects",
                pd.DataFrame()
            )

            if df.empty:
                return False

            data = df[
                (df["subject_semister"] == semister)
                & (df["subject_type"] == subject_type)
                & (df["subject_name"] == subject)
            ]

            if data.empty:
                return False

            for _, row in data.iterrows():

                available = {
                    x.strip()
                    for x in str(row["alloted_section"]).split(",")
                    if x.strip()
                }

                if selected_section in available:
                    return True

            return False

        except Exception as e:
            st.error(f"Document Check Error: {e}")
            return False

    def insertDocuments(self, df):
        return self.db.insert(df)

    def deleteAllRows(self):
        return self.db.delete_pending()

    def edit_document(self):
        try:
            columns = (
                "subject_name,subject_code,subject_semister,"
                "subject_sections,pass_percent,subject_credits,"
                "awarded_credits"
            )

            df = self.db.editable_dataframe(columns)

            if df.empty:
                st.info(
                    "No academic result entries are available for editing."
                )
                return

            config = {
                "subject_name": "Subject",
                "subject_code": "Subject Code",
                "subject_semister": "Semester",
                "subject_sections": "Sections",
                "pass_percent": st.column_config.NumberColumn(
                    "Pass Percent",
                    min_value=0,
                    max_value=100,
                    step=0.1
                ),
                "subject_credits": "Subject Credits",
                "awarded_credits": "Awarded Credits"
            }

            disabled = [
                "subject_name",
                "subject_code",
                "subject_credits",
                "awarded_credits",
                "subject_semister",
                "subject_sections"
            ]

            edited_df = st.data_editor(
                df,
                num_rows="delete",
                use_container_width=True,
                hide_index=True,
                disabled=disabled,
                column_config=config,
                key="academic_results_editor"
            )

            if st.toggle(
                "Update",
                key="academic_results_update"
            ):

                edited_df["awarded_credits"] = (
                    edited_df["pass_percent"]
                    .apply(self.calculateCredits)
                )

                edited_df = edited_df[
                    [
                        "subject_name",
                        "subject_code",
                        "subject_semister",
                        "subject_sections",
                        "pass_percent",
                        "subject_credits",
                        "awarded_credits"
                    ]
                ]

                if self.db.replace_pending(edited_df):
                    st.success(
                        "Academic Results Updated Successfully."
                    )
                else:
                    st.warning(
                        "Academic Results Could Not Be Updated."
                    )

        except Exception as e:
            st.error(f"Edit Error: {e}")

    def viewDocuments(self):
        try:
            columns = (
                "subject_name,subject_code,subject_semister,"
                "subject_sections,pass_percent,subject_credits,"
                "awarded_credits,hod_approval,admin_approval"
            )

            df = self.db.dataframe(columns)

            if df.empty:
                st.info("No Academic Results Found.")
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
                            f"**Subject Code:** {row['subject_code']}"
                        )
                        st.write(
                            f"**Semester:** {row['subject_semister']}"
                        )
                        st.write(
                            f"**Sections:** {row['subject_sections']}"
                        )

                    with col2:
                        st.write(
                            f"**Subject Credits:** {row['subject_credits']}"
                        )
                        st.write(
                            f"**Pass Percentage:** {row['pass_percent']}%"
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
            st.error(f"View Error: {e}")

    def main_layout(self):

        if st.session_state.pop("academic_results_reset", False):

            st.session_state["academic_results_semister"] = 1
            st.session_state["academic_results_section"] = None
            st.session_state["academic_results_subject"] = None
            st.session_state["academic_results_pass_percent"] = 0.0

            st.toast(
                "Academic Result Added Successfully!",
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

                st.subheader("Academic Result Entry")

                semister = st.slider(
                    "Select Semister",
                    min_value=1,
                    max_value=8,
                    value=1,
                    step=1,
                    key="academic_results_semister"
                )

                if subjects_df.empty:

                    st.warning(
                        "No subjects are assigned to this faculty."
                    )

                else:

                    sections = self.getSections(subjects_df)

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
                            key="academic_results_section"
                        )

                        if selected_section:

                            section_df = subjects_df[
                                subjects_df["alloted_section"].apply(
                                    lambda x: selected_section in {
                                        s.strip()
                                        for s in str(x).split(",")
                                        if s.strip()
                                    }
                                )
                            ]

                            subject_df = section_df[
                                section_df["subject_semister"] == semister
                            ]

                            if subject_df.empty:

                                st.warning(
                                    "No subjects are assigned to this "
                                    "section for the selected semester."
                                )

                            else:

                                subject_options = (
                                    subject_df[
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
                                        "No valid subjects are available."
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
                                        key="academic_results_subject"
                                    )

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
                                        semister,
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
                                            "Selected subject and section "
                                            "are not assigned to you."
                                        )

            with col2:

                if (
                    subject_type
                    and selected_section
                    and subject
                    and proceed
                ):

                    st.subheader("Result Details")

                    pass_percent = st.number_input(
                        "Enter Pass Percent",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=0.1,
                        key="academic_results_pass_percent"
                    )

                    awarded_credits = self.calculateCredits(
                        pass_percent
                    )

                    st.info(
                        f"Awarded Credits: {awarded_credits}"
                    )

                    if st.button(
                        "Add Entry",
                        key="academic_results_add_entry",
                        type="secondary",
                        width="stretch"
                    ):

                        subject_data = subjects_df[
                            (subjects_df["subject_semister"] == semister)
                            & (subjects_df["subject_type"] == subject_type)
                            & (subjects_df["subject_name"] == subject)
                        ]

                        subject_data = subject_data[
                            subject_data["alloted_section"].apply(
                                lambda x: selected_section in {
                                    s.strip()
                                    for s in str(x).split(",")
                                    if s.strip()
                                }
                            )
                        ]

                        subject_code = (
                            subject_data.iloc[0]["subject_code"]
                            if not subject_data.empty
                            else ""
                        )

                        subject_credits = (
                            subject_data.iloc[0]["subject_credits"]
                            if not subject_data.empty
                            else 0
                        )

                        df = pd.DataFrame([{
                            "subject_name": subject,
                            "subject_code": subject_code,
                            "subject_semister": semister,
                            "subject_sections": selected_section,
                            "pass_percent": pass_percent,
                            "subject_credits": subject_credits,
                            "awarded_credits": awarded_credits
                        }])

                        if self.insertDocuments(df):

                            st.session_state[
                                "academic_results_reset"
                            ] = True

                            st.rerun()

                        else:

                            st.warning(
                                "Academic Result Could Not Be Added."
                            )

        with tab_edit:
            self.edit_document()

        with tab_view:
            self.viewDocuments()
