"""
ATS (Applicant Tracking System) Analyzer.

Analyzes resume compatibility with ATS systems and provides actionable recommendations.
"""

import re
from typing import Dict, List, Tuple


# Action verbs commonly sought by ATS systems
ACTION_VERBS = [
    "achieved", "adapted", "administered", "analyzed", "built", "collaborated",
    "completed", "created", "delivered", "demonstrated", "designed", "developed",
    "directed", "established", "executed", "expanded", "improved", "implemented",
    "increased", "initiated", "led", "managed", "optimized", "organized",
    "planned", "presented", "produced", "reduced", "resolved", "strengthened",
    "supervised", "trained", "transformed", "upgraded", "utilized"
]


def check_contact_info(text: str) -> Dict[str, any]:
    """
    Check for essential contact information.
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with contact info results and score
    """
    results = {
        "has_email": False,
        "has_phone": False,
        "has_linkedin": False,
        "score": 0,
        "max_score": 30,
        "issues": []
    }
    
    # Check for email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    if re.search(email_pattern, text):
        results["has_email"] = True
        results["score"] += 15
    else:
        results["issues"].append("Add professional email address")
    
    # Check for phone number
    phone_pattern = r'(\+\d{1,3}[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}'
    if re.search(phone_pattern, text):
        results["has_phone"] = True
        results["score"] += 10
    else:
        results["issues"].append("Add contact phone number")
    
    # Check for LinkedIn
    linkedin_pattern = r'linkedin\.com/in/[\w-]+'
    if re.search(linkedin_pattern, text.lower()):
        results["has_linkedin"] = True
        results["score"] += 5
    else:
        results["issues"].append("Consider adding LinkedIn profile URL")
    
    return results


def check_action_verbs(text: str) -> Dict[str, any]:
    """
    Analyze action verb usage density.
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with action verb analysis and score
    """
    text_lower = text.lower()
    
    # Count unique action verbs
    found_verbs = set()
    for verb in ACTION_VERBS:
        if re.search(r'\b' + verb + r'(ed|ing|s)?\b', text_lower):
            found_verbs.add(verb)
    
    verb_count = len(found_verbs)
    
    # Scoring: 0-5 verbs (poor), 6-10 (fair), 11-15 (good), 16+ (excellent)
    if verb_count >= 16:
        score = 25
        rating = "excellent"
    elif verb_count >= 11:
        score = 20
        rating = "good"
    elif verb_count >= 6:
        score = 12
        rating = "fair"
    else:
        score = 5
        rating = "poor"
    
    results = {
        "verb_count": verb_count,
        "found_verbs": sorted(list(found_verbs)),
        "score": score,
        "max_score": 25,
        "rating": rating,
        "issues": []
    }
    
    if verb_count < 10:
        results["issues"].append(f"Add more action verbs (found {verb_count}, aim for 15+)")
    
    return results


def check_quantifiable_achievements(text: str) -> Dict[str, any]:
    """
    Check for quantifiable achievements (numbers, percentages, metrics).
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with quantifiable achievement analysis
    """
    results = {
        "has_percentages": False,
        "has_dollar_amounts": False,
        "has_numbers": False,
        "has_metrics": False,
        "achievement_count": 0,
        "score": 0,
        "max_score": 20,
        "issues": []
    }
    
    # Check for percentages
    percentage_pattern = r'\d+%|\d+\s*percent'
    percentages = re.findall(percentage_pattern, text.lower())
    if percentages:
        results["has_percentages"] = True
        results["achievement_count"] += len(percentages)
        results["score"] += 5
    
    # Check for dollar amounts
    dollar_pattern = r'\$\d+[,\d]*[kmb]?|\d+[kmb]?\s*dollars?'
    dollars = re.findall(dollar_pattern, text.lower())
    if dollars:
        results["has_dollar_amounts"] = True
        results["achievement_count"] += len(dollars)
        results["score"] += 5
    
    # Check for achievement keywords with numbers
    metric_keywords = [
        'increased', 'decreased', 'reduced', 'improved', 'grew', 'expanded',
        'saved', 'generated', 'achieved', 'exceeded', 'boosted', 'accelerated'
    ]
    
    for keyword in metric_keywords:
        # Look for keyword followed by number within reasonable distance
        pattern = r'\b' + keyword + r'\b.{0,30}\d+'
        if re.search(pattern, text.lower()):
            results["has_metrics"] = True
            results["score"] += 2
            break
    
    # Check for general numbers (not just dates)
    number_pattern = r'(?<!\d{4})\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\b(?!\s*-\s*\d{4})'
    numbers = re.findall(number_pattern, text)
    if len(numbers) >= 5:
        results["has_numbers"] = True
        results["score"] += 8
    
    # Cap the score at max
    results["score"] = min(results["score"], results["max_score"])
    
    if results["achievement_count"] < 3:
        results["issues"].append("Add quantifiable achievements (numbers, %, $)")
    
    if not results["has_metrics"]:
        results["issues"].append("Use metrics like 'increased by 30%' or 'reduced by $50K'")
    
    return results


def check_formatting(text: str) -> Dict[str, any]:
    """
    Check resume formatting and structure.
    
    Args:
        text: Resume text content
        
    Returns:
        Dictionary with formatting analysis
    """
    results = {
        "has_sections": False,
        "appropriate_length": False,
        "no_special_chars": True,
        "score": 0,
        "max_score": 15,
        "issues": []
    }
    
    # Check for common resume sections
    section_keywords = [
        'experience', 'education', 'skills', 'work', 'employment',
        'qualifications', 'projects', 'summary'
    ]
    
    sections_found = 0
    for keyword in section_keywords:
        if re.search(r'\b' + keyword + r'\b', text.lower()):
            sections_found += 1
    
    if sections_found >= 3:
        results["has_sections"] = True
        results["score"] += 5
    else:
        results["issues"].append("Include clear sections (Experience, Education, Skills)")
    
    # Check resume length (reasonable range: 200-3000 words)
    word_count = len(text.split())
    if 200 <= word_count <= 3000:
        results["appropriate_length"] = True
        results["score"] += 5
    elif word_count < 200:
        results["issues"].append("Resume seems too short (add more details)")
    else:
        results["issues"].append("Resume may be too long (aim for 1-2 pages)")
    
    # Check for problematic special characters (that ATS might struggle with)
    problematic_chars = ['•', '●', '■', '◆', '→', '★', '✓']
    for char in problematic_chars:
        if char in text:
            results["no_special_chars"] = False
            results["score"] -= 2
            results["issues"].append("Avoid special characters/symbols (use simple bullets)")
            break
    
    if results["no_special_chars"]:
        results["score"] += 5
    
    return results


def check_skill_keywords(text: str, extracted_skills: List[str]) -> Dict[str, any]:
    """
    Analyze keyword/skill density for ATS optimization.
    
    Args:
        text: Resume text content
        extracted_skills: List of skills extracted from resume
        
    Returns:
        Dictionary with keyword density analysis
    """
    results = {
        "skill_count": len(extracted_skills),
        "keyword_density": 0.0,
        "score": 0,
        "max_score": 10,
        "issues": []
    }
    
    word_count = len(text.split())
    if word_count > 0:
        # Calculate keyword density (skills per 100 words)
        results["keyword_density"] = (len(extracted_skills) / word_count) * 100
    
    # Scoring based on number of skills
    if len(extracted_skills) >= 15:
        results["score"] = 10
    elif len(extracted_skills) >= 10:
        results["score"] = 7
    elif len(extracted_skills) >= 5:
        results["score"] = 4
    else:
        results["score"] = 2
        results["issues"].append("Add more relevant skills and keywords")
    
    if results["keyword_density"] < 2.0:
        results["issues"].append("Increase keyword density (mention key skills more)")
    
    return results


def calculate_ats_score(resume_text: str, extracted_skills: List[str]) -> Dict[str, any]:
    """
    Calculate comprehensive ATS compatibility score.
    
    Args:
        resume_text: Full resume text content
        extracted_skills: List of extracted skills from the resume
        
    Returns:
        Dictionary containing overall score, breakdown, and recommendations
    """
    # Run all checks
    contact_check = check_contact_info(resume_text)
    action_check = check_action_verbs(resume_text)
    achievement_check = check_quantifiable_achievements(resume_text)
    formatting_check = check_formatting(resume_text)
    keyword_check = check_skill_keywords(resume_text, extracted_skills)
    
    # Calculate total score
    total_score = (
        contact_check["score"] +
        action_check["score"] +
        achievement_check["score"] +
        formatting_check["score"] +
        keyword_check["score"]
    )
    
    max_possible = (
        contact_check["max_score"] +
        action_check["max_score"] +
        achievement_check["max_score"] +
        formatting_check["max_score"] +
        keyword_check["max_score"]
    )
    
    # Convert to percentage
    score_percentage = int((total_score / max_possible) * 100)
    
    # Determine rating
    if score_percentage >= 85:
        rating = "Excellent"
        color = "#10b981"  # Green
    elif score_percentage >= 70:
        rating = "Good"
        color = "#00a99d"  # Teal
    elif score_percentage >= 60:
        rating = "Fair"
        color = "#f59e0b"  # Orange
    else:
        rating = "Needs Improvement"
        color = "#ef4444"  # Red
    
    # Collect all issues/recommendations
    all_issues = []
    for check in [contact_check, action_check, achievement_check, formatting_check, keyword_check]:
        all_issues.extend(check.get("issues", []))
    
    # Generate prioritized recommendations
    recommendations = generate_ats_recommendations(
        all_issues, score_percentage, action_check, achievement_check
    )
    
    return {
        "score": score_percentage,
        "rating": rating,
        "color": color,
        "total_points": total_score,
        "max_points": max_possible,
        "breakdown": {
            "contact_info": contact_check,
            "action_verbs": action_check,
            "achievements": achievement_check,
            "formatting": formatting_check,
            "keywords": keyword_check
        },
        "recommendations": recommendations,
        "issues": all_issues
    }


def generate_ats_recommendations(
    issues: List[str],
    score: int,
    action_check: Dict,
    achievement_check: Dict
) -> List[Dict[str, str]]:
    """
    Generate prioritized, actionable recommendations.
    
    Args:
        issues: List of identified issues
        score: Overall ATS score
        action_check: Action verb check results
        achievement_check: Achievement check results
        
    Returns:
        List of recommendation dictionaries with priority and description
    """
    recommendations = []
    
    # High priority recommendations
    if score < 60:
        recommendations.append({
            "priority": "High",
            "text": "Your ATS score is low. Focus on the recommendations below to improve compatibility.",
            "icon": "🚨"
        })
    
    # Specific, prioritized recommendations
    if action_check["verb_count"] < 10:
        recommendations.append({
            "priority": "High",
            "text": f"Add {15 - action_check['verb_count']} more action verbs (achieved, developed, led, etc.)",
            "icon": "⚡"
        })
    
    if achievement_check["achievement_count"] < 3:
        recommendations.append({
            "priority": "High",
            "text": "Add quantifiable achievements with numbers, percentages, or dollar amounts",
            "icon": "📊"
        })
    
    # Add unique issues as medium priority
    for issue in set(issues):
        if not any(issue in rec["text"] for rec in recommendations):
            recommendations.append({
                "priority": "Medium",
                "text": issue,
                "icon": "💡"
            })
    
    # Positive reinforcement if score is good
    if score >= 80:
        recommendations.insert(0, {
            "priority": "Success",
            "text": "Great job! Your resume is well-optimized for ATS systems.",
            "icon": "✅"
        })
    
    return recommendations[:8]  # Limit to top 8 recommendations

