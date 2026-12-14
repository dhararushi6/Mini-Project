"""Prepend a measured implementation update to the original design document."""
import json
import sys
from pathlib import Path
import pymupdf as pdf

report = json.loads(Path("data/processed/demo_retrieval_evaluation.json").read_text())
doc = pdf.open(sys.argv[1])
p = doc.new_page(pno=0, width=595, height=842)
ink = (.07, .16, .24)
accent = (.02, .39, .37)


def heading(y, text, size=15):
    p.insert_text((45, y), text, fontname="hebo", fontsize=size, color=ink)


def paragraph(y, text):
    assert p.insert_textbox((45, y, 550, y+85), text, fontsize=11, lineheight=1.33, color=ink) >= 0


heading(49, "NYAYASETU     /     IMPLEMENTATION REVIEW                                  7 DECEMBER 2026", 10)
heading(98, "Regional Language Legal RAG", 30)
paragraph(120, "This update records the Karnataka prototype as tested. The original design follows as an appendix. Its proposed technologies and evaluation targets remain design goals where they differ from this update.")
heading(202, "How often did search find the expected passage?")
for y, label, metric in [(238, "First result", "top1_hits"), (278, "First three results", "hits")]:
    hits, total = report[metric], report["sample_size"]
    heading(y, label, 11)
    p.draw_rect((175,y-12,443,y), color=None, fill=(.90,.93,.94))
    p.draw_rect((175,y-12,175+268*hits/total,y), color=None, fill=accent)
    p.insert_text((455, y), f"{hits}/{total}  ({hits/total:.1%})", fontsize=11, fontname="hebo", color=ink)
paragraph(300, "The test used seven questions in each of English, Hindi and Kannada. The index held ten summaries and three short statutory excerpts. Housing and tenancy each had at most three candidates. The test checks passage IDs only. It cannot establish legal correctness or translation quality.")
heading(394, "What the prototype does")
paragraph(411, "Streamlit and FastAPI support typed and spoken intake. Keywords suggest an issue for confirmation. BGE-M3 searches Chroma by state and domain. Groq generates explanations using the configured model (default openai/gpt-oss-20b). The app checks citation numbers. Reviewers still need to check whether the sources support each claim.")
paragraph(503, "Users can compare extracted lines with case details and download a draft with an evidence index. The API separates saved ledgers by bearer token. Google handles speech recognition and the browser reads answers aloud. Tesseract requires local language packs.")
heading(594, "What needs independent review")
paragraph(611, "Date checks cover a consumer anniversary, covered defects after possession and a rent arrears demand. They require a candidate event and cannot establish a final filing date. Confirm scope, amendments and exceptions before relying on them. The draft and RERA worksheets still need comparison with current official forms.")
paragraph(700, "Collect independent labels for answers, language fidelity, speech, OCR and form completeness. Test microphone access and playback on the intended device. No overall accuracy or live submission claim follows from these results.")
heading(805, "Source: local BGE-M3 retrieval run, " + report["measured_at"][:10] + "  /  scripts/evaluate_retrieval.py", 9)
doc.save("NyayaSetu-review.pdf")
p = doc[0]
p.get_pixmap(matrix=pdf.Matrix(.8,.8)).save("data/processed/report-preview.png")
