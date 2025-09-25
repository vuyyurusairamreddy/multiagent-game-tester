import streamlit as st
import requests
import time
import json
import pandas as pd

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Multi-Agent Game Tester",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

def prepare_dataframe_for_display(df):
    """Prepare DataFrame for display by handling complex data types."""
    df_display = df.copy()

    # Convert problematic columns to string representation
    for col in df_display.columns:
        if df_display[col].dtype == 'object':
            # Check if column contains complex objects
            try:
                # Try to convert to string if it contains lists/dicts
                sample_vals = df_display[col].dropna().head(3)
                if len(sample_vals) > 0:
                    for val in sample_vals:
                        if isinstance(val, (list, dict)):
                            df_display[col] = df_display[col].astype(str)
                            break
            except:
                # If all else fails, convert to string
                df_display[col] = df_display[col].astype(str)

    return df_display

def main():
    st.title(" Multi-Agent Game Tester")
    st.markdown("**LangChain + FastAPI + Streamlit POC**")

    # Sidebar
    with st.sidebar:
        st.header("Controls")

        # API Status Check
        api_status = check_api_status()
        if api_status:
            st.success(" API Connected")
        else:
            st.error(" API Disconnected")
            st.info("Make sure FastAPI backend is running on localhost:8000")

        st.markdown("---")

        # Test Configuration
        st.subheader("Test Configuration")
        target_url = st.text_input("Target URL", "https://play.ezygamers.com/")
        num_cases = st.slider("Number of Test Cases", 1, 30, 20)

        st.markdown("---")

        # Reset button
        if st.button(" Reset All Data", type="secondary"):
            reset_data()

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs([" Test Execution", " Results Dashboard", " Detailed Reports", " Analysis"])

    with tab1:
        show_execution_tab(target_url, num_cases)

    with tab2:
        show_dashboard_tab()

    with tab3:
        show_reports_tab()

    with tab4:
        show_analysis_tab()

def check_api_status():
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        return response.status_code == 200
    except:
        return False

def reset_data():
    try:
        requests.delete(f"{API_BASE_URL}/reset")
        st.success(" Data reset successfully")
        time.sleep(1)
        st.rerun()
    except:
        st.error(" Failed to reset data")

def show_execution_tab(target_url, num_cases):
    st.header("Test Execution Pipeline")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.subheader("1️ Plan Tests")
        if st.button(" Generate Test Cases", type="primary", use_container_width=True):
            with st.spinner("Planning test cases..."):
                plan_tests(target_url, num_cases)

    with col2:
        st.subheader("2️ Rank Tests")
        if st.button(" Rank & Select Top 10", use_container_width=True):
            with st.spinner("Ranking test cases..."):
                rank_tests()

    with col3:
        st.subheader("3️ Execute Tests")
        if st.button("⚡ Execute Selected Tests", use_container_width=True):
            with st.spinner("Starting test execution..."):
                execute_tests()

    with col4:
        st.subheader("4️ Get Report")
        if st.button(" Fetch Final Report", use_container_width=True):
            with st.spinner("Generating report..."):
                fetch_report()

    show_current_status()

def plan_tests(target_url, num_cases):
    try:
        response = requests.post(f"{API_BASE_URL}/plan", json={
            "target_url": target_url,
            "num_cases": num_cases
        })

        if response.status_code == 200:
            result = response.json()
            st.session_state['test_cases'] = result.get('test_cases', [])
            st.success(f" Generated {len(st.session_state['test_cases'])} test cases")
        else:
            st.error(f" Planning failed: {response.text}")

    except Exception as e:
        st.error(f" Error during planning: {str(e)}")

def rank_tests():
    try:
        response = requests.post(f"{API_BASE_URL}/rank")

        if response.status_code == 200:
            result = response.json()
            st.session_state['top_tests'] = result.get('top_tests', [])
            st.success(f" Selected top {len(st.session_state['top_tests'])} tests")
        else:
            st.error(f" Ranking failed: {response.text}")

    except Exception as e:
        st.error(f" Error during ranking: {str(e)}")

def execute_tests():
    try:
        response = requests.post(f"{API_BASE_URL}/execute")

        if response.status_code == 200:
            result = response.json()
            st.success(" Test execution started in background")
            st.info(" Please wait and click 'Fetch Final Report' to see results")
        else:
            st.error(f" Execution failed: {response.text}")

    except Exception as e:
        st.error(f" Error during execution: {str(e)}")

def fetch_report():
    try:
        response = requests.get(f"{API_BASE_URL}/report")

        if response.status_code == 200:
            result = response.json()
            st.session_state['final_report'] = result.get('final_report')
            st.session_state['execution_reports'] = result.get('execution_reports')

            status = result.get('status', 'unknown')
            if status == 'complete':
                st.success(" Final report generated successfully!")
            elif status in ['executing', 'analyzing']:
                st.info(f" Status: {status.title()}. Please wait and try again.")
            else:
                st.warning(f" Status: {status}")
        else:
            st.error(f" Failed to fetch report: {response.text}")

    except Exception as e:
        st.error(f" Error fetching report: {str(e)}")

def show_current_status():
    st.markdown("---")
    st.subheader(" Current Status")

    try:
        response = requests.get(f"{API_BASE_URL}/status")
        if response.status_code == 200:
            status_data = response.json()
            status = status_data.get('status', 'unknown')

            status_colors = {
                'idle': '', 'planning': '', 'plan_complete': '',
                'ranking': '', 'rank_complete': '', 'executing': '',
                'execution_complete': '', 'analyzing': '',
                'complete': '', 'error': ''
            }

            st.info(f"{status_colors.get(status, '?')} Status: **{status.replace('_', ' ').title()}**")

    except:
        st.warning("Could not fetch status from API")

def show_dashboard_tab():
    st.header(" Results Dashboard")

    if 'final_report' not in st.session_state or not st.session_state['final_report']:
        st.info(" No report data available. Please execute tests first.")
        return

    report = st.session_state['final_report']

    # Quality Metrics Overview
    st.subheader("Quality Metrics")
    quality_metrics = report.get('quality_metrics', {})

    if quality_metrics:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Pass Rate", f"{quality_metrics.get('pass_rate', 0):.1%}")
        with col2:
            st.metric("Quality Score", f"{quality_metrics.get('overall_quality_score', 0):.2f}")
        with col3:
            st.metric("Quality Grade", quality_metrics.get('quality_grade', 'N/A'))
        with col4:
            st.metric("Artifact Capture", f"{quality_metrics.get('artifact_capture_rate', 0):.1%}")

    # Performance Analysis
    st.subheader("Performance Analysis")
    performance = report.get('performance_analysis', {})

    if performance:
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Execution Time", f"{performance.get('total_execution_time', 0):.2f}s")
            st.metric("Average Test Time", f"{performance.get('average_execution_time', 0):.2f}s")

        with col2:
            st.metric("Fastest Test", f"{performance.get('min_execution_time', 0):.2f}s")
            st.metric("Slowest Test", f"{performance.get('max_execution_time', 0):.2f}s")

def show_reports_tab():
    st.header(" Detailed Reports")

    # Show generated test cases
    if 'test_cases' in st.session_state and st.session_state['test_cases']:
        with st.expander(" Generated Test Cases", expanded=False):
            try:
                df_tests = pd.DataFrame(st.session_state['test_cases'])
                df_tests_display = prepare_dataframe_for_display(df_tests)
                st.dataframe(df_tests_display, use_container_width=True)
            except Exception as e:
                st.error(f"Error displaying test cases: {str(e)}")
                st.json(st.session_state['test_cases'][:3])  # Show first 3 as JSON fallback

    # Show top selected tests
    if 'top_tests' in st.session_state and st.session_state['top_tests']:
        with st.expander(" Top Selected Tests", expanded=False):
            try:
                df_top = pd.DataFrame(st.session_state['top_tests'])
                df_top_display = prepare_dataframe_for_display(df_top)
                st.dataframe(df_top_display, use_container_width=True)
            except Exception as e:
                st.error(f"Error displaying top tests: {str(e)}")
                st.json(st.session_state['top_tests'][:3])  # Show first 3 as JSON fallback

    # Show execution results with improved error handling
    if 'execution_reports' in st.session_state and st.session_state['execution_reports']:
        with st.expander("⚡ Execution Results", expanded=True):
            exec_data = st.session_state['execution_reports']

            try:
                if isinstance(exec_data, dict) and 'test_results' in exec_data:
                    test_results = exec_data['test_results']

                    # Create simplified view for table display
                    simplified_results = []
                    for result in test_results:
                        simplified_result = {
                            'Test ID': result.get('test_id'),
                            'Title': result.get('title', 'N/A')[:50],  # Truncate long titles
                            'Status': result.get('status'),
                            'Execution Time (s)': round(result.get('execution_time', 0), 2),
                            'Steps Count': len(result.get('steps_executed', [])),
                            'Artifacts Count': len(result.get('artifacts', [])),
                            'Has Error': 'Yes' if result.get('error_message') else 'No'
                        }
                        simplified_results.append(simplified_result)

                    if simplified_results:
                        df_results = pd.DataFrame(simplified_results)
                        st.dataframe(df_results, use_container_width=True)

                        # Individual test details
                        st.subheader("Individual Test Details")
                        test_ids = [r.get('test_id') for r in test_results]
                        selected_test = st.selectbox("Select test for detailed view:", ['Select a test...'] + test_ids)

                        if selected_test and selected_test != 'Select a test...':
                            test_detail = next((r for r in test_results if r.get('test_id') == selected_test), None)
                            if test_detail:
                                col1, col2 = st.columns(2)

                                with col1:
                                    st.write("**Test Summary:**")
                                    st.write(f"- **ID:** {test_detail.get('test_id')}")
                                    st.write(f"- **Title:** {test_detail.get('title', 'N/A')}")
                                    st.write(f"- **Status:** {test_detail.get('status')}")
                                    st.write(f"- **Execution Time:** {test_detail.get('execution_time', 0):.2f}s")
                                    if test_detail.get('error_message'):
                                        st.write(f"- **Error:** {test_detail.get('error_message')}")

                                with col2:
                                    st.write("**Execution Steps:**")
                                    steps = test_detail.get('steps_executed', [])
                                    if steps:
                                        for i, step in enumerate(steps, 1):
                                            status_icon = "" if step.get('status') == 'passed' else "❌"
                                            st.write(f"{status_icon} **Step {i}:** {step.get('description', 'N/A')}")
                                    else:
                                        st.write("No steps recorded")

                                # Artifacts section
                                artifacts = test_detail.get('artifacts', [])
                                if artifacts:
                                    st.write("**Captured Artifacts:**")
                                    for j, artifact in enumerate(artifacts, 1):
                                        artifact_type = artifact.get('type', 'Unknown')
                                        artifact_preview = str(artifact.get('content', 'No content'))[:100]
                                        st.write(f"{j}. **{artifact_type}:** {artifact_preview}...")
                    else:
                        st.warning("No test results available")
                else:
                    st.warning("No execution data available")
            except Exception as e:
                st.error(f"Error displaying execution results: {str(e)}")
                st.json(exec_data)  # Fallback to JSON view

    # Final analysis report
    if 'final_report' in st.session_state and st.session_state['final_report']:
        with st.expander(" Final Analysis Report (JSON View)", expanded=False):
            st.json(st.session_state['final_report'])

def show_analysis_tab():
    st.header(" Analysis & Recommendations")

    if 'final_report' not in st.session_state or not st.session_state['final_report']:
        st.info(" No analysis data available. Execute tests first.")
        return

    report = st.session_state['final_report']

    # Recommendations
    recommendations = report.get('recommendations', [])
    if recommendations:
        st.subheader(" Recommendations")
        for i, rec in enumerate(recommendations, 1):
            st.info(f"{i}. {rec}")
    else:
        st.write("No recommendations available")

    # Triage Notes
    triage_notes = report.get('triage_notes', [])
    if triage_notes:
        st.subheader(" Triage Notes")
        for note in triage_notes:
            priority_colors = {'high': 'red', 'medium': 'yellow', 'low': 'green'}
            priority_icon = priority_colors.get(note.get('priority', 'medium'), 'white')

            with st.container():
                st.markdown(f"{priority_icon} **Test {note.get('test_id')}** - {note.get('type', 'Issue')}")
                st.write(f"**Issue:** {note.get('issue', 'No description')}")
                st.write(f"**Action:** {note.get('suggested_action', 'No action specified')}")
                st.markdown("---")
    else:
        st.write("No triage notes available")

    # Validation Results
    validation = report.get('validation_results', {})
    if validation:
        st.subheader(" Validation Results")
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Tests Validated", validation.get('total_tests_validated', 0))
            st.metric("Valid Results", validation.get('valid_results', 0))

        with col2:
            st.metric("Validation Score", f"{validation.get('validation_score', 0):.2f}")

        issues = validation.get('validation_issues', [])
        if issues:
            st.warning(f"Found {len(issues)} validation issues")
            for issue in issues:
                st.write(f"- Test {issue.get('test_id')}: {', '.join(issue.get('issues', []))}")

if __name__ == "__main__":
    main()
