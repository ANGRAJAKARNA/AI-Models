"""
Career Analytics Module.

Provides comprehensive analytics including profile strength, skill gaps, and market insights.
"""

from typing import Dict, List, Optional, Tuple
from collections import Counter


# High-demand skills by category (for market insights)
HIGH_DEMAND_SKILLS = {
    "AI/ML": ["machine learning", "deep learning", "tensorflow", "pytorch", "nlp", "computer vision"],
    "Cloud": ["aws", "azure", "gcp", "kubernetes", "docker", "terraform"],
    "Development": ["python", "javascript", "react", "node.js", "golang", "rust"],
    "Data": ["sql", "spark", "hadoop", "data science", "etl", "kafka"],
    "Security": ["cybersecurity", "penetration testing", "security"],
}

# Skill categories for gap analysis
SKILL_CATEGORIES = {
    "Core Technical": ["programming", "software", "development", "coding"],
    "Cloud & DevOps": ["aws", "azure", "cloud", "docker", "kubernetes", "ci/cd"],
    "Data & AI": ["data", "machine learning", "ai", "analytics", "sql"],
    "Tools & Frameworks": ["react", "angular", "django", "spring", "tensorflow"],
    "Soft Skills": ["leadership", "communication", "teamwork", "agile", "scrum"],
}


def calculate_profile_strength(
    resume_text: str,
    skills: List[str],
    years_exp: Optional[int],
    ats_score: int,
    degree: Optional[str] = None
) -> Dict[str, any]:
    """
    Calculate overall profile strength score (0-100).
    
    Args:
        resume_text: Full resume text
        skills: List of extracted skills
        years_exp: Years of experience
        ats_score: ATS compatibility score
        degree: Highest degree earned
        
    Returns:
        Dictionary with profile strength details
    """
    total_score = 0
    max_score = 100
    breakdown = {}
    
    # Component 1: ATS Score (30 points)
    ats_component = int((ats_score / 100) * 30)
    total_score += ats_component
    breakdown["ats_compatibility"] = {
        "score": ats_component,
        "max": 30,
        "percentage": ats_score
    }
    
    # Component 2: Skills Breadth (25 points)
    skill_count = len(skills)
    if skill_count >= 15:
        skill_points = 25
    elif skill_count >= 10:
        skill_points = 20
    elif skill_count >= 5:
        skill_points = 12
    else:
        skill_points = 5
    
    total_score += skill_points
    breakdown["skills_breadth"] = {
        "score": skill_points,
        "max": 25,
        "count": skill_count
    }
    
    # Component 3: Experience Level (20 points)
    if years_exp is not None and years_exp >= 0:
        if years_exp >= 10:
            exp_points = 20
        elif years_exp >= 5:
            exp_points = 16
        elif years_exp >= 3:
            exp_points = 12
        elif years_exp >= 1:
            exp_points = 8
        else:
            exp_points = 4
    else:
        exp_points = 0
    
    total_score += exp_points
    breakdown["experience"] = {
        "score": exp_points,
        "max": 20,
        "years": years_exp if years_exp is not None else 0
    }
    
    # Component 4: Education (15 points)
    education_points = 0
    if degree:
        degree_lower = degree.lower()
        if "phd" in degree_lower or "doctorate" in degree_lower:
            education_points = 15
        elif "master" in degree_lower or "mba" in degree_lower:
            education_points = 12
        elif "bachelor" in degree_lower:
            education_points = 10
        else:
            education_points = 5
    
    total_score += education_points
    breakdown["education"] = {
        "score": education_points,
        "max": 15,
        "degree": degree or "Not specified"
    }
    
    # Component 5: Resume Quality (10 points)
    word_count = len(resume_text.split())
    quality_points = 0
    
    if 400 <= word_count <= 800:
        quality_points = 10
    elif 300 <= word_count <= 1000:
        quality_points = 7
    elif 200 <= word_count <= 1500:
        quality_points = 4
    else:
        quality_points = 2
    
    total_score += quality_points
    breakdown["resume_quality"] = {
        "score": quality_points,
        "max": 10,
        "word_count": word_count
    }
    
    # Determine rating
    if total_score >= 85:
        rating = "Excellent"
        level = "Senior/Expert"
    elif total_score >= 70:
        rating = "Strong"
        level = "Mid-Senior"
    elif total_score >= 55:
        rating = "Good"
        level = "Mid-Level"
    elif total_score >= 40:
        rating = "Fair"
        level = "Junior-Mid"
    else:
        rating = "Developing"
        level = "Entry-Junior"
    
    return {
        "score": total_score,
        "max_score": max_score,
        "percentage": int((total_score / max_score) * 100),
        "rating": rating,
        "level": level,
        "breakdown": breakdown,
        "strengths": _identify_strengths(breakdown),
        "improvements": _identify_improvements(breakdown)
    }


def _identify_strengths(breakdown: Dict) -> List[str]:
    """Identify profile strengths based on component scores."""
    strengths = []
    
    ats_pct = (breakdown["ats_compatibility"]["score"] / breakdown["ats_compatibility"]["max"]) * 100
    if ats_pct >= 80:
        strengths.append("ATS-optimized resume")
    
    if breakdown["skills_breadth"]["count"] >= 12:
        strengths.append("Diverse skill set")
    
    if breakdown["experience"]["years"] >= 5:
        strengths.append("Substantial experience")
    
    if breakdown["education"]["score"] >= 12:
        strengths.append("Advanced education")
    
    return strengths if strengths else ["Building foundation"]


def _identify_improvements(breakdown: Dict) -> List[str]:
    """Identify areas for improvement."""
    improvements = []
    
    ats_pct = (breakdown["ats_compatibility"]["score"] / breakdown["ats_compatibility"]["max"]) * 100
    if ats_pct < 70:
        improvements.append("Improve ATS compatibility")
    
    if breakdown["skills_breadth"]["count"] < 8:
        improvements.append("Add more relevant skills")
    
    if breakdown["experience"]["years"] < 3:
        improvements.append("Gain more experience")
    
    if breakdown["resume_quality"]["score"] < 7:
        improvements.append("Optimize resume length and quality")
    
    return improvements if improvements else ["Keep refining"]


def analyze_skill_gaps(
    extracted_skills: List[str],
    recommended_jobs: List[Dict]
) -> Dict[str, any]:
    """
    Analyze skill gaps based on job recommendations.
    
    Args:
        extracted_skills: Skills found in resume
        recommended_jobs: List of recommended jobs with missing skills
        
    Returns:
        Dictionary with skill gap analysis
    """
    # Collect all missing skills from top jobs
    all_missing = []
    for job in recommended_jobs[:5]:  # Top 5 jobs
        all_missing.extend(job.get("missing_skills", []))
    
    # Count frequency of missing skills
    skill_frequency = Counter(all_missing)
    
    # Categorize gaps
    critical_gaps = []  # Mentioned in 3+ jobs
    important_gaps = []  # Mentioned in 2 jobs
    nice_to_have = []   # Mentioned in 1 job
    
    for skill, count in skill_frequency.most_common(15):
        if count >= 3:
            critical_gaps.append({
                "skill": skill,
                "frequency": count,
                "priority": "High",
                "impact": "Essential for top roles"
            })
        elif count >= 2:
            important_gaps.append({
                "skill": skill,
                "frequency": count,
                "priority": "Medium",
                "impact": "Valuable for advancement"
            })
        else:
            nice_to_have.append({
                "skill": skill,
                "frequency": count,
                "priority": "Low",
                "impact": "Beneficial to learn"
            })
    
    return {
        "critical_gaps": critical_gaps[:5],
        "important_gaps": important_gaps[:5],
        "nice_to_have": nice_to_have[:5],
        "total_unique_gaps": len(skill_frequency),
        "current_skill_count": len(extracted_skills)
    }


def get_market_insights(domain: Optional[str], skills: List[str]) -> Dict[str, any]:
    """
    Generate market demand insights based on domain and skills.
    
    Args:
        domain: Career domain
        skills: List of user skills
        
    Returns:
        Dictionary with market insights
    """
    # Determine market demand level
    skills_lower = [s.lower() for s in skills]
    
    # Check how many high-demand skills the user has
    high_demand_count = 0
    high_demand_categories = []
    
    for category, category_skills in HIGH_DEMAND_SKILLS.items():
        has_skill_in_category = any(
            any(hs in skill_lower for hs in category_skills)
            for skill_lower in skills_lower
        )
        if has_skill_in_category:
            high_demand_count += 1
            high_demand_categories.append(category)
    
    # Determine overall market demand
    if high_demand_count >= 3:
        demand_level = "Very High"
        demand_text = "Your skills are in extremely high demand"
        color = "#10b981"
    elif high_demand_count >= 2:
        demand_level = "High"
        demand_text = "Strong market demand for your skill set"
        color = "#00a99d"
    elif high_demand_count >= 1:
        demand_level = "Moderate"
        demand_text = "Good market opportunities available"
        color = "#f59e0b"
    else:
        demand_level = "Growing"
        demand_text = "Consider adding high-demand skills"
        color = "#64748b"
    
    # Generate trending skills recommendations
    trending = _get_trending_skills(domain, skills_lower)
    
    return {
        "demand_level": demand_level,
        "demand_text": demand_text,
        "color": color,
        "high_demand_categories": high_demand_categories,
        "trending_skills": trending,
        "insights": [
            f"You have skills in {high_demand_count} high-demand categories",
            f"Focus areas: {', '.join(high_demand_categories[:3]) if high_demand_categories else 'Core fundamentals'}"
        ]
    }


def _get_trending_skills(domain: Optional[str], user_skills: List[str]) -> List[Dict[str, str]]:
    """Get trending skills user doesn't have yet."""
    trending = []
    
    # Domain-specific trending skills
    domain_trends = {
        "IT": [
            {"skill": "Kubernetes", "reason": "Cloud-native deployments"},
            {"skill": "Terraform", "reason": "Infrastructure as Code"},
            {"skill": "GraphQL", "reason": "Modern API development"},
        ],
        "Data Science": [
            {"skill": "MLOps", "reason": "Production ML systems"},
            {"skill": "Large Language Models", "reason": "Generative AI boom"},
            {"skill": "Vector Databases", "reason": "AI applications"},
        ],
        "Finance": [
            {"skill": "Python", "reason": "Financial analysis automation"},
            {"skill": "Blockchain", "reason": "Fintech innovation"},
            {"skill": "Risk Modeling", "reason": "Advanced analytics"},
        ]
    }
    
    domain_specific = domain_trends.get(domain, [])
    
    # Filter out skills user already has
    for trend in domain_specific:
        skill_lower = trend["skill"].lower()
        if not any(skill_lower in us for us in user_skills):
            trending.append(trend)
    
    # Add general trending skills if needed
    general_trending = [
        {"skill": "AI/ML", "reason": "Transforming all industries"},
        {"skill": "Cloud Computing", "reason": "Essential infrastructure"},
        {"skill": "Data Analytics", "reason": "Data-driven decisions"},
    ]
    
    for trend in general_trending:
        skill_lower = trend["skill"].lower()
        if not any(skill_lower in us for us in user_skills) and len(trending) < 5:
            trending.append(trend)
    
    return trending[:5]


def generate_improvement_roadmap(
    profile_data: Dict,
    skill_gaps: Dict,
    market_insights: Dict
) -> List[Dict[str, str]]:
    """
    Generate a prioritized improvement roadmap.
    
    Args:
        profile_data: Profile strength analysis
        skill_gaps: Skill gap analysis
        market_insights: Market demand insights
        
    Returns:
        List of improvement recommendations with timeline
    """
    roadmap = []
    
    # Immediate improvements (0-1 month)
    if profile_data["breakdown"]["ats_compatibility"]["percentage"] < 70:
        roadmap.append({
            "timeline": "Immediate",
            "action": "Optimize resume for ATS",
            "impact": "High",
            "effort": "Low",
            "details": "Follow ATS recommendations to improve visibility"
        })
    
    if skill_gaps["critical_gaps"]:
        top_gap = skill_gaps["critical_gaps"][0]
        roadmap.append({
            "timeline": "0-1 month",
            "action": f"Learn {top_gap['skill']}",
            "impact": "High",
            "effort": "Medium",
            "details": f"Critical for {top_gap['frequency']} top job matches"
        })
    
    # Short-term improvements (1-3 months)
    if profile_data["breakdown"]["skills_breadth"]["count"] < 10:
        roadmap.append({
            "timeline": "1-3 months",
            "action": "Expand skill set",
            "impact": "Medium",
            "effort": "Medium",
            "details": f"Add {10 - profile_data['breakdown']['skills_breadth']['count']} more relevant skills"
        })
    
    if market_insights["trending_skills"]:
        trending_skill = market_insights["trending_skills"][0]
        roadmap.append({
            "timeline": "1-3 months",
            "action": f"Learn {trending_skill['skill']}",
            "impact": "Medium",
            "effort": "Medium",
            "details": trending_skill['reason']
        })
    
    # Long-term improvements (3-6 months)
    if profile_data["breakdown"]["experience"]["years"] < 3:
        roadmap.append({
            "timeline": "3-6 months",
            "action": "Build project portfolio",
            "impact": "High",
            "effort": "High",
            "details": "Demonstrate practical application of skills"
        })
    
    if skill_gaps["important_gaps"]:
        roadmap.append({
            "timeline": "3-6 months",
            "action": "Master complementary skills",
            "impact": "Medium",
            "effort": "High",
            "details": f"Focus on: {', '.join([g['skill'] for g in skill_gaps['important_gaps'][:3]])}"
        })
    
    return roadmap[:6]  # Top 6 recommendations


def calculate_competitiveness_score(
    profile_strength: int,
    market_demand: str,
    skill_count: int
) -> Dict[str, any]:
    """
    Calculate how competitive the candidate is in the job market.
    
    Args:
        profile_strength: Profile strength percentage
        market_demand: Market demand level
        skill_count: Number of skills
        
    Returns:
        Dictionary with competitiveness analysis
    """
    score = 0
    
    # Profile strength component (0-40 points)
    score += int((profile_strength / 100) * 40)
    
    # Market demand component (0-35 points)
    demand_points = {
        "Very High": 35,
        "High": 28,
        "Moderate": 20,
        "Growing": 10
    }
    score += demand_points.get(market_demand, 10)
    
    # Skill diversity component (0-25 points)
    if skill_count >= 15:
        score += 25
    elif skill_count >= 10:
        score += 18
    elif skill_count >= 5:
        score += 10
    else:
        score += 5
    
    # Determine competitiveness level
    if score >= 85:
        level = "Highly Competitive"
        description = "Top tier candidate"
        color = "#10b981"
    elif score >= 70:
        level = "Competitive"
        description = "Strong market position"
        color = "#00a99d"
    elif score >= 55:
        level = "Moderately Competitive"
        description = "Good opportunities"
        color = "#f59e0b"
    else:
        level = "Developing"
        description = "Building competitiveness"
        color = "#64748b"
    
    return {
        "score": score,
        "level": level,
        "description": description,
        "color": color,
        "percentile": f"Top {100 - score}%"
    }

