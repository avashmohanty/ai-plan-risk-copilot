"""Ground truth for the extraction benchmark. (name, duration_days, [predecessor names])."""
CASES = {
    "case1_pharma_numbered": [
        ("Validation plan", 5, []), ("Requirements spec", 8, ["Validation plan"]),
        ("Risk assessment", 4, ["Requirements spec"]),
        ("Test protocol authoring", 10, ["Requirements spec", "Risk assessment"]),
        ("QA review of protocols", 5, ["Test protocol authoring"]),
        ("Test execution", 10, ["QA review of protocols"]),
        ("Deviation resolution", 5, ["Test execution"]), ("Summary report", 3, ["Deviation resolution"]),
        ("QA release decision", 2, ["Summary report"]),
    ],
    "case2_it_named": [
        ("Kickoff meeting", 3, []), ("Vendor selection", 10, ["Kickoff meeting"]),
        ("Contract signing", 5, ["Vendor selection"]), ("Tenant setup", 4, ["Contract signing"]),
        ("SSO integration", 8, ["Tenant setup"]), ("Pilot with 100 users", 10, ["SSO integration"]),
        ("Training content", 6, ["Kickoff meeting"]),
        ("Full rollout", 15, ["Pilot with 100 users", "Training content"]),
    ],
    "case3_mixed_units": [
        ("Environment setup", 5, []), ("API design", 5, []),
        ("Build integration layer", 15, ["Environment setup", "API design"]),
        ("Data migration trial", 10, ["Build integration layer"]),
        ("Security review", 4, ["API design"]),
        ("Go-live readiness check", 2, ["Data migration trial", "Security review"]),
    ],
    "case4_hard_prose": [   # deliberately phrased so a rules parser should struggle
        ("Draft the dossier", 10, []), ("Internal review", 5, ["Draft the dossier"]),
        ("Legal sign-off", 3, []), ("Submit to the agency", 1, ["Legal sign-off"]),
        ("Late changes", 4, ["Internal review"]),
    ],
}

# Created by Avash Mohanty, 2026
