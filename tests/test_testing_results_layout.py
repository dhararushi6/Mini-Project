import json

from streamlit.testing.v1 import AppTest

import frontend.pages.accuracy as accuracy


def section_page(section):
    page = AppTest.from_string("from frontend.pages.accuracy import show_accuracy\nshow_accuracy()", default_timeout=20)
    page.session_state["testing_sections"] = section
    return page.run()


def test_retrieval_summary_uses_selected_issue_and_language():
    page = AppTest.from_string("from frontend.pages.accuracy import show_accuracy\nshow_accuracy()", default_timeout=20)
    page.session_state["issue_type"] = "Consumer"
    page.session_state["test_results_language"] = "Hindi"
    page.run()
    assert not page.exception
    assert [tab.label for tab in page.tabs] == ["Legal-source retrieval tests", "Document reading tests", "Human review"]
    assert int(next(metric.value for metric in page.metric if metric.label == "Questions tested")) > 0
    assert any("not overall answer accuracy" in warning.value for warning in page.warning)


def test_document_and_review_tabs_work_without_a_retrieval_report(tmp_path, monkeypatch):
    fake_root = tmp_path / "project"
    fake_file = fake_root / "frontend" / "pages" / "accuracy.py"
    data = fake_root / "data" / "processed"
    data.mkdir(parents=True)
    (data / "ocr_checks.json").write_text(json.dumps([
        {"id": "one", "language": "eng", "dpi": 300, "date_exact": True, "amount_exact": False,
         "reference": "a", "actual": "b", "edits": 1, "characters": 1},
    ]), encoding="utf-8")
    monkeypatch.setattr(accuracy, "__file__", str(fake_file))
    documents = section_page("Document reading tests")
    assert not documents.exception
    assert any("1 synthetic receipts" in caption.value for caption in documents.caption)
    human = section_page("Human review")
    assert not human.exception
    assert len(human.file_uploader) == 1
