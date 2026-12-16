from decimal import Decimal


def is_eligible(profile, eligibility):
    """
    Return True only when the profile satisfies
    every structured criterion defined for a scheme.
    """

    # No structured criteria means the user does not qualify.
    if not eligibility.has_criteria:
        return False

    # 1. Age criteria
    if eligibility.min_age is not None:
        if profile.age is None or profile.age < eligibility.min_age:
            return False

    if eligibility.max_age is not None:
        if profile.age is None or profile.age > eligibility.max_age:
            return False

    # 2. Profession
    if eligibility.profession:
        if profile.profession != eligibility.profession:
            return False

    # 3. Education level
    if eligibility.education_level:
        if not profile.education:
            return False

        if profile.education.strip().lower() != eligibility.education_level.strip().lower():
            return False

    # 4. Monthly income
    if eligibility.min_monthly_income is not None:
        if profile.monthly_income is None:
            return False

        if profile.monthly_income < eligibility.min_monthly_income:
            return False

    if eligibility.max_monthly_income is not None:
        if profile.monthly_income is None:
            return False

        if profile.monthly_income > eligibility.max_monthly_income:
            return False

    # 5. Domicile requirement
    if eligibility.domicile_required:
        if not profile.domicile:
            return False

    if eligibility.required_domicile:
        if not profile.domicile:
            return False

        if profile.domicile.strip().lower() != eligibility.required_domicile.strip().lower():
            return False

    # 6. Matric percentage
    if eligibility.min_matric_percentage is not None:
        if profile.matric_percentage is None:
            return False

        if profile.matric_percentage < eligibility.min_matric_percentage:
            return False

    # 7. Intermediate percentage
    if eligibility.min_intermediate_percentage is not None:
        if profile.intermediate_percentage is None:
            return False

        if profile.intermediate_percentage < eligibility.min_intermediate_percentage:
            return False

    # 8. Current GPA
    if eligibility.min_current_gpa is not None:
        if profile.current_gpa is None or profile.gpa_scale is None:
            return False

        if eligibility.gpa_scale is None:
            return False

        if Decimal(str(profile.gpa_scale)) != Decimal(str(eligibility.gpa_scale)):
            return False

        if profile.current_gpa < eligibility.min_current_gpa:
            return False

    return True


def profile_qualifies_for_scheme(profile, scheme):
    """
    A scheme qualifies only when it has eligibility criteria
    and all its configured eligibility records pass.
    """

    rules = list(scheme.eligibility_rules.all())

    if not rules:
        return False

    # Every configured rule must pass.
    for rule in rules:
        if not is_eligible(profile, rule):
            return False

    return True