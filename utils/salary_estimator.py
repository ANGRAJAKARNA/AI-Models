"""
Salary Estimation Module.

Estimates salary ranges based on skills, experience, domain, and location.
"""

from typing import Dict, List, Optional


# Base salary by years of experience (USD, annual)
EXPERIENCE_SALARY_MAP = {
    0: {"min": 45000, "median": 55000, "max": 70000},      # Entry level
    1: {"min": 55000, "median": 65000, "max": 80000},      # 1 year
    2: {"min": 60000, "median": 72000, "max": 90000},      # 2 years
    3: {"min": 70000, "median": 85000, "max": 105000},     # 3 years
    4: {"min": 75000, "median": 92000, "max": 115000},     # 4 years
    5: {"min": 85000, "median": 102000, "max": 130000},    # 5 years
    7: {"min": 95000, "median": 118000, "max": 150000},    # 7 years
    10: {"min": 110000, "median": 140000, "max": 180000},  # 10 years
    15: {"min": 130000, "median": 170000, "max": 220000},  # 15+ years
}

# High-demand skill multipliers
SKILL_MULTIPLIERS = {
    # AI/ML Skills (highest demand)
    "machine learning": 1.35,
    "deep learning": 1.35,
    "artificial intelligence": 1.35,
    "ai": 1.30,
    "neural networks": 1.30,
    "nlp": 1.30,
    "computer vision": 1.30,
    "tensorflow": 1.25,
    "pytorch": 1.25,
    "data science": 1.25,
    
    # Cloud & DevOps
    "aws": 1.25,
    "azure": 1.25,
    "gcp": 1.25,
    "google cloud": 1.25,
    "kubernetes": 1.25,
    "docker": 1.20,
    "terraform": 1.20,
    "devops": 1.20,
    "ci/cd": 1.15,
    
    # Modern Development
    "react": 1.18,
    "node.js": 1.18,
    "golang": 1.20,
    "rust": 1.22,
    "typescript": 1.15,
    "graphql": 1.15,
    "microservices": 1.18,
    
    # Data Engineering
    "spark": 1.25,
    "hadoop": 1.20,
    "kafka": 1.22,
    "airflow": 1.20,
    "etl": 1.15,
    "data engineering": 1.25,
    
    # Blockchain & Web3
    "blockchain": 1.30,
    "solidity": 1.28,
    "web3": 1.25,
    "smart contracts": 1.25,
    
    # Security
    "cybersecurity": 1.25,
    "penetration testing": 1.22,
    "security": 1.15,
    
    # General Tech
    "python": 1.12,
    "java": 1.10,
    "sql": 1.08,
    "javascript": 1.10,
}

# Domain-specific salary adjustments (multiplier)
DOMAIN_ADJUSTMENTS = {
    "IT": 1.10,
    "Finance": 1.08,
    "Medical": 1.12,
    "Healthcare": 1.10,
    "Engineering": 1.08,
    "Data Science": 1.15,
    "Marketing": 1.00,
    "Sales": 1.05,
    "HR": 0.95,
    "Administration": 0.90,
    "Support": 0.92,
    "Operations": 1.00,
}

# Location adjustments (multiplier - US cities)
LOCATION_ADJUSTMENTS = {
    "US": 1.0,  # National average
    "San Francisco": 1.45,
    "New York": 1.35,
    "Seattle": 1.30,
    "Boston": 1.25,
    "Austin": 1.15,
    "Denver": 1.10,
    "Chicago": 1.10,
    "Los Angeles": 1.20,
    "Remote": 1.05,
}


def get_experience_baseline(years_exp: Optional[int]) -> Dict[str, int]:
    """
    Get baseline salary for experience level.
    
    Args:
        years_exp: Years of experience (None for entry level)
        
    Returns:
        Dictionary with min, median, max salary
    """
    if years_exp is None or years_exp < 0:
        years_exp = 0
    
    # Find closest experience bracket
    exp_brackets = sorted(EXPERIENCE_SALARY_MAP.keys())
    
    # If experience exceeds highest bracket, use highest
    if years_exp >= exp_brackets[-1]:
        return EXPERIENCE_SALARY_MAP[exp_brackets[-1]].copy()
    
    # Find the appropriate bracket
    for bracket in exp_brackets:
        if years_exp <= bracket:
            return EXPERIENCE_SALARY_MAP[bracket].copy()
    
    return EXPERIENCE_SALARY_MAP[0].copy()


def get_skill_multipliers(skills: List[str]) -> tuple[float, List[str]]:
    """
    Calculate skill-based salary multiplier.
    
    Args:
        skills: List of extracted skills
        
    Returns:
        Tuple of (multiplier, list of high-value skills found)
    """
    max_multiplier = 1.0
    high_value_skills = []
    
    skills_lower = [s.lower() for s in skills]
    
    for skill_name, multiplier in SKILL_MULTIPLIERS.items():
        # Check if skill is in the resume
        if any(skill_name in skill_lower for skill_lower in skills_lower):
            if multiplier > max_multiplier:
                max_multiplier = multiplier
                high_value_skills.append(skill_name.title())
            elif multiplier == max_multiplier and skill_name.title() not in high_value_skills:
                high_value_skills.append(skill_name.title())
    
    # Cap the multiplier at a reasonable level
    max_multiplier = min(max_multiplier, 1.5)
    
    return max_multiplier, high_value_skills[:5]  # Return top 5


def get_domain_adjustment(domain: Optional[str]) -> tuple[float, str]:
    """
    Get domain-specific salary adjustment.
    
    Args:
        domain: Career domain/field
        
    Returns:
        Tuple of (adjustment multiplier, domain name)
    """
    if not domain:
        return 1.0, "General"
    
    # Try exact match first
    if domain in DOMAIN_ADJUSTMENTS:
        return DOMAIN_ADJUSTMENTS[domain], domain
    
    # Try partial match
    domain_lower = domain.lower()
    for key in DOMAIN_ADJUSTMENTS:
        if key.lower() in domain_lower or domain_lower in key.lower():
            return DOMAIN_ADJUSTMENTS[key], key
    
    return 1.0, domain


def get_location_adjustment(location: str = "US") -> tuple[float, str]:
    """
    Get location-based salary adjustment.
    
    Args:
        location: City or country name
        
    Returns:
        Tuple of (adjustment multiplier, location name)
    """
    if location in LOCATION_ADJUSTMENTS:
        return LOCATION_ADJUSTMENTS[location], location
    
    # Default to US average
    return 1.0, "US (National Avg)"


def calculate_confidence(
    skills: List[str],
    years_exp: Optional[int],
    domain: Optional[str]
) -> str:
    """
    Calculate confidence level for salary estimate.
    
    Args:
        skills: List of extracted skills
        years_exp: Years of experience
        domain: Career domain
        
    Returns:
        Confidence level: "high", "medium", or "low"
    """
    confidence_score = 0
    
    # Skills available
    if len(skills) >= 10:
        confidence_score += 3
    elif len(skills) >= 5:
        confidence_score += 2
    elif len(skills) >= 1:
        confidence_score += 1
    
    # Experience data available
    if years_exp is not None and years_exp >= 0:
        confidence_score += 2
    
    # Domain identified
    if domain and domain != "General":
        confidence_score += 1
    
    # Determine confidence level
    if confidence_score >= 5:
        return "high"
    elif confidence_score >= 3:
        return "medium"
    else:
        return "low"


def estimate_salary_range(
    skills: List[str],
    years_exp: Optional[int],
    domain: Optional[str] = None,
    location: str = "US"
) -> Dict[str, any]:
    """
    Estimate salary range based on skills, experience, domain, and location.
    
    Args:
        skills: List of extracted skills
        years_exp: Years of experience (None if not detected)
        domain: Primary career domain
        location: Geographic location
        
    Returns:
        Dictionary with salary estimate details
    """
    # Get baseline salary for experience
    baseline = get_experience_baseline(years_exp)
    
    # Get skill multiplier
    skill_multiplier, high_value_skills = get_skill_multipliers(skills)
    
    # Get domain adjustment
    domain_adjustment, domain_name = get_domain_adjustment(domain)
    
    # Get location adjustment
    location_adjustment, location_name = get_location_adjustment(location)
    
    # Calculate final salary range
    total_multiplier = skill_multiplier * domain_adjustment * location_adjustment
    
    estimated_min = int(baseline["min"] * total_multiplier)
    estimated_median = int(baseline["median"] * total_multiplier)
    estimated_max = int(baseline["max"] * total_multiplier)
    
    # Calculate confidence
    confidence = calculate_confidence(skills, years_exp, domain)
    
    # Build contributing factors list
    factors = []
    
    if years_exp is not None:
        years_text = f"{years_exp} year{'s' if years_exp != 1 else ''} experience"
        factors.append(years_text)
    else:
        factors.append("Entry level")
    
    if high_value_skills:
        skill_increase = int((skill_multiplier - 1.0) * 100)
        if skill_increase > 0:
            skills_text = f"High-demand skills (+{skill_increase}%)"
            factors.append(skills_text)
    
    if domain_adjustment != 1.0:
        domain_increase = int((domain_adjustment - 1.0) * 100)
        if domain_increase > 0:
            factors.append(f"{domain_name} domain (+{domain_increase}%)")
        elif domain_increase < 0:
            factors.append(f"{domain_name} domain ({domain_increase}%)")
    
    if location_adjustment != 1.0 and location != "US":
        loc_increase = int((location_adjustment - 1.0) * 100)
        if loc_increase > 0:
            factors.append(f"{location_name} (+{loc_increase}%)")
    
    return {
        "min": estimated_min,
        "median": estimated_median,
        "max": estimated_max,
        "currency": "USD",
        "confidence": confidence,
        "factors": factors,
        "high_value_skills": high_value_skills,
        "multipliers": {
            "skill": skill_multiplier,
            "domain": domain_adjustment,
            "location": location_adjustment,
            "total": total_multiplier
        },
        "baseline": baseline
    }


def format_salary_display(salary_data: Dict[str, any]) -> str:
    """
    Format salary data for display.
    
    Args:
        salary_data: Salary estimation dictionary
        
    Returns:
        Formatted salary range string
    """
    min_sal = salary_data["min"]
    median_sal = salary_data["median"]
    max_sal = salary_data["max"]
    currency = salary_data.get("currency", "USD")
    
    # Format with thousands separator
    min_formatted = f"${min_sal:,}"
    median_formatted = f"${median_sal:,}"
    max_formatted = f"${max_sal:,}"
    
    return f"{min_formatted} - {max_formatted} {currency}"


def get_salary_insights(salary_data: Dict[str, any], domain: Optional[str]) -> List[str]:
    """
    Generate insights about the salary estimate.
    
    Args:
        salary_data: Salary estimation dictionary
        domain: Career domain
        
    Returns:
        List of insight strings
    """
    insights = []
    
    total_multiplier = salary_data["multipliers"]["total"]
    
    # High earner insight
    if total_multiplier >= 1.3:
        insights.append("💎 Your skill set commands premium compensation")
    elif total_multiplier >= 1.15:
        insights.append("📈 Your skills are in high demand")
    
    # Confidence insight
    if salary_data["confidence"] == "high":
        insights.append("✓ High confidence estimate based on comprehensive data")
    elif salary_data["confidence"] == "low":
        insights.append("⚠️ Limited data - add more skills/experience for accuracy")
    
    # Skill value insight
    if salary_data["high_value_skills"]:
        insights.append(f"🎯 Top skills: {', '.join(salary_data['high_value_skills'][:3])}")
    
    return insights

