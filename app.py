import streamlit as st
from core.analyzer import analyze_source
from pathlib import Path
from core.ai_client import OllamaClient, AIClientError

from core.report_generator import (
    ReportGenerator,
    ReportGenerationError
)

from core.test_generator import (
    TestGenerator,
    TestGenerationError,
    validate_test_code
)

from core.test_runner import (
    TestRunner,
    TestExecutionError
)

from core.failure_analyzer import (
    FailureAnalyzer,
    FailureAnalysisError,
    extract_failures
)

from config import MAX_GENERATED_TESTS, MAX_SOURCE_SIZE

from config import (
    APP_NAME,
    APP_VERSION,
    APP_DESCRIPTION,
    DEFAULT_MODEL
)

from config import MAX_SOURCE_SIZE


# ======================================
# Page Configuration
# ======================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def save_generated_test_edits():

    result = st.session_state.get(
        "generated_tests"
    )

    if result is not None:

        result["test_code"] = (
            st.session_state["generated_test_editor"]
        )

    st.session_state.pop(
        "approved_tests", None
    )

    st.session_state.pop(
        "test_execution_result", None
    )

# ======================================
# Sidebar
# ======================================

with st.sidebar:

    st.title("AeroTest AI")

    st.caption(f"Version {APP_VERSION}")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Source Code Analysis",
            "AI Test Generation",
            "Test Execution",
            "Reports"
        ]
    )

    st.divider()

    st.subheader("AI Configuration")

    st.write("Active model:")

    st.code(DEFAULT_MODEL)

    st.caption("Local AI powered by Ollama")

    if st.button("Check AI Connection"):

        client = OllamaClient()

        st.session_state["ai_connection"] = (
            client.check_connection()
        )

    connection = st.session_state.get("ai_connection")

    if connection is not None:

        if connection["connected"]:

            st.success("Ollama connected")

            if connection["model_available"]:

                st.success("AI model available")

            else:

                st.warning("Selected AI model not installed")

            with st.expander("Available Models"):

                for model in connection["available_models"]:

                    st.write(model)

        else:

            st.error(connection["error"])


# ======================================
# Main Application
# ======================================

if page == "Dashboard":

    st.title("✈️ AeroTest AI")

    st.subheader(APP_DESCRIPTION)

    st.write(
        "Analyze Python source code, generate "
        "automated tests using artificial intelligence, "
        "and evaluate software quality."
    )

    # Retrieve current session data

    source_code = st.session_state.get(
        "source_code"
    )

    filename = st.session_state.get(
        "source_filename"
    )

    analysis = st.session_state.get(
        "analysis"
    )

    generated = st.session_state.get(
        "generated_tests"
    )

    approved = st.session_state.get(
        "approved_tests"
    )

    execution = st.session_state.get(
        "test_execution_result"
    )

    # Prevent outdated results from appearing

    if generated is not None:

        if (
            generated["source_code"] != source_code
            or generated["source_filename"] != filename
        ):

            generated = None

    if approved is not None:

        if (
            approved["source_code"] != source_code
            or approved["filename"] != filename
        ):

            approved = None

    if execution is not None:

        if (
            approved is None
            or execution.get("approval") != approved
        ):

            execution = None

    # Calculate dashboard statistics

    tests_generated = (
        generated["generated_count"]
        if generated else 0
    )

    tests_passed = (
        execution["passed"]
        if execution else 0
    )

    tests_failed = (
        execution["failed"]
        if execution else 0
    )

    pass_rate = (
        execution["pass_rate"]
        if execution else 0
    )

    execution_time = (
        execution["execution_time"]
        if execution else 0
    )

    coverage = "N/A"

    if execution is not None:

        coverage_value = execution.get("coverage")

        if isinstance(coverage_value, (int, float)):

            coverage = f"{coverage_value:.2f}%"

    # Main statistics

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Tests Generated",
        tests_generated
    )

    col2.metric(
        "Tests Passed",
        tests_passed
    )

    col3.metric(
        "Tests Failed",
        tests_failed
    )

    col4.metric(
        "Code Coverage",
        coverage
    )

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "Pass Rate",
        f"{pass_rate}%" if execution else "N/A"
    )

    col6.metric(
        "Execution Time",
        f"{execution_time}s" if execution else "N/A"
    )

    col7.metric(
        "Tests Executed",
        execution["total"] if execution else 0
    )

    # Current source program

    st.divider()

    st.subheader("Current Source Program")

    if analysis is not None and filename is not None:

        st.write(
            "Source file:",
            filename
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Lines of Code",
            analysis["total_lines"]
        )

        col2.metric(
            "Functions / Methods",
            analysis["total_functions"]
        )

        col3.metric(
            "Classes",
            analysis["total_classes"]
        )

        col4.metric(
            "Total Complexity",
            analysis["total_complexity"]
        )

    else:

        st.info(
            "No source code has been analyzed yet."
        )

    # Workflow progress

    st.divider()

    st.subheader("Testing Workflow Progress")

    workflow_steps = [
        (
            "Source Code Analysis",
            analysis is not None
        ),
        (
            "AI Test Generation",
            generated is not None
        ),
        (
            "Human Review and Approval",
            approved is not None
        ),
        (
            "Automated Test Execution",
            execution is not None
        )
    ]

    completed_steps = sum(
        completed
        for _, completed in workflow_steps
    )

    progress = completed_steps / len(workflow_steps)

    st.progress(progress)

    st.caption(
        f"{completed_steps} of "
        f"{len(workflow_steps)} workflow stages completed."
    )

    for step, completed in workflow_steps:

        if completed:

            st.success(f"✅ {step}")

        else:

            st.info(f"⏳ {step}")

    # Latest execution results

    st.divider()

    st.subheader("Latest Test Execution")

    if execution is not None:

        if execution["exit_code"] == 0:

            st.success("All executed tests passed.")

        elif execution["exit_code"] == 1:

            st.warning(
                "Testing completed with failures."
            )

        else:

            st.error(
                f"Pytest exited with code "
                f"{execution['exit_code']}."
            )

        st.progress(
            pass_rate / 100
        )

        st.caption(
            f"Test pass rate: {pass_rate}%"
        )

        rows = []

        for test in execution["tests"]:

            rows.append({
                "Test": test.get("nodeid", ""),
                "Outcome": test.get(
                    "outcome", "unknown"
                ).upper()
            })

        if rows:

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True
            )

        with st.expander("View Latest Pytest Output"):

            st.code(
                execution["stdout"],
                language="text"
            )

    else:

        st.info(
            "Execute approved tests to view "
            "the latest testing results."
        )

    st.divider()

    st.warning(
        "Only execute trusted source code and reviewed "
        "test cases. Local test execution is not "
        "a security sandbox."
    )

elif page == "Source Code Analysis":

    st.title("Source Code Analysis")

    st.write(
        "Analyze Python source code without executing it."
    )

    source_option = st.radio(
        "Select source code",
        [
            "Example Program",
            "Upload Python File"
        ]
    )

    source_code = None
    filename = None

    if source_option == "Example Program":

        filename = st.selectbox(
            "Select an aerospace example",
            [
                "flight_calculator.py",
                "passenger_manager.py",
                "media_validator.py"
            ]
        )

        source_code = Path(
            "examples", filename
        ).read_text(encoding="utf-8")

    else:

        uploaded_file = st.file_uploader(
            "Upload a Python file",
            type=["py"]
        )

        if uploaded_file is not None:

            filename = uploaded_file.name

            if uploaded_file.size > MAX_SOURCE_SIZE:

                st.error(
                    "Source file exceeds the maximum "
                    "allowed size of 100 KB."
                )

            else:

                try:

                    source_code = uploaded_file.getvalue().decode(
                        "utf-8"
                    )

                except UnicodeDecodeError:

                    st.error(
                        "File must use UTF-8 encoding."
                    )

            try:

                source_code = uploaded_file.getvalue().decode(
                    "utf-8"
                )

            except UnicodeDecodeError:

                st.error("File must use UTF-8 encoding.")

    if source_code is not None:

        st.subheader("Source Code")

        with st.expander("View Python source code"):

            st.code(source_code, language="python")

        if st.button(
            "Analyze Source Code",
            type="primary"
        ):

            try:

                analysis = analyze_source(source_code)

                if (
                    st.session_state.get("source_code") != source_code
                    or st.session_state.get("source_filename") != filename
                ):
                    for key in (
                        "generated_tests",
                        "generated_test_editor",
                        "approved_tests",
                        "test_execution_result"
                    ):
                        st.session_state.pop(key, None)

                st.session_state["source_code"] = source_code
                st.session_state["source_filename"] = filename
                st.session_state["analysis"] = analysis

                st.success("Source code analysis completed.")

            except ValueError as error:

                st.session_state.pop("analysis", None)
                st.session_state.pop("source_code", None)
                st.session_state.pop("source_filename", None)

                for key in (
                    "generated_tests",
                    "generated_test_editor",
                    "approved_tests",
                    "test_execution_result"
                ):
                    st.session_state.pop(key, None)

                st.error(str(error))

        analysis = st.session_state.get("analysis")

        if (
            analysis is not None
            and st.session_state.get("source_filename") == filename
            and st.session_state.get("source_code") == source_code
        ):

            st.divider()

            st.subheader("Analysis Summary")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Lines of Code",
                analysis["total_lines"]
            )

            col2.metric(
                "Functions / Methods",
                analysis["total_functions"]
            )

            col3.metric(
                "Classes",
                analysis["total_classes"]
            )

            col4.metric(
                "Imports",
                analysis["total_imports"]
            )

            col5, col6, col7, col8 = st.columns(4)

            col5.metric(
                "Conditionals",
                analysis["total_conditionals"]
            )

            col6.metric(
                "Loops",
                analysis["total_loops"]
            )

            col7.metric(
                "Exception Handlers",
                analysis["total_exception_handlers"]
            )

            col8.metric(
                "Total Complexity",
                analysis["total_complexity"]
            )

            st.divider()

            st.subheader("Function and Method Analysis")

            function_rows = []

            for function in analysis["functions"]:

                complexity = function["complexity"]

                if complexity <= 5:
                    risk = "Low"

                elif complexity <= 10:
                    risk = "Moderate"

                elif complexity <= 20:
                    risk = "High"

                else:
                    risk = "Very High"

                function_rows.append({
                    "Name": function["qualified_name"],
                    "Type": function["type"],
                    "Parameters": ", ".join(
                        function["parameters"]
                    ),
                    "Line": function["line"],
                    "Complexity": complexity,
                    "Classification": risk
                })

            if function_rows:

                st.dataframe(
                    function_rows,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No functions found.")

            st.subheader("Detected Classes")

            if analysis["classes"]:

                for class_info in analysis["classes"]:

                    with st.expander(class_info["name"]):

                        st.write(
                            "Line:",
                            class_info["line"]
                        )

                        st.write(
                            "Methods:",
                            ", ".join(class_info["methods"])
                        )

            else:

                st.info("No classes detected.")

            st.subheader("Imported Libraries")

            if analysis["imports"]:

                for library in analysis["imports"]:

                    st.code(library)

            else:

                st.info("No imported libraries.")

            with st.expander("View Raw Analysis Data"):

                st.json(analysis)


elif page == "AI Test Generation":

    st.title("AI Test Generation")

    st.write(
        "Automatically generate pytest unit tests "
        "using a local artificial intelligence model."
    )

    source_code = st.session_state.get("source_code")

    filename = st.session_state.get("source_filename")

    analysis = st.session_state.get("analysis")

    if source_code is None or analysis is None:

        st.warning(
            "Analyze a Python source file before "
            "generating test cases."
        )

        st.info(
            "Navigate to Source Code Analysis "
            "using the sidebar."
        )

    else:

        st.subheader("Selected Source Code")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Functions",
            analysis["total_functions"]
        )

        col2.metric(
            "Classes",
            analysis["total_classes"]
        )

        col3.metric(
            "Complexity",
            analysis["total_complexity"]
        )

        st.write("Source file:", filename)

        with st.expander("View source code"):

            st.code(source_code, language="python")

        st.divider()

        st.subheader("Generation Settings")

        st.write("AI Model:", DEFAULT_MODEL)

        test_count = st.slider(
            "Number of requested test cases",
            min_value=1,
            max_value=MAX_GENERATED_TESTS,
            value=6
        )

        st.caption(
            "The actual number of generated test cases "
            "may differ from the requested number."
        )

        if st.button(
            "Generate Test Cases",
            type="primary"
        ):

            st.session_state.pop(
                "generated_tests", None
            )

            st.session_state.pop(
                "approved_tests", None
            )

            st.session_state.pop(
                "generated_test_editor", None
            )

            st.session_state.pop(
                "test_execution_result", None
            )

            try:

                generator = TestGenerator()

                with st.spinner(
                    "Generating AI-assisted unit tests..."
                ):

                    result = generator.generate_tests(
                        source_code,
                        test_count
                    )

                result["source_code"] = source_code

                result["source_filename"] = filename

                st.session_state["generated_tests"] = (
                    result
                )

                st.session_state["generated_test_editor"] = (
                    result["test_code"]
                )

                st.success(
                    "Test generation completed successfully."
                )

            except (
                AIClientError,
                TestGenerationError,
                ValueError
            ) as error:

                st.error(str(error))

        result = st.session_state.get("generated_tests")

        if (
            result is not None
            and result["source_code"] == source_code
            and result["source_filename"] == filename
        ):

            st.divider()

            st.subheader("Generation Results")
            if result.get("original_count", 0) > result["requested_count"]:

                st.info(
                    f"The AI originally generated "
                    f"{result['original_count']} tests. "
                    f"The output was limited to "
                    f"{result['requested_count']} tests."
                )

            col1, col2 = st.columns(2)

            col1.metric(
                "Requested Tests",
                result["requested_count"]
            )

            col2.metric(
                "Generated Tests",
                result["generated_count"]
            )

            st.subheader("Generated Test Functions")

            for name in result["test_names"]:

                st.write(f"- {name}")

            st.subheader("Generated Python Tests")

            if "generated_test_editor" not in st.session_state:

                st.session_state["generated_test_editor"] = (
                    result["test_code"]
                )

            edited_code = st.text_area(
                "Review or edit the generated code",
                key="generated_test_editor",
                height=450,
                on_change=save_generated_test_edits
            )

            st.warning(
                "AI-generated code may contain errors "
                "or unsafe instructions. Review every "
                "test before execution."
            )

            try:

                validation = validate_test_code(
                    edited_code
                )

                st.success(
                    f"Syntax and structure valid. "
                    f"{validation['test_count']} "
                    f"test functions detected."
                )

                st.download_button(
                    label="Download Test File",
                    data=edited_code,
                    file_name="test_generated.py",
                    mime="text/x-python"
                )

                st.divider()

                st.subheader("Test Approval")

                st.warning(
                    "Review every generated test before approving. "
                    "Python code executes with your user permissions. "
                    "Syntax validation does not guarantee safety."
                )

                if st.button(
                    "Approve Reviewed Tests",
                    type="primary"
                ):

                    st.session_state["approved_tests"] = {
                        "source_code": source_code,
                        "test_code": edited_code,
                        "filename": filename
                    }

                    st.session_state.pop(
                        "test_execution_result", None
                    )

                approved = st.session_state.get(
                    "approved_tests"
                )

                if (
                    approved is not None
                    and approved["source_code"] == source_code
                    and approved["filename"] == filename
                    and approved["test_code"] == edited_code
                ):

                    st.success(
                        "Tests approved. Navigate to Test Execution."
                    )

            except TestGenerationError as error:

                st.error(str(error))


elif page == "Test Execution":

    st.title("Test Execution")

    st.write(
        "Execute reviewed unit tests and analyze "
        "software testing results."
    )

    approved = st.session_state.get(
        "approved_tests"
    )

    if (
        approved is None
        or approved["source_code"] !=
        st.session_state.get("source_code")
        or approved["filename"] !=
        st.session_state.get("source_filename")
    ):

        st.warning(
            "No approved test cases are available."
        )

        st.info(
            "Generate, review and approve tests "
            "before executing them."
        )

    else:

        st.subheader("Execution Configuration")

        st.write(
            "Source file:",
            approved["filename"]
        )

        try:

            validation = validate_test_code(
                approved["test_code"]
            )

        except TestGenerationError as error:

            st.session_state.pop("approved_tests", None)
            st.session_state.pop("test_execution_result", None)
            st.error(str(error))
            st.stop()

        st.write(
            "Approved test functions:",
            validation["test_count"]
        )

        with st.expander("View approved test code"):

            st.code(
                approved["test_code"],
                language="python"
            )

        st.warning(
            "Only trusted local example programs "
            "and manually reviewed tests should be executed. "
            "This is not a security sandbox."
        )

        if st.button(
            "Run Automated Tests",
            type="primary"
        ):

            st.session_state.pop(
                "test_execution_result", None
            )

            try:

                runner = TestRunner()

                with st.spinner(
                    "Executing automated tests..."
                ):

                    result = runner.run_tests(
                        approved["source_code"],
                        approved["test_code"],
                        approved["filename"],
                        reviewed=True
                    )

                result["approval"] = dict(approved)

                st.session_state[
                    "test_execution_result"
                ] = result

            except (
                TestExecutionError,
                TestGenerationError,
                OSError
            ) as error:

                st.error(str(error))

        result = st.session_state.get(
            "test_execution_result"
        )

        if (
            result is not None
            and result.get("approval") == approved
        ):

            st.divider()

            st.subheader("Execution Results")

            if result["exit_code"] == 0:

                st.success(
                    "Test execution completed successfully."
                )

            elif result["exit_code"] == 1:

                st.warning(
                    "Test execution completed "
                    "with failures."
                )

            else:

                st.error(
                    f"Pytest exited with code "
                    f"{result['exit_code']}."
                )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Tests",
                result["total"]
            )

            col2.metric(
                "Passed",
                result["passed"]
            )

            col3.metric(
                "Failed",
                result["failed"]
            )

            col4.metric(
                "Skipped",
                result["skipped"]
            )

            col5, col6, col7 = st.columns(3)

            col5.metric(
                "Pass Rate",
                f"{result['pass_rate']}%"
            )

            col6.metric(
                "Execution Time",
                f"{result['execution_time']}s"
            )

            col7.metric(
                "Errors",
                result["errors"]
            )

            st.progress(
                result["pass_rate"] / 100
            )
            
            st.divider()

            st.subheader("Code Coverage Analysis")

            coverage = result.get(
                "coverage_details"
            )

            if coverage is not None:

                percentage = coverage[
                    "coverage_percentage"
                ]

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Code Coverage",
                    f"{percentage}%"
                )

                col2.metric(
                    "Total Statements",
                    coverage["total_statements"]
                )

                col3.metric(
                    "Covered Statements",
                    coverage["covered_statements"]
                )

                col4.metric(
                    "Missing Statements",
                    coverage["missing_statements"]
                )

                st.progress(
                    percentage / 100
                )

                classification = coverage[
                    "classification"
                ]

                if classification == "Excellent":

                    st.success(
                        "Excellent statement coverage."
                    )

                elif classification == "Good":

                    st.success(
                        "Good statement coverage."
                    )

                elif classification == "Moderate":

                    st.warning(
                        "Moderate coverage. "
                        "Additional tests are recommended."
                    )

                else:

                    st.warning(
                        "Low coverage. Significant "
                        "portions of the program "
                        "remain untested."
                    )

                st.subheader("Untested Source Code")

                missing_lines = coverage[
                    "missing_lines"
                ]

                if missing_lines:

                    st.write(
                        "Missing line numbers:",
                        ", ".join(
                            str(line)
                            for line in missing_lines
                        )
                    )

                    source_lines = approved[
                        "source_code"
                    ].splitlines()

                    uncovered_rows = []

                    for line_number in missing_lines:

                        if 1 <= line_number <= len(
                            source_lines
                        ):

                            uncovered_rows.append({
                                "Line": line_number,
                                "Source Code": source_lines[
                                    line_number - 1
                                ].strip()
                            })

                    st.dataframe(
                        uncovered_rows,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.success(
                        "No uncovered executable "
                        "statements detected."
                    )

                with st.expander(
                    "View Raw Coverage Data"
                ):

                    st.json(coverage)

            else:

                st.warning(
                    result.get("coverage_error")
                    or "Coverage data is unavailable."
                )

            st.divider()

            st.subheader("Individual Test Results")

            rows = []

            for test in result["tests"]:

                rows.append({
                    "Test": test.get("nodeid", ""),
                    "Outcome": test.get(
                        "outcome", "unknown"
                    ).upper()
                })

            if rows:

                st.dataframe(
                    rows,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No individual test results.")

            st.subheader("Pytest Terminal Output")

            st.code(
                result["stdout"],
                language="text"
            )

            if result["stderr"]:

                with st.expander("Error Output"):

                    st.code(result["stderr"])

            with st.expander("Raw JSON Report"):

                st.json(result["raw_report"])
                
            st.divider()

            st.subheader("AI-Assisted Failure Analysis")

            failures = extract_failures(result)

            if not failures:

                st.info(
                    "No individual failed tests "
                    "are available for analysis."
                )

            else:

                st.warning(
                    f"{len(failures)} failed test "
                    f"case(s) detected."
                )

                for failure in failures:

                    with st.expander(
                        failure["test_name"]
                    ):

                        st.write(
                            "Outcome:",
                            failure["outcome"]
                        )

                        for stage in failure["stages"]:

                            st.write(
                                "Stage:",
                                stage["stage"]
                            )

                            st.code(
                                stage["message"],
                                language="text"
                            )

                if st.button(
                    "Analyze Failures with AI",
                    type="primary"
                ):

                    result.pop(
                        "failure_analysis", None
                    )
                    
                    result.pop(
                        "report_bundle", None
                    )

                    try:

                        analyzer = FailureAnalyzer()

                        with st.spinner(
                            "Investigating software "
                            "test failures..."
                        ):

                            failure_analysis = (
                                analyzer.analyze_failures(
                                    approved["source_code"],
                                    approved["test_code"],
                                    result
                                )
                            )

                        result["failure_analysis"] = (
                            failure_analysis
                        )

                    except (
                        FailureAnalysisError,
                        AIClientError
                    ) as error:

                        st.error(str(error))

                failure_analysis = result.get(
                    "failure_analysis"
                )

                if failure_analysis is not None:

                    st.success(
                        "AI failure analysis completed."
                    )

                    st.caption(
                        f"Model: "
                        f"{failure_analysis['model']}"
                    )

                    st.markdown(
                        failure_analysis["analysis"]
                    )

                    st.warning(
                        "AI-generated diagnoses and "
                        "corrections require human verification. "
                        "No source code has been modified."
                    )

                    st.download_button(
                        label="Download Failure Analysis",
                        data=failure_analysis["analysis"],
                        file_name="failure_analysis.md",
                        mime="text/markdown"
                    )


elif page == "Reports":

    st.title("Testing Reports")

    st.write(
        "Generate and export detailed software "
        "testing reports."
    )

    execution = st.session_state.get(
        "test_execution_result"
    )

    analysis = st.session_state.get(
        "analysis"
    )

    approved = st.session_state.get(
        "approved_tests"
    )

    if (
        execution is None
        or approved is None
        or execution.get("approval") != approved
        or approved["source_code"] !=
        st.session_state.get("source_code")
        or approved["filename"] !=
        st.session_state.get("source_filename")
    ):

        st.warning(
            "No completed test execution is "
            "available for reporting."
        )

        st.info(
            "Generate, approve and execute tests "
            "before creating a report."
        )

    else:

        st.subheader("Report Configuration")

        st.write(
            "Source file:",
            execution["filename"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Tests Executed",
            execution["total"]
        )

        col2.metric(
            "Pass Rate",
            f"{execution['pass_rate']}%"
        )

        coverage = execution.get("coverage")

        col3.metric(
            "Code Coverage",
            f"{coverage}%"
            if coverage is not None
            else "N/A"
        )

        st.divider()

        st.subheader("Available Report Formats")

        st.markdown(
            "- **Markdown:** Human-readable report\n"
            "- **JSON:** Structured testing data"
        )

        if st.button(
            "Generate Testing Report",
            type="primary"
        ):

            execution.pop(
                "report_bundle", None
            )

            try:

                generator = ReportGenerator()

                bundle = generator.generate_report(
                    execution,
                    analysis
                )

                execution["report_bundle"] = bundle

                st.success(
                    "Testing report generated successfully."
                )

            except ReportGenerationError as error:

                st.error(str(error))

        bundle = execution.get(
            "report_bundle"
        )

        if bundle is not None:

            st.divider()

            st.subheader("Report Preview")

            st.caption(
                f"Report ID: {bundle['report_id']}"
            )

            st.caption(
                "Generated: "
                + bundle["data"]["generated_at"]
            )

            with st.expander(
                "View Markdown Report",
                expanded=True
            ):

                st.code(
                    bundle["markdown"],
                    language="markdown"
                )

            with st.expander(
                "View JSON Report"
            ):

                st.json(bundle["data"])

            st.warning(
                "Reports may contain source analysis, "
                "test details and terminal output. "
                "Review them before sharing."
            )

            st.subheader("Export Reports")

            col1, col2 = st.columns(2)

            col1.download_button(
                label="Download Markdown Report",
                data=bundle["markdown"],
                file_name=(
                    f"aerotest_report_"
                    f"{bundle['report_id']}.md"
                ),
                mime="text/markdown"
            )

            col2.download_button(
                label="Download JSON Report",
                data=bundle["json"],
                file_name=(
                    f"aerotest_report_"
                    f"{bundle['report_id']}.json"
                ),
                mime="application/json"
            )

            st.divider()

            if st.button(
                "Save Reports to Project"
            ):

                try:

                    paths = ReportGenerator().save_report(
                        bundle
                    )

                    st.success(
                        "Reports saved to project."
                    )

                    st.write(
                        "Markdown:",
                        paths["markdown_path"]
                    )

                    st.write(
                        "JSON:",
                        paths["json_path"]
                    )

                except (
                    ReportGenerationError,
                    OSError
                ) as error:

                    st.error(str(error))