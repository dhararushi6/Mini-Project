from __future__ import annotations

import logging
import re
from collections.abc import Callable

from .models import Citation, RAGAnswer
from .prompting import SAFETY_NOTICE, build_answer_prompt
from .retriever import CitationAwareRetriever

logger = logging.getLogger(__name__)


class LegalRAGService:
    """Retrieves official passages first, then returns citation-checked output."""

    def __init__(self, retriever: CitationAwareRetriever, generate: Callable[[str], str]) -> None:
        self.retriever = retriever
        self.generate = generate

    def answer(
        self,
        question: str,
        *,
        state: str | None,
        domain: str | None,
        language: str = "en",
        confirmed_facts: list[str] | None = None,
    ) -> RAGAnswer:
        if language not in {"en", "kn", "hi"}:
            raise ValueError("language must be 'en' (English), 'kn' (Kannada), or 'hi' (Hindi)")
        if not question.strip():
            raise ValueError("question must not be empty")

        passages = self.retriever.search(question, state=state, domain=domain, limit=5)
        if not passages:
            return self._abstain(
                language,
                "I could not find a relevant verified official passage. Please add the state, "
                "legal domain, or more details, or consult an official source.",
                ["A relevant official source passage for this question"],
            )

        try:
            answer = self.generate(
                build_answer_prompt(question, passages, language, confirmed_facts)
            ).strip()
        except Exception as exc:
            logger.warning("Groq answer generation failed: %s", exc)
            return self._abstain(
                language,
                "Relevant official passages were found, but the answer service is unavailable. "
                "Please try again later and review the sources below.",
                ["A working language-model service"],
                passages,
            )

        valid_markers = {f"[Source {index}]" for index in range(1, len(passages) + 1)}
        used_markers = set(re.findall(r"\[Source\s+\d+\]", answer))
        if not answer:
            return self._abstain(
                language,
                "I found relevant official passages, but the language model returned no answer. "
                "Please review the cited sources below.",
                ["A non-empty answer grounded in the retrieved passages"],
                passages,
            )

        if not used_markers or not used_markers.issubset(valid_markers):
            # Preserve the answer, remove unverifiable marker text, and attach only
            # the exact official passages retrieved for this request.
            answer = re.sub(r"\[Source\s+\d+\]", "", answer).rstrip()
            source_markers = " ".join(f"[Source {index}]" for index in range(1, len(passages) + 1))
            answer = f"{answer}\n\nRetrieved official passages: {source_markers}"

        return RAGAnswer(
            answer=answer,
            language=language,
            citations=[
                Citation(label=item.citation_label, url=item.source_url, chunk_id=item.chunk_id)
                for item in passages
            ],
            sufficient_evidence=True,
            safety_notice=SAFETY_NOTICE,
        )

    @staticmethod
    def _abstain(language: str, message: str, missing: list[str], passages=None) -> RAGAnswer:
        citations = [
            Citation(label=item.citation_label, url=item.source_url, chunk_id=item.chunk_id)
            for item in (passages or [])
        ]
        if language == "kn":
            if passages:
                message = (
                    "ಪರಿಶೀಲಿತ ಅಧಿಕೃತ ಮೂಲಗಳನ್ನು ಕಂಡುಹಿಡಿದಿದ್ದೇನೆ, ಆದರೆ ಉಲ್ಲೇಖಗಳೊಂದಿಗೆ "
                    "ಸುರಕ್ಷಿತ ಉತ್ತರವನ್ನು ರಚಿಸಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಕೆಳಗಿನ ಮೂಲಗಳನ್ನು ಪರಿಶೀಲಿಸಿ "
                    "ಅಥವಾ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ."
                )
            else:
                message = (
                    "ಈ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಲು ಸಾಕಷ್ಟು ಪರಿಶೀಲಿತ ಅಧಿಕೃತ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ. "
                    "ದಯವಿಟ್ಟು ರಾಜ್ಯ, ಕಾನೂನು ಕ್ಷೇತ್ರ ಅಥವಾ ಹೆಚ್ಚಿನ ವಿವರಗಳನ್ನು ನೀಡಿ; ಊಹಿಸಿ ಉತ್ತರಿಸುವುದಿಲ್ಲ."
                )
        elif language == "hi":
            if passages:
                message = (
                    "मुझे सत्यापित आधिकारिक स्रोत मिले हैं, लेकिन उद्धरणों के साथ सुरक्षित उत्तर "
                    "तैयार नहीं किया जा सका। कृपया नीचे दिए गए स्रोत देखें या बाद में फिर प्रयास करें।"
                )
            else:
                message = (
                    "इस प्रश्न का उत्तर देने के लिए पर्याप्त सत्यापित आधिकारिक जानकारी उपलब्ध नहीं है। "
                    "कृपया राज्य, कानूनी क्षेत्र या अधिक विवरण दें; मैं अनुमान लगाकर उत्तर नहीं दूँगा।"
                )
        return RAGAnswer(
            answer=message,
            language=language,
            citations=citations,
            sufficient_evidence=False,
            safety_notice=SAFETY_NOTICE,
            missing_information=missing,
        )
