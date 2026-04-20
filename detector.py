import re

SQLI_PATTERNS = [
    (r"(?i)\bor\b\s+1=1", "Tautology Attack", "High"),
    (r"(?i)'\s*or\s*'1'='1", "Login Bypass", "High"),
    (r'(?i)"\s*or\s*""="', "Login Bypass", "High"),
    (r"(?i)\bunion\b.*\bselect\b", "Union-Based Injection", "High"),
    (r"(?i)--", "SQL Comment Injection", "Medium"),
    (r"(?i)#", "SQL Comment Injection", "Medium"),
    (r"(?i);\s*(drop|delete|insert|update)", "Stacked Query", "High"),
    (r"(?i)\binformation_schema\b", "Schema Enumeration", "High"),
    (r"(?i)\bsleep\s*\(", "Time-Based Injection", "High"),
    (r"(?i)\bbenchmark\s*\(", "Time-Based Injection", "High"),
]

def detect_sqli(input_text):
    findings = []
    score = 0

    for pattern, attack_type, severity in SQLI_PATTERNS:
        if re.search(pattern, input_text):
            findings.append({
                "attack_type": attack_type,
                "severity": severity,
                "pattern": pattern
            })

            if severity == "High":
                score += 5
            elif severity == "Medium":
                score += 3
            else:
                score += 1

    return {
        "is_attack": score >= 3,
        "score": score,
        "findings": findings
    }