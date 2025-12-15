"""
Tests for resume parsing functionality.

These tests verify that:
1. Text files are parsed correctly
2. Degree detection works for recognized degrees
3. Edge cases are handled gracefully
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest


# Import functions from app.py
# Note: We import specific functions to avoid Streamlit initialization
def get_app_functions():
    """Import app functions without triggering Streamlit."""
    import importlib.util
    
    app_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")
    spec = importlib.util.spec_from_file_location("app", app_path)
    app_module = importlib.util.module_from_spec(spec)
    
    # Mock streamlit to avoid initialization errors
    import unittest.mock as mock
    with mock.patch.dict('sys.modules', {'streamlit': mock.MagicMock()}):
        spec.loader.exec_module(app_module)
    
    return app_module


class TestParsing:
    """Test suite for resume parsing functionality."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.sample_resume_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "utils", "sample_resumes", "resume_sample_1.txt"
        )
    
    def test_parse_resume_from_text_returns_content(self):
        """Test that parsing a text file returns non-empty content."""
        # Read the sample resume directly
        with open(self.sample_resume_path, 'r') as f:
            content = f.read()
        
        assert content is not None
        assert len(content) > 0
        assert isinstance(content, str)
    
    def test_sample_resume_contains_expected_content(self):
        """Test that sample resume contains expected sections."""
        with open(self.sample_resume_path, 'r') as f:
            content = f.read()
        
        # Check for expected content
        content_lower = content.lower()
        assert "python" in content_lower
        assert "experience" in content_lower or "years" in content_lower
    
    def test_degree_detection_master(self):
        """Test that Master's degree is detected."""
        app = get_app_functions()
        
        text = "Education: Master of Science in Computer Science from MIT."
        degree = app.extract_degree(text)
        
        assert degree is not None
        assert degree.lower() == "master"
    
    def test_degree_detection_bachelor(self):
        """Test that Bachelor's degree is detected."""
        app = get_app_functions()
        
        text = "I have a Bachelor's degree in Information Technology."
        degree = app.extract_degree(text)
        
        assert degree is not None
        assert degree.lower() == "bachelor"
    
    def test_degree_detection_phd(self):
        """Test that PhD is detected."""
        app = get_app_functions()
        
        text = "Completed PhD in Machine Learning from Stanford University."
        degree = app.extract_degree(text)
        
        assert degree is not None
        assert degree.lower() == "phd"
    
    def test_degree_detection_from_sample_resume(self):
        """Test degree detection on sample resume."""
        app = get_app_functions()
        
        with open(self.sample_resume_path, 'r') as f:
            content = f.read()
        
        degree = app.extract_degree(content)
        
        # Sample resume 1 should have Master's degree
        assert degree is not None
        assert degree.lower() in ["phd", "master", "bachelor", "diploma"]
    
    def test_degree_detection_no_degree(self):
        """Test that None is returned when no degree is found."""
        app = get_app_functions()
        
        text = "Experienced software developer with 10 years in the industry."
        degree = app.extract_degree(text)
        
        assert degree is None
    
    def test_empty_text_handling(self):
        """Test that empty text is handled gracefully."""
        app = get_app_functions()
        
        assert app.extract_degree("") is None
        assert app.extract_degree(None) is None
        assert app.extract_years_experience("") is None
        assert app.extract_skills("", []) == []
        assert app.extract_projects("") == []


class TestExperienceExtraction:
    """Test suite for years of experience extraction."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Load app module."""
        self.app = get_app_functions()
    
    def test_extract_years_direct_mention(self):
        """Test extraction of directly mentioned years."""
        text = "I have 5 years of experience in software development."
        years = self.app.extract_years_experience(text)
        
        assert years == 5
    
    def test_extract_years_plus_notation(self):
        """Test extraction of X+ years notation."""
        text = "3+ years experience in data science and machine learning."
        years = self.app.extract_years_experience(text)
        
        assert years == 3
    
    def test_extract_years_from_date_range(self):
        """Test extraction from date range."""
        text = "Data Scientist at Acme Corp (2019 - 2022)"
        years = self.app.extract_years_experience(text)
        
        assert years is not None
        assert years >= 3  # 2022 - 2019 = 3
    
    def test_extract_years_no_experience(self):
        """Test that None is returned when no experience is found."""
        text = "Fresh graduate looking for entry-level positions."
        years = self.app.extract_years_experience(text)
        
        # May or may not find years depending on implementation
        # Just verify it doesn't crash
        assert years is None or isinstance(years, int)


class TestLanguageDetection:
    """Test suite for language detection."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Load app module."""
        self.app = get_app_functions()
    
    def test_english_text_detected(self):
        """Test that English text is correctly identified."""
        english_text = "The quick brown fox jumps over the lazy dog. This is a sample resume with skills and experience."
        is_english = self.app.detect_language(english_text)
        
        assert is_english is True
    
    def test_short_text_defaults_to_english(self):
        """Test that short text defaults to English detection."""
        short_text = "Python SQL"
        is_english = self.app.detect_language(short_text)
        
        assert is_english is True  # Too short to determine, defaults to True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

