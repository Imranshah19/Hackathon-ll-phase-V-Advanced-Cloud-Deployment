"""
Unit tests for Urdu language detection and NLP (Phase 5 - User Story 6).

Tests:
- T074: Language detection for Urdu, Roman Urdu, and English
- Script detection (Arabic vs Latin)
- Intent pattern matching for Urdu commands
"""

import pytest


@pytest.mark.unit
class TestLanguageDetection:
    """Unit tests for language detection utility."""

    def test_detect_urdu_script(self) -> None:
        """Should detect Urdu script (Arabic characters)."""
        from src.ai.urdu import detect_language

        # Pure Urdu text
        assert detect_language("نیا کام شامل کرو") == "ur"
        assert detect_language("میرے کام دکھاؤ") == "ur"
        assert detect_language("کام مکمل کرو") == "ur"

    def test_detect_roman_urdu(self) -> None:
        """Should detect Roman Urdu (Latin script with Urdu words)."""
        from src.ai.urdu import detect_language

        # Roman Urdu patterns
        assert detect_language("naya kaam add karo") == "ur-roman"
        assert detect_language("mujhe tasks dikhao") == "ur-roman"
        assert detect_language("kaam complete karo") == "ur-roman"

    def test_detect_english(self) -> None:
        """Should detect English text."""
        from src.ai.urdu import detect_language

        assert detect_language("add a new task") == "en"
        assert detect_language("show my tasks") == "en"
        assert detect_language("complete the task") == "en"

    def test_detect_mixed_text(self) -> None:
        """Should handle mixed language text."""
        from src.ai.urdu import detect_language

        # Mixed Urdu and English - should detect dominant language
        result = detect_language("نیا task شامل کرو")
        assert result in ["ur", "ur-roman"]

    def test_empty_text(self) -> None:
        """Should handle empty text gracefully."""
        from src.ai.urdu import detect_language

        assert detect_language("") == "en"  # Default to English
        assert detect_language("   ") == "en"


@pytest.mark.unit
class TestUrduPatterns:
    """Unit tests for Urdu intent pattern matching."""

    def test_add_task_patterns(self) -> None:
        """Should match Urdu add task patterns."""
        from src.ai.urdu import match_urdu_intent

        # Urdu script
        result = match_urdu_intent("نیا کام شامل کرو: دودھ خریدنا")
        assert result is not None
        assert result["intent"] == "add_task"
        assert "دودھ خریدنا" in result.get("title", "")

    def test_list_tasks_patterns(self) -> None:
        """Should match Urdu list tasks patterns."""
        from src.ai.urdu import match_urdu_intent

        result = match_urdu_intent("میرے کام دکھاؤ")
        assert result is not None
        assert result["intent"] == "list_tasks"

    def test_complete_task_patterns(self) -> None:
        """Should match Urdu complete task patterns."""
        from src.ai.urdu import match_urdu_intent

        result = match_urdu_intent("کام مکمل کرو")
        assert result is not None
        assert result["intent"] == "complete_task"

    def test_no_match(self) -> None:
        """Should return None for non-matching text."""
        from src.ai.urdu import match_urdu_intent

        result = match_urdu_intent("random text here")
        assert result is None


@pytest.mark.unit
class TestUrduResponses:
    """Unit tests for Urdu response generation."""

    def test_success_response_urdu(self) -> None:
        """Should generate Urdu success response."""
        from src.ai.urdu import get_urdu_response

        response = get_urdu_response("task_created", "ur", task_title="دودھ خریدنا")
        assert response is not None
        assert len(response) > 0
        # Should contain Urdu characters
        assert any(ord(c) > 1536 and ord(c) < 1791 for c in response)

    def test_success_response_roman(self) -> None:
        """Should generate Roman Urdu success response."""
        from src.ai.urdu import get_urdu_response

        response = get_urdu_response("task_created", "ur-roman", task_title="doodh khareedna")
        assert response is not None
        assert len(response) > 0

    def test_error_response(self) -> None:
        """Should generate error response in detected language."""
        from src.ai.urdu import get_urdu_response

        response = get_urdu_response("error", "ur", error="Task not found")
        assert response is not None


@pytest.mark.unit
class TestScriptDetection:
    """Unit tests for Unicode script detection."""

    def test_arabic_script_range(self) -> None:
        """Should identify Arabic/Urdu script characters."""
        from src.ai.urdu import is_arabic_script

        assert is_arabic_script("ا") is True
        assert is_arabic_script("ب") is True
        assert is_arabic_script("ے") is True
        assert is_arabic_script("a") is False
        assert is_arabic_script("1") is False

    def test_text_script_ratio(self) -> None:
        """Should calculate Arabic script ratio in text."""
        from src.ai.urdu import get_arabic_script_ratio

        # Pure Urdu
        assert get_arabic_script_ratio("نیا کام") > 0.8

        # Pure English
        assert get_arabic_script_ratio("new task") == 0.0

        # Mixed
        ratio = get_arabic_script_ratio("نیا task")
        assert 0.3 < ratio < 0.7
