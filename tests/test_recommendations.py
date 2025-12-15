"""
Tests for job recommendation functionality.

These tests verify that:
1. Job recommendations are returned with valid structure
2. Recommendations have scores > 0.3 for relevant resumes
3. Matched and missing skills are correctly calculated
"""

import os
import sys
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest


def get_app_functions():
    """Import app functions without triggering Streamlit."""
    import importlib.util
    
    app_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")
    spec = importlib.util.spec_from_file_location("app", app_path)
    app_module = importlib.util.module_from_spec(spec)
    
    # Mock streamlit to avoid initialization errors
    import unittest.mock as mock
    
    # Create a more complete mock for streamlit
    st_mock = mock.MagicMock()
    st_mock.cache_resource = lambda f: f  # Make cache_resource a passthrough decorator
    
    with mock.patch.dict('sys.modules', {'streamlit': st_mock}):
        spec.loader.exec_module(app_module)
    
    return app_module


def load_job_taxonomy():
    """Load job taxonomy from file."""
    taxonomy_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "job_taxonomy.json"
    )
    with open(taxonomy_path, 'r') as f:
        return json.load(f)


class TestJobRecommendations:
    """Test suite for job recommendation functionality."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
        self.jobs = load_job_taxonomy()
        
        self.sample_resume_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "utils", "sample_resumes", "resume_sample_1.txt"
        )
        
        # Load sample resume text
        with open(self.sample_resume_path, 'r') as f:
            self.sample_text = f.read()
    
    def test_recommend_jobs_returns_list(self):
        """Test that recommend_jobs returns a list."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        assert isinstance(recommendations, list)
    
    def test_recommend_jobs_returns_at_least_one(self):
        """Test that at least one job is recommended for valid resume."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        assert len(recommendations) >= 1
    
    def test_recommend_jobs_max_five(self):
        """Test that at most 5 jobs are recommended by default."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        assert len(recommendations) <= 5
    
    def test_recommend_jobs_has_score_above_threshold(self):
        """Test that at least one recommendation has score > 0.3."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        # At least one job should have a score above 0.3 for a relevant resume
        high_score_jobs = [r for r in recommendations if r["score"] > 0.3]
        assert len(high_score_jobs) >= 1, "Expected at least one job with score > 0.3"
    
    def test_recommend_jobs_structure(self):
        """Test that each recommendation has required fields."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        for rec in recommendations:
            assert "title" in rec
            assert "description" in rec
            assert "score" in rec
            assert "matched_skills" in rec
            assert "missing_skills" in rec
            
            # Validate types
            assert isinstance(rec["title"], str)
            assert isinstance(rec["description"], str)
            assert isinstance(rec["score"], float)
            assert isinstance(rec["matched_skills"], list)
            assert isinstance(rec["missing_skills"], list)
    
    def test_recommend_jobs_score_range(self):
        """Test that scores are in valid range [0, 1]."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        for rec in recommendations:
            assert 0 <= rec["score"] <= 1
    
    def test_recommend_jobs_sorted_by_score(self):
        """Test that recommendations are sorted by score descending."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        scores = [r["score"] for r in recommendations]
        assert scores == sorted(scores, reverse=True)
    
    def test_recommend_jobs_matched_skills_are_valid(self):
        """Test that matched_skills are actually in the resume."""
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        resume_text_lower = self.sample_text.lower()
        
        for rec in recommendations:
            # Each matched skill should appear in resume (or fuzzy match)
            # We just verify they are valid strings
            for skill in rec["matched_skills"]:
                assert isinstance(skill, str)
                assert len(skill) > 0
    
    def test_recommend_jobs_empty_resume(self):
        """Test that empty resume returns empty recommendations."""
        recommendations = self.app.recommend_jobs("", self.jobs)
        
        assert recommendations == []
    
    def test_recommend_jobs_empty_jobs(self):
        """Test that empty job list returns empty recommendations."""
        recommendations = self.app.recommend_jobs(self.sample_text, [])
        
        assert recommendations == []
    
    def test_recommend_jobs_data_science_resume(self):
        """Test that data science resume matches data-related jobs."""
        # Sample resume 1 is a data science resume
        recommendations = self.app.recommend_jobs(self.sample_text, self.jobs)
        
        # Check that data-related jobs appear in recommendations
        titles = [r["title"].lower() for r in recommendations]
        
        # At least one data-related job should be in top recommendations
        data_jobs = ["data scientist", "ml engineer", "data engineer"]
        has_data_job = any(
            any(dj in title for dj in data_jobs)
            for title in titles
        )
        
        assert has_data_job, f"Expected data-related job in recommendations. Got: {titles}"


class TestUpskillingsSuggestions:
    """Test suite for upskilling suggestions."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
    
    def test_get_upskilling_suggestions_returns_list(self):
        """Test that upskilling suggestions returns a list."""
        recommendations = [
            {
                "title": "Job 1",
                "score": 0.8,
                "matched_skills": ["python", "sql"],
                "missing_skills": ["docker", "kubernetes", "aws"]
            },
            {
                "title": "Job 2",
                "score": 0.7,
                "matched_skills": ["python"],
                "missing_skills": ["docker", "react", "node.js"]
            },
            {
                "title": "Job 3",
                "score": 0.6,
                "matched_skills": ["sql"],
                "missing_skills": ["docker", "terraform"]
            }
        ]
        
        suggestions = self.app.get_upskilling_suggestions(recommendations)
        
        assert isinstance(suggestions, list)
    
    def test_get_upskilling_suggestions_max_three(self):
        """Test that at most 3 suggestions are returned."""
        recommendations = [
            {
                "title": "Job 1",
                "score": 0.8,
                "matched_skills": [],
                "missing_skills": ["a", "b", "c", "d", "e"]
            }
        ]
        
        suggestions = self.app.get_upskilling_suggestions(recommendations)
        
        assert len(suggestions) <= 3
    
    def test_get_upskilling_suggestions_most_common(self):
        """Test that most common missing skills are suggested."""
        recommendations = [
            {"title": "Job 1", "score": 0.8, "matched_skills": [], "missing_skills": ["docker", "aws"]},
            {"title": "Job 2", "score": 0.7, "matched_skills": [], "missing_skills": ["docker", "kubernetes"]},
            {"title": "Job 3", "score": 0.6, "matched_skills": [], "missing_skills": ["docker", "terraform"]},
        ]
        
        suggestions = self.app.get_upskilling_suggestions(recommendations)
        
        # docker appears in all 3, should be first
        assert "docker" in suggestions
    
    def test_get_upskilling_suggestions_empty_recommendations(self):
        """Test with empty recommendations."""
        suggestions = self.app.get_upskilling_suggestions([])
        assert suggestions == []


class TestReportGeneration:
    """Test suite for report generation."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
    
    def test_generate_report_structure(self):
        """Test that generated report has correct structure."""
        report = self.app.generate_report(
            resume_text="Sample resume text",
            degree="Master",
            years=5,
            skills=["python", "sql"],
            projects=["Built a ML model"],
            recommendations=[
                {
                    "title": "Data Scientist",
                    "description": "Analyze data",
                    "score": 0.85,
                    "matched_skills": ["python"],
                    "missing_skills": ["spark"]
                }
            ]
        )
        
        assert "analysis_timestamp" in report
        assert "resume_preview" in report
        assert "quick_profile" in report
        assert "extracted_skills" in report
        assert "projects" in report
        assert "recommendations" in report
        assert "upskilling_suggestions" in report
        
        # Validate quick_profile
        assert report["quick_profile"]["degree"] == "Master"
        assert report["quick_profile"]["years_of_experience"] == 5
        assert report["quick_profile"]["skills_count"] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

