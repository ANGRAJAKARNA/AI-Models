"""
Unit tests for ATS Analyzer module.

Tests ATS compatibility scoring functionality.
"""

import pytest
from utils.ats_analyzer import (
    check_contact_info,
    check_action_verbs,
    check_quantifiable_achievements,
    check_formatting,
    check_skill_keywords,
    calculate_ats_score
)


class TestContactInfo:
    """Tests for contact information detection."""
    
    def test_all_contact_present(self):
        text = "John Doe\nemail@example.com\n123-456-7890\nlinkedin.com/in/johndoe"
        result = check_contact_info(text)
        assert result["has_email"] is True
        assert result["has_phone"] is True
        assert result["has_linkedin"] is True
        assert result["score"] == 30
    
    def test_missing_contact(self):
        text = "John Doe\nSoftware Engineer"
        result = check_contact_info(text)
        assert result["has_email"] is False
        assert result["has_phone"] is False
        assert len(result["issues"]) > 0
    
    def test_email_only(self):
        text = "Contact: john@example.com"
        result = check_contact_info(text)
        assert result["has_email"] is True
        assert result["score"] == 15


class TestActionVerbs:
    """Tests for action verb density analysis."""
    
    def test_many_action_verbs(self):
        text = "Developed software, managed team, led project, created solutions, implemented features, designed architecture"
        result = check_action_verbs(text)
        assert result["verb_count"] >= 6
        assert result["rating"] in ["good", "excellent"]
    
    def test_few_action_verbs(self):
        text = "Worked on project. Did coding."
        result = check_action_verbs(text)
        assert result["verb_count"] < 5
        assert len(result["issues"]) > 0
    
    def test_no_action_verbs(self):
        text = "Just some text without action verbs"
        result = check_action_verbs(text)
        assert result["verb_count"] >= 0


class TestQuantifiableAchievements:
    """Tests for quantifiable achievement detection."""
    
    def test_has_percentages(self):
        text = "Improved performance by 30% and increased efficiency by 50%"
        result = check_quantifiable_achievements(text)
        assert result["has_percentages"] is True
        assert result["score"] > 0
    
    def test_has_dollar_amounts(self):
        text = "Saved $50,000 annually and generated $200K in revenue"
        result = check_quantifiable_achievements(text)
        assert result["has_dollar_amounts"] is True
    
    def test_has_metrics(self):
        text = "Increased user base by 10,000 users within 6 months"
        result = check_quantifiable_achievements(text)
        assert result["has_numbers"] is True
    
    def test_no_achievements(self):
        text = "Just regular text without any metrics"
        result = check_quantifiable_achievements(text)
        assert result["achievement_count"] == 0


class TestFormatting:
    """Tests for resume formatting checks."""
    
    def test_has_sections(self):
        text = "EXPERIENCE\nSoftware Engineer\n\nEDUCATION\nBS Computer Science\n\nSKILLS\nPython, Java"
        result = check_formatting(text)
        assert result["has_sections"] is True
    
    def test_appropriate_length(self):
        text = " ".join(["word"] * 300)  # 300 words
        result = check_formatting(text)
        assert result["appropriate_length"] is True
    
    def test_too_short(self):
        text = "Very short resume"
        result = check_formatting(text)
        assert result["appropriate_length"] is False
        assert any("too short" in issue.lower() for issue in result["issues"])


class TestSkillKeywords:
    """Tests for skill keyword density."""
    
    def test_many_skills(self):
        skills = ["Python", "Java", "JavaScript", "SQL", "Docker", "AWS"]
        text = " ".join(["Word"] * 200)
        result = check_skill_keywords(text, skills)
        assert result["skill_count"] == 6
        assert result["score"] > 0
    
    def test_few_skills(self):
        skills = ["Python"]
        text = " ".join(["Word"] * 100)
        result = check_skill_keywords(text, skills)
        assert result["skill_count"] == 1
        assert len(result["issues"]) > 0


class TestATSScore:
    """Tests for overall ATS compatibility scoring."""
    
    def test_complete_ats_score(self):
        resume = """
        John Doe
        john@example.com | 123-456-7890 | linkedin.com/in/johndoe
        
        PROFESSIONAL EXPERIENCE
        Developed and implemented software solutions that increased performance by 30%.
        Led team of 5 engineers and managed projects worth $500K.
        Created architecture that improved efficiency by 50%.
        
        EDUCATION
        BS Computer Science
        
        SKILLS
        Python, Java, JavaScript, SQL, AWS, Docker, React
        """
        skills = ["Python", "Java", "JavaScript", "SQL", "AWS", "Docker", "React"]
        
        result = calculate_ats_score(resume, skills)
        
        assert "score" in result
        assert result["score"] >= 0 and result["score"] <= 100
        assert "rating" in result
        assert "breakdown" in result
        assert "recommendations" in result
    
    def test_low_ats_score(self):
        resume = "Just some text"
        skills = []
        
        result = calculate_ats_score(resume, skills)
        
        assert result["score"] < 60
        assert result["rating"] == "Needs Improvement"
        assert len(result["recommendations"]) > 0
    
    def test_score_components(self):
        resume = "john@example.com\n123-456-7890\nDeveloped software with Python"
        skills = ["Python"]
        
        result = calculate_ats_score(resume, skills)
        
        assert "contact_info" in result["breakdown"]
        assert "action_verbs" in result["breakdown"]
        assert "achievements" in result["breakdown"]
        assert "formatting" in result["breakdown"]
        assert "keywords" in result["breakdown"]


class TestRecommendations:
    """Tests for ATS recommendation generation."""
    
    def test_prioritized_recommendations(self):
        resume = "Email: test@test.com"
        skills = ["Python"]
        
        result = calculate_ats_score(resume, skills)
        recs = result["recommendations"]
        
        assert len(recs) > 0
        assert all("priority" in rec for rec in recs)
        assert all("text" in rec for rec in recs)
    
    def test_high_score_recommendations(self):
        resume = """
        jane@email.com | 555-1234 | linkedin.com/in/jane
        
        EXPERIENCE
        Developed, created, managed, led, implemented, designed, optimized,
        established, executed, delivered, collaborated, achieved, improved,
        strengthened, transformed software systems.
        
        Increased performance by 40%, reduced costs by $100K, improved
        efficiency by 30%, managed team of 10, delivered 50 projects.
        
        EDUCATION
        MS Computer Science
        
        SKILLS
        Python, Java, JavaScript, React, Node, AWS, Docker, Kubernetes,
        SQL, MongoDB, Machine Learning, Data Science
        """
        skills = ["Python", "Java", "JavaScript", "React", "Node", "AWS", 
                 "Docker", "Kubernetes", "SQL", "MongoDB", "Machine Learning"]
        
        result = calculate_ats_score(resume, skills)
        
        assert result["score"] >= 80
        # High scores should have success message
        if result["score"] >= 80:
            assert any("Great job" in rec["text"] or "Success" in rec.get("priority", "")
                      for rec in result["recommendations"])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

