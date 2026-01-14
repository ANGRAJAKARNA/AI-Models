"""
Unit tests for Salary Estimator module.

Tests salary estimation functionality based on skills, experience, and domain.
"""

import pytest
from utils.salary_estimator import (
    get_experience_baseline,
    get_skill_multipliers,
    get_domain_adjustment,
    calculate_confidence,
    estimate_salary_range,
    format_salary_display,
    get_salary_insights
)


class TestExperienceBaseline:
    """Tests for experience-based salary baselines."""
    
    def test_entry_level(self):
        result = get_experience_baseline(0)
        assert result["median"] >= 50000
        assert result["median"] <= 70000
    
    def test_mid_level(self):
        result = get_experience_baseline(5)
        assert result["median"] >= 90000
        assert result["median"] <= 110000
    
    def test_senior_level(self):
        result = get_experience_baseline(10)
        assert result["median"] >= 130000
    
    def test_none_experience(self):
        result = get_experience_baseline(None)
        # Should default to entry level
        assert result["median"] >= 50000


class TestSkillMultipliers:
    """Tests for skill-based salary multipliers."""
    
    def test_high_demand_skills(self):
        skills = ["Machine Learning", "AWS", "Kubernetes"]
        multiplier, high_value = get_skill_multipliers(skills)
        assert multiplier > 1.0
        assert len(high_value) > 0
    
    def test_no_special_skills(self):
        skills = ["Basic", "Simple"]
        multiplier, high_value = get_skill_multipliers(skills)
        assert multiplier == 1.0
        assert len(high_value) == 0
    
    def test_mixed_skills(self):
        skills = ["Python", "Machine Learning", "Basic"]
        multiplier, high_value = get_skill_multipliers(skills)
        assert multiplier > 1.0
    
    def test_case_insensitive(self):
        skills = ["machine LEARNING", "python"]
        multiplier, high_value = get_skill_multipliers(skills)
        assert multiplier > 1.0


class TestDomainAdjustment:
    """Tests for domain-specific salary adjustments."""
    
    def test_it_domain(self):
        adjustment, domain = get_domain_adjustment("IT")
        assert adjustment >= 1.0
        assert domain == "IT"
    
    def test_finance_domain(self):
        adjustment, domain = get_domain_adjustment("Finance")
        assert adjustment > 0.9
    
    def test_unknown_domain(self):
        adjustment, domain = get_domain_adjustment("Unknown")
        assert adjustment == 1.0
    
    def test_none_domain(self):
        adjustment, domain = get_domain_adjustment(None)
        assert adjustment == 1.0


class TestConfidenceCalculation:
    """Tests for confidence level calculation."""
    
    def test_high_confidence(self):
        confidence = calculate_confidence(
            skills=["Python", "Java", "SQL", "AWS", "Docker"] * 3,  # 15 skills
            years_exp=5,
            domain="IT"
        )
        assert confidence == "high"
    
    def test_medium_confidence(self):
        confidence = calculate_confidence(
            skills=["Python", "Java", "SQL"],
            years_exp=3,
            domain=None
        )
        assert confidence == "medium"
    
    def test_low_confidence(self):
        confidence = calculate_confidence(
            skills=[],
            years_exp=None,
            domain=None
        )
        assert confidence == "low"


class TestSalaryEstimation:
    """Tests for complete salary range estimation."""
    
    def test_entry_level_estimation(self):
        result = estimate_salary_range(
            skills=["Python", "SQL"],
            years_exp=0,
            domain="IT"
        )
        
        assert result["min"] < result["median"] < result["max"]
        assert result["currency"] == "USD"
        assert "confidence" in result
        assert len(result["factors"]) > 0
    
    def test_senior_with_high_demand_skills(self):
        result = estimate_salary_range(
            skills=["Machine Learning", "AWS", "Kubernetes", "Python"],
            years_exp=10,
            domain="IT"
        )
        
        assert result["median"] > 130000  # Senior level
        assert result["confidence"] == "high"
        assert len(result["high_value_skills"]) > 0
    
    def test_mid_level_finance(self):
        result = estimate_salary_range(
            skills=["Excel", "Financial Analysis", "Python"],
            years_exp=5,
            domain="Finance"
        )
        
        assert result["min"] < result["median"] < result["max"]
        assert "Finance" in str(result["factors"])
    
    def test_no_experience(self):
        result = estimate_salary_range(
            skills=["Python"],
            years_exp=None,
            domain=None
        )
        
        assert result["min"] > 0
        assert "Entry level" in str(result["factors"])
    
    def test_multipliers_applied(self):
        # Test with high multiplier skills
        result_high = estimate_salary_range(
            skills=["Machine Learning", "AI", "Deep Learning"],
            years_exp=5,
            domain="IT"
        )
        
        # Test without high multiplier skills
        result_low = estimate_salary_range(
            skills=["Basic"],
            years_exp=5,
            domain=None
        )
        
        assert result_high["median"] > result_low["median"]


class TestSalaryFormatting:
    """Tests for salary display formatting."""
    
    def test_format_display(self):
        salary_data = {
            "min": 80000,
            "median": 95000,
            "max": 120000,
            "currency": "USD"
        }
        
        result = format_salary_display(salary_data)
        
        assert "$80,000" in result
        assert "$120,000" in result
        assert "USD" in result
    
    def test_large_numbers(self):
        salary_data = {
            "min": 150000,
            "median": 180000,
            "max": 220000,
            "currency": "USD"
        }
        
        result = format_salary_display(salary_data)
        
        assert "150,000" in result
        assert "220,000" in result


class TestSalaryInsights:
    """Tests for salary insights generation."""
    
    def test_premium_skills_insight(self):
        salary_data = {
            "multipliers": {"total": 1.35},
            "confidence": "high",
            "high_value_skills": ["Machine Learning", "AWS", "Kubernetes"]
        }
        
        insights = get_salary_insights(salary_data, "IT")
        
        assert len(insights) > 0
        assert any("premium" in insight.lower() or "demand" in insight.lower() 
                  for insight in insights)
    
    def test_low_confidence_insight(self):
        salary_data = {
            "multipliers": {"total": 1.0},
            "confidence": "low",
            "high_value_skills": []
        }
        
        insights = get_salary_insights(salary_data, None)
        
        assert any("Limited data" in insight or "add more" in insight.lower()
                  for insight in insights)
    
    def test_high_earner_insight(self):
        salary_data = {
            "multipliers": {"total": 1.4},
            "confidence": "high",
            "high_value_skills": ["AI", "ML"]
        }
        
        insights = get_salary_insights(salary_data, "IT")
        
        assert any("premium" in insight.lower() or "demand" in insight.lower()
                  for insight in insights)


class TestEdgeCases:
    """Tests for edge cases and error handling."""
    
    def test_negative_experience(self):
        result = estimate_salary_range(
            skills=["Python"],
            years_exp=-1,
            domain="IT"
        )
        # Should default to 0 years
        assert result["min"] > 0
    
    def test_empty_skills_list(self):
        result = estimate_salary_range(
            skills=[],
            years_exp=5,
            domain="IT"
        )
        # Should still provide estimate
        assert result["min"] > 0
        assert result["confidence"] != "high"
    
    def test_very_long_experience(self):
        result = estimate_salary_range(
            skills=["Python", "Java"],
            years_exp=25,
            domain="IT"
        )
        # Should use highest experience bracket
        assert result["median"] >= 130000
    
    def test_location_adjustment(self):
        result = estimate_salary_range(
            skills=["Python"],
            years_exp=5,
            domain="IT",
            location="San Francisco"
        )
        # San Francisco should have higher multiplier
        assert result["multipliers"]["location"] > 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

