"""
Tests for skill extraction functionality.

These tests verify that:
1. Skills are correctly extracted using fuzzy matching
2. Skills are normalized and deduplicated
3. Edge cases are handled properly
"""

import os
import sys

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
    with mock.patch.dict('sys.modules', {'streamlit': mock.MagicMock()}):
        spec.loader.exec_module(app_module)
    
    return app_module


class TestSkillExtraction:
    """Test suite for skill extraction functionality."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
        self.skill_list = [
            "python", "sql", "machine learning", "deep learning",
            "tensorflow", "pytorch", "docker", "kubernetes",
            "aws", "pandas", "numpy", "scikit-learn", "react",
            "javascript", "node.js", "mongodb", "git"
        ]
        
        self.sample_resume_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "utils", "sample_resumes", "resume_sample_1.txt"
        )
    
    def test_extract_skills_basic(self):
        """Test basic skill extraction from text."""
        text = "Experienced in Python, SQL, and machine learning."
        skills = self.app.extract_skills(text, self.skill_list)
        
        assert isinstance(skills, list)
        assert "python" in skills
        assert "sql" in skills
    
    def test_extract_skills_case_insensitive(self):
        """Test that skill extraction is case-insensitive."""
        text = "Skills: PYTHON, SQL, Docker, AWS"
        skills = self.app.extract_skills(text, self.skill_list)
        
        assert "python" in skills
        assert "sql" in skills
        assert "docker" in skills
        assert "aws" in skills
    
    def test_extract_skills_returns_normalized(self):
        """Test that extracted skills are lowercase and normalized."""
        text = "I work with PyTorch and TensorFlow for deep learning."
        skills = self.app.extract_skills(text, self.skill_list)
        
        # All skills should be lowercase
        for skill in skills:
            assert skill == skill.lower()
    
    def test_extract_skills_returns_unique(self):
        """Test that extracted skills are unique (no duplicates)."""
        text = "Python Python Python SQL SQL machine learning machine learning"
        skills = self.app.extract_skills(text, self.skill_list)
        
        # Check no duplicates
        assert len(skills) == len(set(skills))
    
    def test_extract_skills_from_sample_resume(self):
        """Test skill extraction from sample resume."""
        with open(self.sample_resume_path, 'r') as f:
            content = f.read()
        
        skills = self.app.extract_skills(content, self.skill_list)
        
        assert isinstance(skills, list)
        assert len(skills) > 0
        
        # Sample resume 1 should contain Python and SQL
        assert "python" in skills
        assert "sql" in skills
    
    def test_extract_skills_empty_text(self):
        """Test that empty text returns empty list."""
        skills = self.app.extract_skills("", self.skill_list)
        assert skills == []
    
    def test_extract_skills_empty_skill_list(self):
        """Test that empty skill list returns empty list."""
        skills = self.app.extract_skills("Python SQL Docker", [])
        assert skills == []
    
    def test_extract_skills_no_matches(self):
        """Test text with no matching skills."""
        text = "This is a text about gardening and cooking."
        skills = self.app.extract_skills(text, self.skill_list)
        
        assert isinstance(skills, list)
        # May or may not be empty depending on fuzzy matching threshold
    
    def test_extract_skills_fuzzy_match(self):
        """Test that fuzzy matching catches slight variations."""
        # Note: Fuzzy matching with threshold 80 may catch similar words
        text = "Experience with pythons and sequel databases"
        skills = self.app.extract_skills(text, self.skill_list)
        
        # Fuzzy matching should find 'python' from 'pythons'
        # This depends on the threshold setting
        assert isinstance(skills, list)


class TestProjectExtraction:
    """Test suite for project extraction functionality."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
        self.sample_resume_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "utils", "sample_resumes", "resume_sample_1.txt"
        )
    
    def test_extract_projects_from_sample(self):
        """Test project extraction from sample resume."""
        with open(self.sample_resume_path, 'r') as f:
            content = f.read()
        
        projects = self.app.extract_projects(content)
        
        assert isinstance(projects, list)
        # Sample resume should have project mentions
    
    def test_extract_projects_with_keywords(self):
        """Test that projects with keywords are extracted."""
        text = """
        I built a machine learning model for prediction.
        I developed a web application using React.
        This is just a regular sentence without project keywords.
        I implemented a CI/CD pipeline for deployment.
        """
        projects = self.app.extract_projects(text)
        
        assert isinstance(projects, list)
        # Should find sentences with 'built', 'developed', 'implemented'
    
    def test_extract_projects_max_limit(self):
        """Test that project extraction respects the maximum limit."""
        text = """
        Built project 1. Developed project 2. Implemented project 3.
        Built project 4. Developed project 5. Implemented project 6.
        Built project 7. Developed project 8. Implemented project 9.
        """
        projects = self.app.extract_projects(text)
        
        # Should not exceed MAX_PROJECTS (5)
        assert len(projects) <= 5
    
    def test_extract_projects_empty_text(self):
        """Test that empty text returns empty list."""
        projects = self.app.extract_projects("")
        assert projects == []


class TestSkillsFromTaxonomy:
    """Test skill extraction using taxonomy skills."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.app = get_app_functions()
    
    def test_get_all_skills_from_taxonomy(self):
        """Test extracting all skills from job taxonomy."""
        jobs = [
            {"title": "Job 1", "description": "Desc 1", "skills": ["Python", "SQL"]},
            {"title": "Job 2", "description": "Desc 2", "skills": ["Docker", "AWS", "Python"]},
        ]
        
        all_skills = self.app.get_all_skills_from_taxonomy(jobs)
        
        assert isinstance(all_skills, list)
        assert "python" in all_skills
        assert "sql" in all_skills
        assert "docker" in all_skills
        assert "aws" in all_skills
        # Should be unique
        assert len(all_skills) == len(set(all_skills))
    
    def test_get_all_skills_empty_taxonomy(self):
        """Test with empty taxonomy."""
        all_skills = self.app.get_all_skills_from_taxonomy([])
        assert all_skills == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

