import re


def main(resume, jd):
    def error_result(message):
        return {
            "matched_skills": [],
            "missing_skills": [],
            "skill_score": 0.0,
            "experience_score": 0.0,
            "education_score": 0.0,
            "total_score": 0.0,
            "match_level": "",
            "success": False,
            "error_message": message
        }

    def parse_experience_years(value):
        if isinstance(value, bool) or value is None:
            return None

        if isinstance(value, (int, float)):
            number = float(value)
        elif isinstance(value, str):
            value = value.strip()

            if value == "":
                return None

            try:
                number = float(value)
            except ValueError:
                return None
        else:
            return None

        if number != number:
            return None

        if number == float("inf") or number == float("-inf"):
            return None

        if number < 0:
            return None

        return number

    def clean_skills(skills):
        cleaned_skills = []
        normalized_skills = []
        seen_skills = set()

        for skill in skills:
            if not isinstance(skill, str):
                return None, None

            cleaned_skill = skill.strip()

            if cleaned_skill == "":
                continue

            normalized_skill = cleaned_skill.lower()

            if normalized_skill not in seen_skills:
                cleaned_skills.append(cleaned_skill)
                normalized_skills.append(normalized_skill)
                seen_skills.add(normalized_skill)

        return cleaned_skills, normalized_skills

    def find_education_levels(value):
        if value is None:
            return []

        if not isinstance(value, str):
            return None

        text = value.strip().lower()

        if text == "":
            return []

        text = text.replace("’", "'").replace("‘", "'")

        education_patterns = {
            1: [
                r"\bhigh[\s-]*school\b"
            ],
            2: [
                r"\bassociate(?:'s)?\b"
            ],
            3: [
                r"\bbachelor(?:'s)?\b"
            ],
            4: [
                r"\bmaster(?:'s)?\b"
            ],
            5: [
                r"\bph\.?\s*d\.?\b",
                r"\bdoctorate\b",
                r"\bdoctoral\b"
            ]
        }

        detected_levels = []

        for level, patterns in education_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    detected_levels.append(level)
                    break

        return detected_levels

    def jd_has_no_required_education(value):
        if value is None:
            return True

        if not isinstance(value, str):
            return False

        text = value.strip().lower()
        text = text.replace("’", "'").replace("‘", "'")

        if text == "":
            return True

        no_requirement_patterns = [
            r"\bno\s+(?:formal\s+)?education\s+required\b",
            r"\bno\s+degree\s+required\b",
            r"\beducation\s+(?:is\s+)?not\s+required\b",
            r"\bdegree\s+(?:is\s+)?not\s+required\b",
            r"\bnot\s+required\b"
        ]

        for pattern in no_requirement_patterns:
            if re.search(pattern, text):
                return True

        return False

    if not isinstance(resume, dict) or not isinstance(jd, dict):
        return error_result(
            "输入格式错误：简历或岗位分析结果不是 Object。"
        )

    resume_skills = resume.get("skills", [])
    jd_skills = jd.get("skills", [])

    if not isinstance(resume_skills, list):
        return error_result(
            "简历 skills 字段格式错误，应为 Array。"
        )

    if not isinstance(jd_skills, list):
        return error_result(
            "岗位描述 skills 字段格式错误，应为 Array。"
        )

    cleaned_resume_skills, normalized_resume_skills = clean_skills(
        resume_skills
    )

    if cleaned_resume_skills is None:
        return error_result(
            "简历 skills 数组中的每一项都必须是文本。"
        )

    cleaned_jd_skills, normalized_jd_skills = clean_skills(
        jd_skills
    )

    if cleaned_jd_skills is None:
        return error_result(
            "岗位描述 skills 数组中的每一项都必须是文本。"
        )

    if len(cleaned_resume_skills) == 0:
        return error_result(
            "简历中没有提取到有效技能，请补充专业技能或项目技术信息。"
        )

    if len(cleaned_jd_skills) == 0:
        return error_result(
            "岗位描述中没有提取到技能要求，请上传包含岗位要求的 JD。"
        )

    resume_years = parse_experience_years(
        resume.get("experience_years", 0)
    )

    if resume_years is None:
        return error_result(
            "简历 experience_years 字段格式错误，应为非负数字。"
        )

    jd_years = parse_experience_years(
        jd.get("experience_years", 0)
    )

    if jd_years is None:
        return error_result(
            "岗位描述 experience_years 字段格式错误，应为非负数字。"
        )

    resume_education = resume.get("education")
    jd_education = jd.get("education")

    if resume_education is not None and not isinstance(
        resume_education,
        str
    ):
        return error_result(
            "简历 education 字段格式错误，应为 String 或 null。"
        )

    if jd_education is not None and not isinstance(
        jd_education,
        str
    ):
        return error_result(
            "岗位描述 education 字段格式错误，应为 String 或 null。"
        )

    resume_education_levels = find_education_levels(
        resume_education
    )

    if resume_education_levels is None:
        return error_result(
            "简历 education 字段格式错误，应为 String 或 null。"
        )

    resume_education_has_content = (
        isinstance(resume_education, str)
        and resume_education.strip() != ""
    )

    if (
        resume_education_has_content
        and len(resume_education_levels) == 0
    ):
        return error_result(
            "简历 education 有内容，但无法识别学历等级。"
            "请确保内容包含 high school、associate、bachelor、"
            "master、PhD、doctorate 或 doctoral。"
        )

    jd_education_levels = find_education_levels(
        jd_education
    )

    if jd_education_levels is None:
        return error_result(
            "岗位描述 education 字段格式错误，应为 String 或 null。"
        )

    resume_skill_set = set(normalized_resume_skills)

    matched_skills = []
    missing_skills = []

    for index, normalized_skill in enumerate(normalized_jd_skills):
        original_skill = cleaned_jd_skills[index]

        if normalized_skill in resume_skill_set:
            matched_skills.append(original_skill)
        else:
            missing_skills.append(original_skill)

    skill_score = (
        len(matched_skills) / len(cleaned_jd_skills) * 30
    )

    if jd_years <= 0:
        experience_score = 40
    elif resume_years >= jd_years:
        experience_score = 40
    else:
        experience_score = resume_years / jd_years * 40

    if jd_has_no_required_education(jd_education):
        education_score = 20
    elif len(jd_education_levels) == 0:
        education_score = 20
    elif len(resume_education_levels) == 0:
        education_score = 0
    else:
        resume_education_level = max(resume_education_levels)
        jd_required_education_level = min(jd_education_levels)

        if resume_education_level >= jd_required_education_level:
            education_score = 20
        else:
            education_score = 0

    skill_score = min(max(skill_score, 0), 30)
    experience_score = min(max(experience_score, 0), 40)
    education_score = min(max(education_score, 0), 20)
    total_score = skill_score + experience_score + education_score

    if total_score >= 80:
        match_level = "High"
    elif total_score >= 60:
        match_level = "Medium"
    else:
        match_level = "Low"

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_score": round(skill_score, 2),
        "experience_score": round(experience_score, 2),
        "education_score": float(education_score),
        "total_score": round(total_score, 2),
        "match_level": match_level,
        "success": True,
        "error_message": ""
    }
