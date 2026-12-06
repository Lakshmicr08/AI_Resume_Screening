
import streamlit as st
import pandas as pd
import plotly.express as px

from resume_processor import extract_resume_text
from matching_engine import compare_skills


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide"
)


# ==================================================
# 2. CUSTOM STYLING
# ==================================================

st.markdown("""
<style>

.main {
    background-color: #f7f9fc;
}

.block-container {
    padding-top: 2rem;
}

h1 {
    color: #17365D;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. WEBSITE HEADER
# ==================================================

st.title("📄 AI Resume Screening & Job Matching")

st.write(
    "An intelligent recruitment platform to analyse resumes, "
    "match candidates with job requirements and rank applicants."
)

st.divider()


# ==================================================
# 4. JOB REQUIREMENTS
# ==================================================

st.header("💼 Job Requirements")

job_title = st.text_input(
    "Enter Job Title",
    placeholder="Example: Python Developer"
)

company = st.text_input(
    "Company Name (Optional)",
    placeholder="Enter company name"
)

job_description = st.text_area(
    "Enter Complete Job Description",
    placeholder="Enter job responsibilities and qualifications...",
    height=150
)

required_skills = st.text_input(
    "Required Skills (Separate with commas)",
    placeholder="Python, SQL, Machine Learning, Git"
)

preferred_skills = st.text_input(
    "Preferred Skills (Separate with commas)",
    placeholder="Flask, Django, Docker"
)

st.divider()


# ==================================================
# 5. RESUME UPLOAD
# ==================================================

st.header("📂 Upload Candidate Resumes")

uploaded_files = st.file_uploader(
    "Upload one or multiple resumes",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)

if uploaded_files:

    st.success(
        f"{len(uploaded_files)} resume(s) uploaded successfully!"
    )

    for file in uploaded_files:
        st.write("📄", file.name)

st.divider()


# ==================================================
# 6. ANALYSE RESUMES BUTTON
# ==================================================

if st.button("🚀 Analyse Resumes", type="primary"):

    if not job_title.strip():

        st.error("Please enter a job title.")

    elif not job_description.strip():

        st.error("Please enter the job description.")

    elif not required_skills.strip() and not preferred_skills.strip():

        st.error("Please enter at least one required or preferred skill.")

    elif not uploaded_files:

        st.error("Please upload at least one resume.")

    else:

        st.header("📊 Candidate Analysis Results")

        candidate_results = []

        progress = st.progress(0)

        status = st.empty()

        total_files = len(uploaded_files)

        # ------------------------------------------
        # PROCESS EACH RESUME
        # ------------------------------------------

        for index, uploaded_file in enumerate(uploaded_files):

            status.write(
                f"Analysing {uploaded_file.name}..."
            )

            try:

                resume_text = extract_resume_text(uploaded_file)

                if not resume_text.strip():

                    st.warning(
                        f"No readable text found in {uploaded_file.name}"
                    )

                    continue

                result = compare_skills(
                    resume_text,
                    required_skills,
                    preferred_skills
                )

                candidate_results.append({

                    "name": uploaded_file.name,

                    "score": result["overall_score"],

                    "required_score": result["required_score"],

                    "preferred_score": result["preferred_score"],

                    "matched_required": result["matched_required"],

                    "missing_required": result["missing_required"],

                    "matched_preferred": result["matched_preferred"],

                    "missing_preferred": result["missing_preferred"],

                    "candidate_skills": result["candidate_skills"],

                    "details": result

                })

            except Exception as error:

                st.error(
                    f"Error processing {uploaded_file.name}: {error}"
                )

            progress.progress((index + 1) / total_files)

        status.empty()

        progress.empty()


        # ==================================================
        # 7. RANK CANDIDATES
        # ==================================================

        candidate_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )


        if candidate_results:

            st.success(
                f"Successfully analysed {len(candidate_results)} candidate(s)."
            )


            # ==================================================
            # 8. RECRUITMENT DASHBOARD
            # ==================================================

            st.header("📈 Recruitment Dashboard")

            total_candidates = len(candidate_results)

            highest_score = candidate_results[0]["score"]

            average_score = sum(
                candidate["score"]
                for candidate in candidate_results
            ) / total_candidates

            top_candidate = candidate_results[0]["name"]

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "Resumes Screened",
                    total_candidates
                )

            with col2:

                st.metric(
                    "Candidates Ranked",
                    total_candidates
                )

            with col3:

                st.metric(
                    "Highest Match",
                    f"{highest_score}%"
                )

            with col4:

                st.metric(
                    "Average Match",
                    f"{average_score:.1f}%"
                )

            st.write(
                f"🏆 **Top Candidate:** {top_candidate}"
            )

            st.divider()


            # ==================================================
            # 9. CANDIDATE COMPARISON CHART
            # ==================================================

            st.subheader("📊 Candidate Matching Comparison")

            chart_data = pd.DataFrame([

                {
                    "Candidate": candidate["name"],

                    "Matching Score": candidate["score"]

                }

                for candidate in candidate_results

            ])

            fig = px.bar(

                chart_data,

                x="Candidate",

                y="Matching Score",

                color="Matching Score",

                text="Matching Score",

                title="Candidate Ranking by Matching Percentage",

                color_continuous_scale="Blues"

            )

            fig.update_layout(

                yaxis_range=[0, 100],

                yaxis_title="Matching Percentage (%)",

                xaxis_title="Candidate Name"

            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.divider()


            # ==================================================
            # 10. SKILL COVERAGE CHART
            # ==================================================

            st.subheader("🎯 Skill Coverage Analysis")

            skill_data = pd.DataFrame({

                "Skill Category": [

                    "Required Skills",

                    "Preferred Skills"

                ],

                "Coverage": [

                    sum(
                        c["required_score"]
                        for c in candidate_results
                    ) / total_candidates,

                    sum(
                        c["preferred_score"]
                        for c in candidate_results
                    ) / total_candidates

                ]

            })

            skill_fig = px.bar(

                skill_data,

                x="Skill Category",

                y="Coverage",

                color="Skill Category",

                text="Coverage",

                title="Average Required and Preferred Skill Coverage"

            )

            skill_fig.update_layout(

                yaxis_range=[0, 100],

                yaxis_title="Coverage (%)"

            )

            st.plotly_chart(

                skill_fig,

                use_container_width=True

            )

            st.divider()


            # ==================================================
            # 11. CANDIDATE RANKING TABLE
            # ==================================================

            st.header("🏆 Candidate Ranking")

            ranking_data = []

            for rank, candidate in enumerate(
                candidate_results,
                start=1
            ):

                score = candidate["score"]

                if score >= 85:

                    level = "Excellent"

                elif score >= 70:

                    level = "Good"

                elif score >= 50:

                    level = "Moderate"

                else:

                    level = "Low"

                ranking_data.append({

                    "Rank": rank,

                    "Candidate": candidate["name"],

                    "Matching Score (%)": score,

                    "Required Coverage (%)": candidate["required_score"],

                    "Preferred Coverage (%)": candidate["preferred_score"],

                    "Matching Level": level

                })

            ranking_df = pd.DataFrame(ranking_data)

            st.dataframe(

                ranking_df,

                use_container_width=True,

                hide_index=True

            )

            st.divider()


            # ==================================================
            # 12. DOWNLOAD CANDIDATE REPORT
            # ==================================================

            st.subheader("📥 Download Screening Report")

            csv_data = ranking_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(

                label="⬇️ Download Candidate Report (CSV)",

                data=csv_data,

                file_name="candidate_screening_report.csv",

                mime="text/csv"

            )

            st.divider()


            # ==================================================
            # 13. INDIVIDUAL CANDIDATE DETAILS
            # ==================================================

            st.header("🔍 Detailed Candidate Analysis")

            for rank, candidate in enumerate(
                candidate_results,
                start=1
            ):

                score = candidate["score"]

                if score >= 85:

                    level = "Excellent"

                    medal = "🥇"

                elif score >= 70:

                    level = "Good"

                    medal = "🥈"

                elif score >= 50:

                    level = "Moderate"

                    medal = "🥉"

                else:

                    level = "Low"

                    medal = "📌"


                # ------------------------------------------
                # DISPLAY RANKED CANDIDATE
                # ------------------------------------------

                st.subheader(
                    f"{medal} Rank {rank}: {candidate['name']}"
                )

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Overall Matching Score",
                        f"{score}%"
                    )

                with col2:

                    st.metric(
                        "Required Skill Coverage",
                        f"{candidate['required_score']}%"
                    )

                with col3:

                    st.metric(
                        "Preferred Skill Coverage",
                        f"{candidate['preferred_score']}%"
                    )

                st.write(
                    f"**Matching Level:** {level}"
                )

                with st.expander(
                    f"View {candidate['name']} Skill Details"
                ):

                    details = candidate["details"]

                    st.write("### 🟢 Skills Found in Resume")

                    st.write(
                        details["candidate_skills"]
                        or "No known skills found"
                    )

                    st.write("### ✅ Matched Required Skills")

                    st.write(
                        details["matched_required"]
                        or "None found"
                    )

                    st.write("### ❌ Missing Required Skills")

                    st.write(
                        details["missing_required"]
                        or "None"
                    )

                    st.write("### ⭐ Matched Preferred Skills")

                    st.write(
                        details["matched_preferred"]
                        or "None found"
                    )

                    st.write("### 📌 Missing Preferred Skills")

                    st.write(
                        details["missing_preferred"]
                        or "None"
                    )

                    st.info(
                        "This score represents skill coverage using "
                        "the current matching algorithm. It does not "
                        "independently verify qualifications or "
                        "measure complete job suitability."
                    )

                st.divider()


        else:

            st.warning(
                "No resumes could be analysed. "
                "Please check your uploaded files."
            )


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.caption(
    "AI Resume Screening System | NLP & Machine Learning Project"
)
