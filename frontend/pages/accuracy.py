import json
import os
import subprocess
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import altair as alt
from backend.app.services.rag.human_review import summarize_reviews

LABELS = {
    "Testing results and evidence": ("परीक्षण परिणाम और प्रमाण", "ಪರೀಕ್ಷಾ ಫಲಿತಾಂಶಗಳು ಮತ್ತು ಸಾಕ್ಷ್ಯ"),
    "Test language": ("परीक्षण की भाषा", "ಪರೀಕ್ಷೆಯ ಭಾಷೆ"),
    "All languages": ("सभी भाषाएं", "ಎಲ್ಲಾ ಭಾಷೆಗಳು"),
    "English": ("अंग्रेज़ी", "ಇಂಗ್ಲಿಷ್"), "Hindi": ("हिंदी", "ಹಿಂದಿ"), "Kannada": ("कन्नड़", "ಕನ್ನಡ"),
    "Document reading tests": ("दस्तावेज़ पढ़ने के परीक्षण", "ದಾಖಲೆ ಓದುವ ಪರೀಕ್ಷೆಗಳು"),
    "Synthetic OCR checks": ("नमूना OCR परीक्षण", "ಮಾದರಿ OCR ಪರೀಕ್ಷೆಗಳು"),
    "Legal-source retrieval tests": ("कानूनी स्रोत खोज परीक्षण", "ಕಾನೂನು ಮೂಲ ಹುಡುಕಾಟ ಪರೀಕ್ಷೆಗಳು"),
    "Human review": ("मानव समीक्षा", "ಮಾನವ ವಿಮರ್ಶೆ"),
    "Expected passage in top 3": ("पहले 3 में अपेक्षित अंश", "ಮೊದಲ 3ರಲ್ಲಿ ನಿರೀಕ್ಷಿತ ಭಾಗ"),
    "Expected passage ranked first": ("पहले स्थान पर अपेक्षित अंश", "ಮೊದಲ ಸ್ಥಾನದಲ್ಲಿ ನಿರೀಕ್ಷಿತ ಭಾಗ"),
    "See the evidence behind a result": ("परिणाम का प्रमाण देखें", "ಫಲಿತಾಂಶದ ಸಾಕ್ಷ್ಯ ನೋಡಿ"),
    "Choose a test question": ("परीक्षण प्रश्न चुनें", "ಪರೀಕ್ಷಾ ಪ್ರಶ್ನೆಯನ್ನು ಆರಿಸಿ"),
    "Summarize your human review labels": ("मानव समीक्षा का सारांश", "ಮಾನವ ವಿಮರ್ಶೆಯ ಸಾರಾಂಶ"),
    "Reviewer labels (JSONL)": ("समीक्षक के लेबल (JSONL)", "ವಿಮರ್ಶಕರ ಲೇಬಲ್‌ಗಳು (JSONL)"),
    "Download retrieval test evidence (JSON)": ("खोज परीक्षण का प्रमाण डाउनलोड करें (JSON)", "ಹುಡುಕಾಟ ಪರೀಕ್ಷೆಯ ಸಾಕ್ಷ್ಯ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ (JSON)"),
    "Rank distribution": ("रैंक का वितरण", "ಶ್ರೇಣಿಯ ಹಂಚಿಕೆ"),
}


def tr(text):
    language = st.session_state.get("app_language", "English")
    pair = LABELS.get(text)
    return pair[0 if language == "Hindi" else 1] if pair and language in {"Hindi", "Kannada"} else text


def show_accuracy():
    st.title(tr("Testing results and evidence"))
    st.caption("Explore the development tests and inspect the evidence behind each result.")
    test_language = st.selectbox(tr("Test language"), ["All languages", "English", "Hindi", "Kannada"], format_func=tr, key="test_results_language")
    language_code = {"English": "en", "Hindi": "hi", "Kannada": "kn"}.get(test_language)
    ocr_code = {"English": "eng", "Hindi": "hin", "Kannada": "kan"}.get(test_language)
    selected_issue = st.session_state.get("issue_type")
    domain = {"Consumer": "consumer", "Homebuyer / builder": "housing", "Tenant / rental": "tenancy"}.get(selected_issue)
    st.warning("These are development results, not overall answer accuracy. The small questions were constructed around the starter corpus and are not independent. Legal correctness, citation support, translation and speech accuracy have not been established by this test.")
    retrieval_tab, document_tab, review_tab = st.tabs(
        [tr("Legal-source retrieval tests"), tr("Document reading tests"), tr("Human review")],
        key="testing_sections", on_change="rerun",
    )
    if retrieval_tab.open:
        with retrieval_tab:
            show_retrieval_tests(domain, selected_issue, language_code)
    if document_tab.open:
        with document_tab:
            show_document_tests(ocr_code)
    if review_tab.open:
        with review_tab:
            show_human_review()


def show_human_review():
    st.subheader(tr("Summarize your human review labels"))
    st.caption("Upload anonymized JSONL with id, reviewer, language, claim_supported and meaning_preserved. The two labels must be true, false or null. Labels are not validated as independent or legally correct.")
    review_file = st.file_uploader(tr("Reviewer labels (JSONL)"), type=["jsonl"], key="review_labels")
    if review_file:
        try:
            if review_file.size > 1024 * 1024:
                raise ValueError("The file must be no larger than 1 MB.")
            summary = summarize_reviews(review_file.getvalue().decode("utf-8-sig"))
            st.write(f"{summary['records']} review records")
            for label, field in (("Claims marked supported", "claim_supported"), ("Meanings marked preserved", "meaning_preserved")):
                values = summary[field]
                if values["assessed"]:
                    st.metric(label, f"{values['positive'] / values['assessed']:.0%}",
                              f"{values['positive']} of {values['assessed']} assessed")
                else:
                    st.info(f"{label}: no assessments supplied.")
            review_rows = [{"Measure": label, "Percent": 100 * summary[field]["positive"] / summary[field]["assessed"],
                            "Evidence": f"{summary[field]['positive']} of {summary[field]['assessed']} assessments"}
                           for label, field in (("Claim support", "claim_supported"), ("Meaning preserved", "meaning_preserved"))
                           if summary[field]["assessed"]]
            if review_rows:
                chart = alt.Chart(pd.DataFrame(review_rows)).mark_bar().encode(
                    x=alt.X("Percent:Q", scale=alt.Scale(domain=[0, 100]), title="Positive assessments (%)"),
                    y=alt.Y("Measure:N", title=None), tooltip=["Measure", "Percent", "Evidence"])
                st.altair_chart(chart, alt="Positive human review assessments by measure")
                st.caption("Each reviewer label is counted separately; labels are not independently verified.")
            st.caption("Calculated from your labels in this session only. This is not a certification of the system or reviewer qualifications.")
        except (UnicodeDecodeError, ValueError) as exc:
            st.error(f"Could not read reviewer labels: {exc}")


def show_retrieval_tests(domain, selected_issue, language_code):
    st.caption(f"Issue: {selected_issue}." if domain else "Showing all issue types; choose a category above to filter retrieval results.")
    report = Path(__file__).resolve().parents[2] / "data/processed/demo_retrieval_evaluation.json"
    if st.button("Run retrieval tests now", key="run_retrieval_tests", help="Runs the saved benchmark questions against the current local source index."):
        root = Path(__file__).resolve().parents[2]
        env = os.environ.copy()
        env["HF_HUB_OFFLINE"] = "1"
        try:
            with st.spinner("Running retrieval tests on the current index. This can take a few minutes."):
                run = subprocess.run([sys.executable, str(root / "scripts/evaluate_retrieval.py")],
                                     cwd=root, env=env, capture_output=True, text=True,
                                     encoding="utf-8", errors="replace", timeout=300, check=False)
            if run.returncode:
                st.error("The test did not finish. The previous report has been kept.")
            else:
                st.success("The benchmark finished. Results below are from the new run.")
        except (OSError, subprocess.TimeoutExpired):
            st.error("The test could not finish. Check that the model is cached and the index is available. The previous report has been kept.")
    if not report.exists():
        st.info("No retrieval test has been run yet. Run scripts/evaluate_retrieval.py after indexing the demo corpus.")
        return
    try:
        result = json.loads(report.read_text(encoding="utf-8"))
        total, hits = result["sample_size"], result["hits"]
        if total <= 0 or not 0 <= hits <= total:
            raise ValueError("invalid counts")
    except (OSError, KeyError, ValueError, TypeError):
        st.warning("The retrieval report could not be read. Run the evaluation again.")
        return
    cases = result.get("cases", [])
    if domain:
        cases = [case for case in cases if case.get("domain") == domain]
    if language_code:
        cases = [case for case in cases if case.get("language") == language_code]
    st.subheader(f"{tr('Legal-source retrieval tests')} · {selected_issue or 'All issues'}")
    st.caption("These counts and graphs change with the issue type and test-language filters. Each question has one expected passage. These results do not score the generated answer.")
    if not cases:
        st.info("No recorded test questions for this selection. Run the retrieval evaluation with test cases for this issue.")
        return
    total = len(cases)
    hits = sum(bool(case.get("hit")) for case in cases)
    top1 = sum(bool(case.get("top1_hit")) for case in cases)
    first, top_three, sample = st.columns(3)
    first.metric(tr("Expected passage ranked first"), f"{top1} / {total}", border=True)
    first.caption(f"{top1} of {total} questions")
    top_three.metric(tr("Expected passage in top 3"), f"{hits} / {total}", border=True)
    top_three.caption(f"{hits} of {total} questions")
    sample.metric("Questions tested", str(total), border=True)
    sample.caption("Current filters")
    st.info("These are counts from a small, non-independent retrieval test. They do not measure Kannada language accuracy or the correctness of generated answers.")
    st.caption(f"Last completed benchmark: {result.get('measured_at', 'unknown')} · model: {result.get('model', 'unknown')}. Filter changes use that saved run; the button runs the benchmark again.")
    groups = []
    for language in sorted({case.get("language", "unknown") for case in cases}):
        selected = [case for case in cases if case.get("language", "unknown") == language]
        for field, label in (("top1_hit", "Ranked first"), ("hit", "In top 3")):
            count = sum(bool(case.get(field)) for case in selected)
            groups.append({"Language": language.upper(), "Result": label, "Percent": 100 * count / len(selected),
                           "Evidence": f"{count} of {len(selected)} questions"})
    ranks = []
    for case in cases:
        returned = case.get("retrieved", [])
        expected = case.get("expected")
        rank = returned.index(expected) + 1 if expected in returned else 0
        ranks.append({"Rank": str(rank) if rank else "Missing", "Questions": 1})
    rank_counts = pd.DataFrame(ranks).groupby("Rank", as_index=False)["Questions"].sum()
    language_chart, rank_chart = st.columns(2)
    with language_chart:
        st.markdown("**Results by language**")
        chart = alt.Chart(pd.DataFrame(groups)).mark_point(filled=True, size=120).encode(
            x=alt.X("Percent:Q", scale=alt.Scale(domain=[0, 100]), title="Questions (%)"),
            y=alt.Y("Language:N", title=None), yOffset="Result:N", color="Result:N",
            tooltip=["Language", "Result", "Percent", "Evidence"]).properties(height=200)
        st.altair_chart(chart, alt="Retrieval benchmark results by language")
    with rank_chart:
        st.markdown(f"**{tr('Rank distribution')}**")
        chart = alt.Chart(rank_counts).mark_bar().encode(
            x=alt.X("Rank:N", sort=["1", "2", "3", "Missing"], title="Expected passage rank"),
            y=alt.Y("Questions:Q", title="Questions", axis=alt.Axis(format="d")),
            tooltip=["Rank", "Questions"]).properties(height=200)
        st.altair_chart(chart, alt="Number of questions by the rank of the expected passage")
    with st.expander("More test details"):
        st.write("Each test compares the expected passage ID with the ranked results. A top-three hit means the expected ID appeared in positions 1, 2 or 3.")
        st.dataframe(rank_counts, hide_index=True, alt="Question counts for each passage rank")
        assessed = [case for case in cases if "accepted_top1" in case]
        if assessed:
            accepted_hits = sum(bool(case["accepted_top1"]) for case in assessed)
            st.metric("First result matches a manually listed passage", f"{accepted_hits / len(assessed):.0%}")
            st.caption(f"{accepted_hits} of {len(assessed)} questions. The alternative for section 4 was added after inspecting an earlier result. This post-hoc measure is not independent and does not establish answer accuracy. Exact-ID results above remain unchanged.")
        st.markdown("**Expected passage found as more results are considered**")
        st.caption("This compares the first 1, 2 and 3 results in the same test run. It does not show change over time.")
        recall_rows = []
        for k in (1, 2, 3):
            found = sum(case.get("expected") in case.get("retrieved", [])[:k] for case in cases)
            recall_rows.append({"Results considered": k, "Found": found, "Questions": total, "Percent": 100 * found / total})
        line_chart = alt.Chart(pd.DataFrame(recall_rows)).mark_line(point=True).encode(
            x=alt.X("Results considered:Q", scale=alt.Scale(domain=[1, 3]), axis=alt.Axis(values=[1, 2, 3])),
            y=alt.Y("Percent:Q", scale=alt.Scale(domain=[0, 100]), title="Questions with expected passage (%)"),
            tooltip=["Results considered", "Found", "Questions", alt.Tooltip("Percent:Q", format=".1f")])
        st.altair_chart(line_chart, alt="Percentage of test questions finding their expected passage within the first one, two and three results")
        summary = []
        for dimension, label in (("language", "Language"), ("domain", "Issue")):
            for name in sorted({c.get(dimension, "unknown") for c in cases}):
                group = [c for c in cases if c.get(dimension, "unknown") == name]
                summary.append({"Group": label, "Name": name.upper() if dimension == "language" else name.title(),
                                "Questions": len(group), "Ranked first": sum(bool(c.get("top1_hit")) for c in group),
                                "In top 3": sum(bool(c.get("hit")) for c in group)})
        st.dataframe(pd.DataFrame(summary), hide_index=True, alt="Retrieval hits and question counts by language and issue")
        st.caption("Re-run this development check after changing the index or model. It does not establish whether generated claims are supported, current or correct.")
    st.caption("Housing and tenancy each have at most three starter passages. A top-three hit is especially easy in those categories. A different passage from the same section can also be relevant.")
    seed_dir = Path(__file__).resolve().parents[2] / "data/seed"
    sources = {}
    for filename in ("official_consumer_demo_corpus.jsonl", "official_housing_tenancy_demo.jsonl", "statutory_excerpts.jsonl"):
        try:
            for line in (seed_dir / filename).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    record = json.loads(line)
                    sources[record["id"]] = record
        except (OSError, ValueError, KeyError, TypeError):
            continue
    with st.expander(tr("See the evidence behind a result")):
        st.caption("Linked records are the current seed files. Check the run date above and re-run the test if the index or files changed.")
        if cases:
            default_case = next((i for i, case in enumerate(cases) if not case.get("top1_hit")), 0)
            choice = st.selectbox(tr("Choose a test question"), range(len(cases)), index=default_case,
                                  format_func=lambda i: f"{cases[i]['id']} — {cases[i].get('query', 'Question unavailable')}",
                                  key=f"retrieval_case_{domain or 'all'}")
            case = cases[choice]
            st.write(f"Language: {case.get('language', 'unknown')} · Issue: {case.get('domain', 'unknown')}")
            st.write(f"Question: {case.get('query', 'Not recorded in this run')}")
            st.write(f"Expected passage: {case.get('expected', 'unknown')}")
            if len(case.get("accepted_ids", [])) > 1:
                st.caption("Listed alternatives: " + ", ".join(case["accepted_ids"][1:]) + ". Both passages refer to section 4, but differ in wording and coverage.")
            ranked = case.get("retrieved", [])
            position = ranked.index(case["expected"]) + 1 if case.get("expected") in ranked else None
            st.write(f"Result: found at rank {position} of {len(ranked)}" if position else f"Result: not found in {len(ranked)} returned passages")
            if position and position > 1:
                st.warning("The expected passage was retrieved, but another passage ranked ahead of it. Review both sources below.")
            elif position == 1:
                st.success("The expected passage was the first result for this test question.")
            else:
                st.error("The expected passage was missing from the returned results.")
            for rank, identifier in enumerate(ranked, 1):
                record = sources.get(identifier)
                st.write(f"Rank {rank}: {record.get('source_title', identifier) if record else identifier}")
                st.caption(f"Passage ID: {identifier}")
                if record:
                    st.text(record.get("text", ""))
                    st.link_button(f"Open source for rank {rank}", record["source_url"], key=f"rank_source_{case['id']}_{rank}")
                else:
                    st.caption("This passage is not in the current seed files. The ID remains in the test report.")
            expected = sources.get(case.get("expected"))
            if expected:
                st.write(f"Expected indexed text: {expected.get('text', '')}")
                st.link_button("Open official source", expected["source_url"], key=f"test_source_{case['id']}")
    st.download_button(tr("Download retrieval test evidence (JSON)"), report.read_bytes(),
                       file_name="retrieval-test-evidence.json", mime="application/json", key="download_retrieval_evidence")
    st.caption("The downloaded file contains all issue types from the original test run.")


def show_document_tests(ocr_code):
    ocr_path = Path(__file__).resolve().parents[2] / "data/processed/ocr_checks.json"
    if ocr_path.exists():
        try:
            ocr_cases = json.loads(ocr_path.read_text(encoding="utf-8"))
            if ocr_code:
                ocr_cases = [case for case in ocr_cases if case.get("language") == ocr_code]
            st.subheader("Document reading tests · shared across all issue types")
            st.caption(f"{len(ocr_cases)} synthetic receipts shown. These are generated examples with repeated templates, not independent real-world documents. Issue type does not affect these OCR tests.")
            st.caption("OCR modes: English for English samples, English + Hindi for Hindi samples, Kannada for Kannada samples. Review every extracted value.")
            if not ocr_cases:
                st.info("No document-reading samples match this language.")
            ocr_rows = []
            for language in ("eng", "hin", "kan"):
                group = [item for item in ocr_cases if item["language"] == language]
                for field, label in (("date_exact", "Dates"), ("amount_exact", "Amounts")):
                    if group:
                        correct = sum(item[field] for item in group)
                        ocr_rows.append({"Language": language.upper(), "Field": label,
                                         "Correct": correct, "Samples": len(group),
                                         "Percent": 100 * correct / len(group),
                                         "Result": f"{correct}/{len(group)}"})
            if ocr_rows:
                base = alt.Chart(pd.DataFrame(ocr_rows)).encode(
                    x=alt.X("Language:N", title="Language"),
                    y=alt.Y("Field:N", title=None, axis=alt.Axis(labelAngle=0, labelFontSize=14)),
                    tooltip=["Language", "Field", "Correct", "Samples"])
                chart = (base.mark_rect(stroke="white", strokeWidth=2).encode(
                    color=alt.Color("Percent:Q", scale=alt.Scale(domain=[0, 100], range=["#f7d6ce", "#ccecdf"]), title="Exact matches (%)"))
                    + base.mark_text(color="#132333", fontSize=19, fontWeight="bold").encode(text="Result:N")).properties(height=200)
                st.altair_chart(chart, alt="Exact date and amount matches on synthetic receipts by language")
                st.dataframe(pd.DataFrame(ocr_rows), hide_index=True, alt="Exact OCR matches and number of samples by language")
            with st.expander(tr("Synthetic OCR checks")):
                st.caption("Compare each generated receipt with what OCR read. These samples share a simple template.")
                if ocr_cases:
                    sample = st.selectbox("Select an OCR sample", range(len(ocr_cases)),
                                          format_func=lambda i: f"{ocr_cases[i].get('id', i)} · {ocr_cases[i]['language'].upper()} · {ocr_cases[i]['dpi']} DPI",
                                          key=f"ocr_sample_{ocr_code or 'all'}")
                    item = ocr_cases[sample]
                    st.text(f"Expected: {item['reference']}\nRead: {item['actual']}")
                    st.write(f"Date exact: {'yes' if item['date_exact'] else 'no'} · Amount exact: {'yes' if item['amount_exact'] else 'no'} · Character edits: {item['edits']} / {item['characters']}")
            comparison_path = ocr_path.parent / "ocr_hindi_comparison.json"
            if comparison_path.exists() and (not ocr_code or ocr_code == "hin"):
                comparison = json.loads(comparison_path.read_text(encoding="utf-8"))
                st.caption(f"Hindi configuration comparison on the same {len(comparison)} synthetic samples. Hindi only: {sum(x['baseline_date'] for x in comparison)} dates and {sum(x['baseline_amount'] for x in comparison)} amounts exact. English + Hindi: {sum(x['mixed_date'] for x in comparison)} dates and {sum(x['mixed_amount'] for x in comparison)} amounts exact. This is a development comparison, not an independent validation.")
        except (OSError, ValueError, KeyError, TypeError):
            st.warning("The OCR evaluation report could not be read.")
    else:
        st.info("No document-reading test report is available yet.")
