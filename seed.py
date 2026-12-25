"""Idempotent database seed populated with Binisa Giri's experience and coursework."""

from __future__ import annotations

import json

from auth import hash_password
from config import ADMIN_PASSWORD, ADMIN_USERNAME
from db import Database, utc_now


def seed_database(db: Database) -> None:
    """Create schema and seed initial records only when tables are empty."""
    db.init_schema()
    now = utc_now()

    with db.connect() as conn:
        # Admin user (ensure default admin exists)
        if not conn.execute(
            "SELECT 1 FROM admins WHERE username = ?", (ADMIN_USERNAME,)
        ).fetchone():
            conn.execute(
                "INSERT INTO admins (username, password_hash, created_at) VALUES (?, ?, ?)",
                (ADMIN_USERNAME, hash_password(ADMIN_PASSWORD), now),
            )

        # Profile
        if not conn.execute("SELECT 1 FROM profile WHERE id = 1").fetchone():
            conn.execute(
                """
                INSERT INTO profile (
                    id, full_name, initials, headline, tagline, bio,
                    availability, location, email, github_url, linkedin_url,
                    university, degree, graduation, gpa, credits_earned, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    1,
                    "Binisa Giri",
                    "BG",
                    "MLOps, Machine Learning & Software Engineering",
                    "Building production ML infrastructure, equitable AI evaluation pipelines, and reliable full-stack systems.",
                    (
                        "I'm a Computer Science student at Morgan State University (GPA 3.915/4.0, 3x Dean's List) "
                        "focused on shipping ML models reliably into production and evaluating them responsibly. "
                        "Most recently I interned on Medtronic's MLOps team, cutting cardiac arrhythmia container "
                        "sizes by 84% on AWS SageMaker and hardening CI/CD release pipelines across U.S. and EU "
                        "regions. At Morgan's Center for Equitable AI and Machine Learning Systems (CEAMLS), I "
                        "validate distributed OpenShift/Ray clusters and benchmark transformer models for safety, "
                        "bias, and abuse detection."
                    ),
                    "Open to 2027 New Grad & Internship Roles",
                    "Baltimore, MD",
                    "binisagiri0@gmail.com",
                    "https://github.com/beaniegiri",
                    "https://www.linkedin.com/in/binisagiri",
                    "Morgan State University",
                    "B.S. in Computer Science",
                    "Expected December 2027",
                    "3.915",
                    83,
                    now,
                ),
            )

        # Technical skills
        if conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
            skills = [
                # Languages
                ("Languages", "Python", "all", 1),
                ("Languages", "SQL", "software", 2),
                ("Languages", "C++", "software", 3),
                ("Languages", "JavaScript", "software", 4),
                ("Languages", "C", "software", 5),
                ("Languages", "C#", "software", 6),
                ("Languages", "Bash", "mlops", 7),
                ("Languages", "PowerShell", "mlops", 8),
                ("Languages", "HTML / CSS", "software", 9),
                # ML & NLP
                ("ML & AI Research", "PyTorch", "ml-research", 10),
                ("ML & AI Research", "TensorFlow / Keras", "ml-research", 11),
                ("ML & AI Research", "ONNX", "mlops", 12),
                ("ML & AI Research", "Hugging Face", "ml-research", 13),
                ("ML & AI Research", "scikit-learn", "ml-research", 14),
                ("ML & AI Research", "pandas & NumPy", "ml-research", 15),
                ("ML & AI Research", "NLP & Embeddings", "ml-research", 16),
                ("ML & AI Research", "Matplotlib", "ml-research", 17),
                # Cloud & MLOps
                ("Cloud & MLOps", "AWS SageMaker", "mlops", 20),
                ("Cloud & MLOps", "Amazon ECR", "mlops", 21),
                ("Cloud & MLOps", "CloudWatch", "mlops", 22),
                ("Cloud & MLOps", "Docker", "mlops", 23),
                ("Cloud & MLOps", "Kubernetes", "mlops", 24),
                ("Cloud & MLOps", "OpenShift", "mlops", 25),
                ("Cloud & MLOps", "Ray & Kueue", "mlops", 26),
                ("Cloud & MLOps", "GitHub Actions", "mlops", 27),
                ("Cloud & MLOps", "JFrog & release-please", "mlops", 28),
                ("Cloud & MLOps", "GCP & Azure", "mlops", 29),
                ("Cloud & MLOps", "Linux", "mlops", 30),
                # Systems & Dev
                ("Systems & Developer Tools", "FastAPI", "software", 40),
                ("Systems & Developer Tools", "REST APIs", "software", 41),
                ("Systems & Developer Tools", "PostgreSQL", "software", 42),
                ("Systems & Developer Tools", "ELK Stack", "mlops", 43),
                ("Systems & Developer Tools", "Git", "software", 44),
                ("Systems & Developer Tools", "Unity", "software", 45),
                ("Systems & Developer Tools", "S3-Compatible Storage", "mlops", 46),
                ("Systems & Developer Tools", "JSON Pipelines", "software", 47),
            ]
            conn.executemany(
                "INSERT INTO skills (group_name, name, category, sort_order) VALUES (?, ?, ?, ?)",
                skills,
            )

        # Experience
        if conn.execute("SELECT COUNT(*) FROM experiences").fetchone()[0] == 0:
            experiences = [
                (
                    "Medtronic",
                    "Software Engineering Intern (MLOps)",
                    "Cardiac Rhythm & Diagnostics ML Platform",
                    "June 2026 – August 2026",
                    "Mounds View, MN",
                    "mlops",
                    json.dumps(
                        [
                            "Built custom Docker inference images for three cardiac arrhythmia models (AT, AF, and Asystole) deployed on AWS SageMaker across U.S. and European production regions, reducing container size by 84% (6.43 GB → 1.04 GB) and deployment time by 20%.",
                            "Ran an AWS SageMaker SDK v3 proof-of-concept comparing PyTorch and ONNX serving; identified and documented an ONNX compatibility issue that guided the team toward custom containers and reduced vendor lock-in.",
                            "Restored end-to-end request tracing in CloudWatch and ELK by fixing a dropped CorrelationId bug inside the inference service; verified locally and on live production SageMaker endpoints.",
                            "Hardened CI/CD release workflows (GitHub Actions + release-please) to test Docker inference images before promotion to Amazon ECR and JFrog, and moved base-image authentication settings into configuration.",
                        ]
                    ),
                    json.dumps(
                        [
                            {"label": "Image size", "value": "-84%"},
                            {"label": "Deploy time", "value": "-20%"},
                            {"label": "Regions", "value": "US & EU"},
                        ]
                    ),
                    1,
                ),
                (
                    "Morgan State University · CEAMLS",
                    "Undergraduate Research Assistant",
                    "Center for Equitable AI & Machine Learning Systems (DEPA Lab)",
                    "January 2025 – Present",
                    "Baltimore, MD",
                    "ml-research",
                    json.dumps(
                        [
                            "Validated a three-node Ray cluster on OpenShift with Kueue job admission, GPU resource quota enforcement, cross-project access restrictions, PostgreSQL workloads, SSH transfers, and S3-compatible object storage.",
                            "Trained a Random Forest classifier, stored model artifacts in S3-compatible object storage, and deployed it end-to-end to validate the lab's distributed ML platform workflow.",
                            "Benchmarked RoBERTa, DistilBERT, VADER, and TextBlob for sentiment analysis using per-class F1 scores to uncover neutral-text failures, and contributed to a 3-person audit of 129 sentences for demographic bias false positives.",
                            "Built an automated Python pipeline to extract flagged abusive passages from multi-page documents and output structured JSON reports with abuse categories, excerpts, and confidence scores.",
                            "Evaluated Claude Code through a university-hosted LLM gateway in interactive and CLI workflows, isolating an automated-approval compatibility failure despite successful inference.",
                        ]
                    ),
                    json.dumps(
                        [
                            {"label": "Ray cluster", "value": "3 nodes"},
                            {"label": "Bias audit", "value": "129 rows"},
                            {"label": "Papers", "value": "3 studies"},
                        ]
                    ),
                    2,
                ),
            ]
            conn.executemany(
                """
                INSERT INTO experiences (
                    organization, role, subtitle, date_range, location,
                    category, highlights_json, metrics_json, sort_order
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                experiences,
            )

        # Projects
        if conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
            projects = [
                (
                    "cybershield",
                    "CyberShield",
                    "Context-Aware Social Media Moderation Platform",
                    "software",
                    "Full-stack abusive language detection and moderation system backed by a $1,500 CreativeEdge Mini-Grant, combining REST endpoints, an interactive review interface, and NLP/graph modeling.",
                    json.dumps(
                        [
                            "Secured a $1,500 CreativeEdge Mini-Grant to build context-aware abuse detection for threaded social media conversations.",
                            "Engineered FastAPI REST endpoints and a JavaScript web UI for flagging comments, reviewing moderation reports, and visualizing user interaction graphs.",
                            "Audited 27,494 records across 1,395 conversation threads to resolve missing metadata and broken reply links prior to model benchmarking.",
                            "In preliminary experiments, a text-embedding MLP achieved 0.455 macro-F1 vs. 0.446 for RoBERTa and 0.431 for GraphSAGE.",
                        ]
                    ),
                    json.dumps(["Python", "FastAPI", "JavaScript", "RoBERTa", "GraphSAGE", "NLP"]),
                    "0.455 Macro-F1 · 27.5k records",
                    "$1,500 Mini-Grant",
                    "https://github.com/beaniegiri",
                    "",
                    1,
                    1,
                ),
                (
                    "cardiac-ml-containers",
                    "Cardiac ML Inference Containers",
                    "AWS SageMaker Production Container Optimization & Tracing",
                    "mlops",
                    "Lean custom Docker inference containers and CI/CD release gates built during my Medtronic internship for three cardiac arrhythmia models (AT, AF, and Asystole) serving U.S. and EU endpoints.",
                    json.dumps(
                        [
                            "Shrank custom inference image footprint from 6.43 GB down to 1.04 GB (84% reduction), cutting image-pull latency and speeding deployments by 20%.",
                            "Evaluated PyTorch vs. ONNX serving on SageMaker SDK v3 and documented an ONNX compatibility blocker that informed the team's container strategy.",
                            "Preserved CorrelationId headers across inference workers to restore full end-to-end request tracing in CloudWatch and ELK.",
                            "Reordered GitHub Actions + release-please jobs so every image passes automated inference tests before promotion to Amazon ECR and JFrog.",
                        ]
                    ),
                    json.dumps(["Docker", "AWS SageMaker", "ECR", "CloudWatch", "ELK", "GitHub Actions", "JFrog"]),
                    "6.43 GB → 1.04 GB (-84%)",
                    "Medtronic Intern",
                    "",
                    "",
                    1,
                    2,
                ),
                (
                    "prism-ai-detection",
                    "PRISM",
                    "AI-Generated Text Detection Evaluation Suite",
                    "ml-research",
                    "Standardized evaluation pipeline comparing AI-generated text detectors across DeepSpeak v2 transcripts and the BEEMO benchmark to uncover hidden per-class errors.",
                    json.dumps(
                        [
                            "Prepared DeepSpeak v2 transcripts for PirateXX and Desklib and standardized per-sample predictions and confidence scores for fair cross-detector comparison.",
                            "Evaluated detection performance on BEEMO using ROC-AUC alongside separate human and AI accuracy metrics to surface blind spots masked by aggregate scores.",
                            "Audited pretrained model identifiers, weights, and decision thresholds across Git revisions to guarantee reproducible inference settings during integration.",
                        ]
                    ),
                    json.dumps(["PyTorch", "Hugging Face", "pandas", "ROC-AUC", "Git"]),
                    "Cross-detector audit",
                    "Research",
                    "https://github.com/beaniegiri",
                    "",
                    1,
                    3,
                ),
                (
                    "accessibility-bias-bounty",
                    "Adaptive Accessibility AI",
                    "1st Place — Humane Intelligence Bias Bounty Challenge 4",
                    "ml-research",
                    "Award-winning AI accessibility prototype designed for neurodivergent users to reduce sensory overload and improve reading comprehension.",
                    json.dumps(
                        [
                            "Led product and interaction design for an AI prototype focused on reducing cognitive and sensory friction for neurodivergent readers.",
                            "Collaborated with a multidisciplinary research team to evaluate inclusive interaction patterns and adaptive presentation strategies.",
                            "Earned 1st Place overall out of competing teams in the 2026 Bias Bounty Challenge 4: Accessibility.",
                        ]
                    ),
                    json.dumps(["AI Design", "Accessibility", "NLP", "Prototyping", "UX Research"]),
                    "1st Place Overall",
                    "1st Place · 2026",
                    "",
                    "",
                    1,
                    4,
                ),
                (
                    "openshift-ray-platform",
                    "OpenShift Ray ML Platform",
                    "Distributed Cluster, Quota & Storage Validation",
                    "mlops",
                    "End-to-end validation of a distributed machine learning platform built on OpenShift, Ray, Kueue, and S3-compatible object storage at Morgan State's DEPA Lab.",
                    json.dumps(
                        [
                            "Validated a 3-node Ray cluster on OpenShift and confirmed Kueue properly admitted distributed training workloads.",
                            "Tested cross-project access restrictions and verified GPU quota policies actively denied requests exceeding project limits.",
                            "Trained a Random Forest classifier, persisted artifacts to S3-compatible storage via AWS CLI, and verified PostgreSQL workloads, SSH transfers, and resource cleanup.",
                        ]
                    ),
                    json.dumps(["OpenShift", "Kubernetes", "Ray", "Kueue", "AWS CLI", "PostgreSQL"]),
                    "3-node Ray cluster",
                    "CEAMLS Lab",
                    "",
                    "",
                    0,
                    5,
                ),
                (
                    "the-last-lock",
                    "The Last Lock",
                    "3D Horror-Survival Game · COSC 332",
                    "software",
                    "3D horror-survival game built in Unity 6 and C# with modular object-oriented architecture, enemy wave AI, event-driven progression, and spatial audio.",
                    json.dumps(
                        [
                            "Developed a 3D horror-survival game using Unity 6 and C#, incorporating third-person controls, projectile-based combat, and interactive environments.",
                            "Designed enemy AI, dynamic spawning, progressive difficulty, and wave-based gameplay using modular, object-oriented architecture.",
                            "Built player health, scoring, power-up mechanics, and key-based progression systems with event-driven interactions and collision detection.",
                            "Integrated interactive UI, particle effects, spatial audio, and conducted gameplay testing and debugging across mechanics, physics, and state management.",
                        ]
                    ),
                    json.dumps(["Unity 6", "C#", "OOP", "Game Development"]),
                    "3D Survival · Wave AI",
                    "COSC 332 · Project 1",
                    "https://cloud.unity.com/organizations/2476034889143/projects/36e425ef-82c8-4d1e-9229-100dc41cfc56/settings/members",
                    "",
                    1,
                    6,
                ),
                (
                    "the-final-clue",
                    "The Final Clue",
                    "AI-Powered 3D Mystery Game · COSC 332",
                    "software",
                    "Two-level interactive detective game built in Unity 6 and C# featuring a local LLM-powered conversational NPC via Ollama (Llama 3.2) with deterministic offline fallback.",
                    json.dumps(
                        [
                            "Co-developed a two-level interactive detective game with 15 modular C# scripts supporting player movement, puzzle mechanics, evidence management, and dynamic UI.",
                            "Integrated a local LLM-powered conversational NPC using REST APIs, JSON serialization, context-aware prompting, and a deterministic offline fallback mechanism.",
                            "Implemented interactive investigation systems, evidence visualization, power-ups, and decision-based gameplay, validated through playtesting and debugging.",
                        ]
                    ),
                    json.dumps(["Unity 6", "C#", "Ollama", "Llama 3.2", "Git"]),
                    "15 C# scripts · Local LLM",
                    "COSC 332 · Project 2",
                    "https://cloud.unity.com/organizations/2476034889143/projects/3844389c-1d85-40e9-98a0-4a5d6e265201",
                    "",
                    1,
                    7,
                ),
                (
                    "ai-agent-gateway",
                    "AI Agent Gateway Evaluation",
                    "University-Hosted LLM Gateway Integration",
                    "mlops",
                    "Integration and reliability audit configuring agentic coding workflows against an internally hosted university LLM gateway.",
                    json.dumps(
                        [
                            "Configured Claude Code across PowerShell, interactive, and CLI environments to route requests through a university-hosted model gateway.",
                            "Verified end-to-end code generation and isolated a compatibility failure affecting automated approvals despite successful model inference.",
                        ]
                    ),
                    json.dumps(["Claude Code", "PowerShell", "LLM Gateway", "CLI Workflows"]),
                    "Approval bug isolated",
                    "",
                    "",
                    "",
                    0,
                    8,
                ),
            ]
            conn.executemany(
                """
                INSERT INTO projects (
                    slug, title, subtitle, category, summary,
                    highlights_json, tech_stack_json, impact_metric,
                    award_badge, repo_url, demo_url, featured,
                    sort_order, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [(*p, now, now) for p in projects],
            )

        # Publications
        if conn.execute("SELECT COUNT(*) FROM publications").fetchone()[0] == 0:
            pubs = [
                (
                    "Breaking the Guardrails: A Comprehensive Jailbreak Vulnerability Assessment of Local Large Language Models",
                    "Research Paper",
                    "Adversarial robustness & local LLM safety evaluation",
                    "2026",
                    json.dumps(["LLM Safety", "Red Teaming", "Local Models"]),
                    1,
                ),
                (
                    "Invisible Risks: Evaluating LLM Safety Disparities Across Dialects and Low-Resource Languages",
                    "Research Paper",
                    "Cross-dialect & multilingual safety equity study",
                    "2026",
                    json.dumps(["Fairness", "Multilingual NLP", "AI Ethics"]),
                    2,
                ),
                (
                    "Evaluating Sentiment Models for Cyber Shield Abusive Language Detection System",
                    "Research Paper",
                    "Per-class F1 benchmarking of RoBERTa, DistilBERT, VADER & TextBlob",
                    "2025",
                    json.dumps(["Sentiment Analysis", "Transformers", "Moderation"]),
                    3,
                ),
            ]
            conn.executemany(
                "INSERT INTO publications (title, kind, venue_or_note, year, tags_json, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
                pubs,
            )

        # Honors & Certifications
        if conn.execute("SELECT COUNT(*) FROM honors").fetchone()[0] == 0:
            honors = [
                (
                    "1st Place — Bias Bounty Challenge 4: Accessibility",
                    "award",
                    "Humane Intelligence",
                    "2026",
                    "Led design of an AI accessibility prototype reducing sensory overload and improving comprehension for neurodivergent users.",
                    1,
                ),
                (
                    "2nd Place — Morgan Tech Fest (CareRoute)",
                    "award",
                    "Morgan Tech Fest",
                    "2026",
                    "Co-developed CareRoute, an AI-assisted home healthcare scheduling platform using React, Node.js, Express, and SQLite to match clinicians with patients based on qualifications, availability, and location.",
                    2,
                ),
                (
                    "CreativeEdge Mini-Grant ($1,500)",
                    "award",
                    "Morgan State University",
                    "2025",
                    "Awarded competitive research funding to build CyberShield, a context-aware abusive language moderation system.",
                    3,
                ),
                (
                    "Dean's List (3 Semesters)",
                    "award",
                    "School of Computer, Math & Natural Sciences",
                    "2024–2026",
                    "Recognized for academic excellence in Fall 2024, Fall 2025, and Spring 2026 while maintaining a 3.915/4.0 GPA.",
                    4,
                ),
                (
                    "Complete Python Bootcamp",
                    "certification",
                    "Certification",
                    "2025",
                    "Applied Python programming, data structures, scripting, and object-oriented engineering.",
                    5,
                ),
                (
                    "HackerRank Skill Assessments (Python & Problem Solving)",
                    "certification",
                    "HackerRank",
                    "2025",
                    "Verified proficiency in algorithmic problem solving and Python implementation.",
                    6,
                ),
                (
                    "Responsive Web Design",
                    "certification",
                    "Certification",
                    "2024",
                    "Semantic HTML5, modern CSS layout systems, accessibility, and responsive interfaces.",
                    7,
                ),
            ]
            conn.executemany(
                "INSERT INTO honors (title, kind, issuer, year, description, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
                honors,
            )

        # Coursework (curated from official academic transcript — no private grades shown)
        if conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0] == 0:
            courses = [
                # Completed
                ("COSC 220", "Data Structures & Algorithms", "Fall 2025", "completed", 4, "CS Core", 1),
                ("COSC 238", "Object-Oriented Programming", "Fall 2025", "completed", 4, "CS Core", 2),
                ("COSC 241", "Computer Organization", "Fall 2025", "completed", 3, "Systems", 3),
                ("CLCO 261", "Introduction to Cloud Computing", "Spring 2026", "completed", 3, "Cloud", 4),
                ("COSC 349", "Computer Networks", "Spring 2026", "completed", 3, "Systems", 5),
                ("COSC 351", "Cybersecurity", "Spring 2026", "completed", 3, "Security", 6),
                ("COSC 281", "Discrete Structures", "Spring 2026", "completed", 3, "Theory", 7),
                ("MATH 312", "Linear Algebra I", "Spring 2026", "completed", 3, "Math", 8),
                ("MATH 241", "Calculus I", "Spring 2025", "completed", 4, "Math", 9),
                ("MATH 242", "Calculus II", "Fall 2025", "completed", 4, "Math", 10),
                ("COSC 111", "Intro to Computer Science I", "Fall 2024", "completed", 4, "CS Core", 11),
                ("COSC 112", "Intro to Computer Science II", "Spring 2025", "completed", 4, "CS Core", 12),
                ("COSC 201", "Computer Ethics", "Spring 2025", "completed", 1, "Ethics", 13),
                ("ICPT 498", "UG Curricular Practical Training (Medtronic)", "Summer 2026", "completed", 0, "Industry", 14),
                # In Progress — Fall 2026
                ("COSC 251", "Introduction to Data Science", "Fall 2026", "in_progress", 3, "Data & AI", 20),
                ("COSC 354", "Operating Systems", "Fall 2026", "in_progress", 3, "Systems", 21),
                ("MATH 331", "Applied Probability & Statistics", "Fall 2026", "in_progress", 3, "Math", 22),
                ("COSC 332", "Intro to Game Design & Development", "Fall 2026", "in_progress", 3, "Software", 23),
                # Planned — Spring 2027
                ("COSC 458", "Software Engineering", "Spring 2027", "planned", 3, "Software", 30),
                ("COSC 459", "Database Design", "Spring 2027", "planned", 3, "Systems", 31),
                ("COSC 352", "Organization of Programming Languages", "Spring 2027", "planned", 3, "Theory", 32),
                ("INSS 391", "IT Infrastructure & Security", "Spring 2027", "planned", 3, "Security", 33),
                ("COSC 499", "Senior Research / Teaching Assistant", "Spring 2027", "planned", 3, "Research", 34),
            ]
            conn.executemany(
                "INSERT INTO courses (code, title, term, status, credits, area, sort_order) VALUES (?, ?, ?, ?, ?, ?, ?)",
                courses,
            )

        # Sample inbox message so /admin feels alive right away
        if conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO messages (
                    reference_code, name, email, inquiry_type,
                    subject, message, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'unread', ?)
                """,
                (
                    "MSG-WELCOME-001",
                    "Portfolio System",
                    "binisagiri0@gmail.com",
                    "General Hello",
                    "Your full-stack portfolio inbox is live",
                    "Messages submitted from the contact form on your landing page are validated with Pydantic and persisted directly in SQLite. Use this inbox to review, mark read, archive, or delete inquiries.",
                    now,
                ),
            )
