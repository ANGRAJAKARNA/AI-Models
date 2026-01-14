"""
Unit tests for Analytics module.

Tests career analytics, profile strength, and market insights.
"""

import pytest
from utils.analytics import (
    calculate_profile_strength,
    analyze_skill_gaps,
    get_market_insights,
    generate_improvement_roadmap,
    calculate_competitiveness_score
)


class TestProfileStrength:
    """Tests for profile strength calculation."""
    
    def test_excellent_profile(self):
        result = calculate_profile_strength(
            resume_text=" ".join(["word"] * 500),  # Good length
            skills=["Python", "Java", "SQL", "AWS", "Docker"] * 3,  # 15 skills
            years_exp=10,
            ats_score=90,
            degree="Master in Computer Science"
        )
        
        assert result["score"] >= 80
        assert result["rating"] in ["Excellent", "Strong"]
        assert result["percentage"] >= 80
        assert len(result["strengths"]) > 0
    
    def test_developing_profile(self):
        result = calculate_profile_strength(
            resume_text="Short text",
            skills=["Python"],
            years_exp=0,
            ats_score=50,
            degree=None
        )
        
        assert result["score"] < 60
        assert result["rating"] in ["Developing", "Fair"]
        assert len(result["improvements"]) > 0
    
    def test_mid_level_profile(self):
        result = calculate_profile_strength(
            resume_text=" ".join(["word"] * 400),
            skills=["Python", "Java", "SQL", "AWS", "Docker"],
            years_exp=5,
            ats_score=75,
            degree="Bachelor"
        )
        
        assert 50 <= result["score"] <= 85
        assert "breakdown" in result
    
    def test_breakdown_components(self):
        result = calculate_profile_strength(
            resume_text=" ".join(["word"] * 500),
            skills=["Python", "Java"],
            years_exp=3,
            ats_score=70,
            degree="Bachelor"
        )
        
        breakdown = result["breakdown"]
        assert "ats_compatibility" in breakdown
        assert "skills_breadth" in breakdown
        assert "experience" in breakdown
        assert "education" in breakdown
        assert "resume_quality" in breakdown


class TestSkillGapAnalysis:
    """Tests for skill gap analysis."""
    
    def test_critical_gaps_identification(self):
        extracted_skills = ["Python", "SQL"]
        recommended_jobs = [
            {"missing_skills": ["Docker", "Kubernetes", "AWS"]},
            {"missing_skills": ["Docker", "Kubernetes"]},
            {"missing_skills": ["Docker", "AWS"]},
        ]
        
        result = analyze_skill_gaps(extracted_skills, recommended_jobs)
        
        assert len(result["critical_gaps"]) > 0
        # Docker should be critical (appears in all 3 jobs)
        assert any(gap["skill"] == "Docker" for gap in result["critical_gaps"])
    
    def test_no_gaps(self):
        extracted_skills = ["Python", "Java", "SQL"]
        recommended_jobs = [
            {"missing_skills": []},
            {"missing_skills": []},
        ]
        
        result = analyze_skill_gaps(extracted_skills, recommended_jobs)
        
        assert len(result["critical_gaps"]) == 0
        assert len(result["important_gaps"]) == 0
    
    def test_gap_prioritization(self):
        extracted_skills = ["Python"]
        recommended_jobs = [
            {"missing_skills": ["A", "B", "C"]},
            {"missing_skills": ["A", "B"]},
            {"missing_skills": ["A", "D"]},
            {"missing_skills": ["D", "E"]},
        ]
        
        result = analyze_skill_gaps(extracted_skills, recommended_jobs)
        
        # A should be critical (3 occurrences)
        critical_skills = [gap["skill"] for gap in result["critical_gaps"]]
        assert "A" in critical_skills
        
        # B and D should be important (2 occurrences)
        important_skills = [gap["skill"] for gap in result["important_gaps"]]
        assert "B" in important_skills or "D" in important_skills


class TestMarketInsights:
    """Tests for market demand insights."""
    
    def test_high_demand_skills(self):
        skills = ["Machine Learning", "AWS", "Kubernetes", "Python", "Docker"]
        result = get_market_insights("IT", skills)
        
        assert result["demand_level"] in ["Very High", "High"]
        assert len(result["high_demand_categories"]) > 0
    
    def test_low_demand_skills(self):
        skills = ["Basic", "Simple"]
        result = get_market_insights(None, skills)
        
        assert result["demand_level"] in ["Growing", "Moderate"]
    
    def test_trending_skills_provided(self):
        skills = ["Python"]
        result = get_market_insights("IT", skills)
        
        assert "trending_skills" in result
        # Should suggest skills user doesn't have
        if result["trending_skills"]:
            trending_names = [t["skill"].lower() for t in result["trending_skills"]]
            assert not any("python" in name for name in trending_names)
    
    def test_domain_specific_insights(self):
        skills = ["Python", "Machine Learning"]
        result_it = get_market_insights("IT", skills)
        result_finance = get_market_insights("Finance", skills)
        
        # Different domains may have different trending skills
        assert "trending_skills" in result_it
        assert "trending_skills" in result_finance


class TestImprovementRoadmap:
    """Tests for improvement roadmap generation."""
    
    def test_roadmap_generation(self):
        profile_data = {
            "percentage": 60,
            "breakdown": {
                "ats_compatibility": {"percentage": 55, "score": 16, "max": 30},
                "skills_breadth": {"count": 5, "score": 12, "max": 25},
                "experience": {"years": 2, "score": 10, "max": 20}
            }
        }
        skill_gaps = {
            "critical_gaps": [{"skill": "Docker", "frequency": 3}],
            "important_gaps": [{"skill": "AWS", "frequency": 2}]
        }
        market_insights = {
            "trending_skills": [{"skill": "Kubernetes", "reason": "Cloud native"}]
        }
        
        roadmap = generate_improvement_roadmap(profile_data, skill_gaps, market_insights)
        
        assert len(roadmap) > 0
        assert all("timeline" in item for item in roadmap)
        assert all("action" in item for item in roadmap)
        assert all("impact" in item for item in roadmap)
    
    def test_roadmap_prioritization(self):
        profile_data = {
            "percentage": 40,
            "breakdown": {
                "ats_compatibility": {"percentage": 30, "score": 10, "max": 30},
                "skills_breadth": {"count": 3, "score": 5, "max": 25},
                "experience": {"years": 0, "score": 0, "max": 20}
            }
        }
        skill_gaps = {
            "critical_gaps": [{"skill": "Python", "frequency": 4}],
            "important_gaps": []
        }
        market_insights = {"trending_skills": []}
        
        roadmap = generate_improvement_roadmap(profile_data, skill_gaps, market_insights)
        
        # Should have immediate action for low ATS score
        immediate_items = [item for item in roadmap if "Immediate" in item["timeline"]]
        assert len(immediate_items) > 0


class TestCompetitivenessScore:
    """Tests for competitiveness scoring."""
    
    def test_highly_competitive(self):
        result = calculate_competitiveness_score(
            profile_strength=90,
            market_demand="Very High",
            skill_count=20
        )
        
        assert result["score"] >= 80
        assert result["level"] == "Highly Competitive"
    
    def test_developing_competitive(self):
        result = calculate_competitiveness_score(
            profile_strength=40,
            market_demand="Growing",
            skill_count=3
        )
        
        assert result["score"] < 60
        assert result["level"] == "Developing"
    
    def test_competitive(self):
        result = calculate_competitiveness_score(
            profile_strength=75,
            market_demand="High",
            skill_count=12
        )
        
        assert 60 <= result["score"] <= 90
        assert result["level"] in ["Competitive", "Moderately Competitive"]
    
    def test_score_components(self):
        result = calculate_competitiveness_score(
            profile_strength=80,
            market_demand="High",
            skill_count=15
        )
        
        assert "percentile" in result
        assert "color" in result
        assert "description" in result


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""
    
    def test_none_values_profile_strength(self):
        result = calculate_profile_strength(
            resume_text="",
            skills=[],
            years_exp=None,
            ats_score=0,
            degree=None
        )
        
        assert result["score"] >= 0
        assert "breakdown" in result
    
    def test_empty_skill_gaps(self):
        result = analyze_skill_gaps([], [])
        
        assert result["total_unique_gaps"] == 0
        assert len(result["critical_gaps"]) == 0
    
    def test_extreme_profile_values(self):
        result = calculate_profile_strength(
            resume_text=" ".join(["word"] * 10000),  # Very long
            skills=["Python"] * 100,  # Many duplicate skills
            years_exp=50,  # Very experienced
            ats_score=100,  # Perfect ATS
            degree="PhD"
        )
        
        assert result["score"] <= 100  # Should cap at 100
        assert result["percentage"] <= 100
    
    def test_market_insights_no_skills(self):
        result = get_market_insights(None, [])
        
        assert "demand_level" in result
        assert "trending_skills" in result


class TestDataIntegrity:
    """Tests for data integrity and consistency."""
    
    def test_profile_strength_sum(self):
        result = calculate_profile_strength(
            resume_text=" ".join(["word"] * 500),
            skills=["Python", "Java", "SQL"],
            years_exp=5,
            ats_score=75,
            degree="Bachelor"
        )
        
        # Sum of breakdown should equal total score
        breakdown = result["breakdown"]
        total_from_breakdown = sum(
            comp["score"] for comp in breakdown.values()
        )
        assert total_from_breakdown == result["score"]
    
    def test_roadmap_timeline_consistency(self):
        profile_data = {
            "percentage": 70,
            "breakdown": {
                "ats_compatibility": {"percentage": 70, "score": 20, "max": 30},
                "skills_breadth": {"count": 10, "score": 20, "max": 25},
                "experience": {"years": 5, "score": 16, "max": 20}
            }
        }
        skill_gaps = {"critical_gaps": [], "important_gaps": []}
        market_insights = {"trending_skills": []}
        
        roadmap = generate_improvement_roadmap(profile_data, skill_gaps, market_insights)
        
        # Timelines should follow logical order
        timeline_order = {
            "Immediate": 0,
            "0-1 month": 1,
            "1-3 months": 2,
            "3-6 months": 3
        }
        
        prev_order = -1
        for item in roadmap:
            timeline = item["timeline"]
            # Extract the timeline key
            current_order = min((timeline_order.get(key, 999) 
                               for key in timeline_order 
                               if key in timeline), default=999)
            assert current_order >= prev_order or current_order == 999
            prev_order = current_order if current_order != 999 else prev_order


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

