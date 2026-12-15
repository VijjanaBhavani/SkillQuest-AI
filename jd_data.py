"""Pre-built Job Description dataset based on 50+ JDs for roles & companies."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, List, Any

ROLES: List[str] = [
    "Software Development Engineer (SDE)",
    "AI / Machine Learning Engineer",
    "Data Analyst",
    "Full-Stack Web Developer",
]

SPECIFIC_COMPANIES: List[str] = [
    "Google",
    "Microsoft",
    "Amazon",
    "Infosys / Service-Based Tech",
    "High-Growth Startup",
]

GENERAL_COMPANY_MODE: str = "All Companies (Core Industry Standard)"

ALL_COMPANY_MODES: List[str] = [
    GENERAL_COMPANY_MODE,
    *SPECIFIC_COMPANIES,
]

# Skill catalog with aliases, learning metadata, free curated URLs, and Sprint vs Mastery tags
SKILL_CATALOG: Dict[str, Dict[str, Any]] = {
    "Data Structures & Algorithms": {
        "category": "Core CS",
        "aliases": [
            "dsa", "data structures", "algorithms", "leetcode", "competitive programming",
            "trees", "graphs", "dynamic programming", "dp", "recursion", "sorting",
            "linked list", "binary search", "arrays", "hashing", "heaps", "tries",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 45,
        "resource_title": "Striver's A2Z DSA Sheet + NeetCode 150",
        "resource_url": "https://neetcode.io/practice",
        "secondary_url": "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2/",
        "quick_win_project": "Solve 30 curated blind-75 pattern problems (Sliding Window, Trees, DP) with complexity notes on GitHub.",
        "deep_mastery_task": "Complete 150+ LeetCode problems across Graphs, Tries, and DP; participate in 6 weekly LeetCode contests.",
    },
    "System Design & Architecture": {
        "category": "Architecture",
        "aliases": [
            "system design", "distributed systems", "scalability", "microservices",
            "load balancing", "caching", "redis", "kafka", "high level design",
            "hld", "lld", "low level design", "sharding", "message queue", "architecture",
        ],
        "mode_tag": "mastery",
        "xp_reward": 120,
        "estimated_hours": 35,
        "resource_title": "System Design Primer (GitHub)",
        "resource_url": "https://github.com/donnemartin/system-design-primer",
        "secondary_url": "https://www.youtube.com/@ByteByteGo",
        "quick_win_project": "Design & diagram a URL Shortener + Rate Limiter using Redis concepts.",
        "deep_mastery_task": "Author HLD/LLD docs for Uber, Notification Service, and Distributed Cache + implement a mini rate limiter.",
    },
    "Python / Java / C++ Proficiency": {
        "category": "Core Languages",
        "aliases": [
            "python", "java", "c++", "cpp", "oop", "object oriented",
            "object-oriented programming", "core java", "stl", "collections",
            "multithreading", "c#", "golang", "go",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 30,
        "resource_title": "Harvard CS50P / Official Python Docs",
        "resource_url": "https://cs50.harvard.edu/python/",
        "secondary_url": "https://docs.python.org/3/tutorial/",
        "quick_win_project": "Build a CLI Task & Expense Engine demonstrating clean OOP, typing, and file persistence.",
        "deep_mastery_task": "Master concurrency, memory model, design patterns, and contribute a PR to an open-source repo.",
    },
    "SQL & Databases": {
        "category": "Data & Storage",
        "aliases": [
            "sql", "mysql", "postgresql", "postgres", "sqlite", "mongodb", "nosql",
            "database", "dbms", "queries", "joins", "indexing", "normalization",
            "rdbms", "window functions", "cte",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 25,
        "resource_title": "SQLBolt Interactive + Mode SQL",
        "resource_url": "https://sqlbolt.com/",
        "secondary_url": "https://mode.com/sql-tutorial/",
        "quick_win_project": "Design an e-commerce schema with 15 analytical SQL queries (CTEs, Window Functions, Indexing).",
        "deep_mastery_task": "Optimize query plans (EXPLAIN ANALYZE), partition tables, and model hybrid SQL + Redis caching.",
    },
    "REST APIs & Backend": {
        "category": "Backend",
        "aliases": [
            "rest api", "restful", "fastapi", "flask", "django", "express",
            "node.js", "nodejs", "spring boot", "backend", "api", "graphql",
            "authentication", "jwt", "oauth", "microservices",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 30,
        "resource_title": "FastAPI Official Tutorial",
        "resource_url": "https://fastapi.tiangolo.com/tutorial/",
        "secondary_url": "https://learning.postman.com/",
        "quick_win_project": "Ship a JWT-authenticated REST API with CRUD, Pydantic validation, and OpenAPI docs.",
        "deep_mastery_task": "Build an async webhook + rate-limited API gateway with background task queues and integration tests.",
    },
    "Cloud & DevOps (AWS/Docker)": {
        "category": "Cloud & DevOps",
        "aliases": [
            "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "github actions",
            "terraform", "cloud", "devops", "ec2", "s3", "lambda", "containers",
        ],
        "mode_tag": "mastery",
        "xp_reward": 110,
        "estimated_hours": 30,
        "resource_title": "TechWorld with Nana (Docker & DevOps) + AWS Skill Builder",
        "resource_url": "https://skillbuilder.aws/",
        "secondary_url": "https://www.youtube.com/@TechWorldwithNana",
        "quick_win_project": "Dockerize a backend + database stack with multi-stage build and GitHub Actions CI.",
        "deep_mastery_task": "Deploy containerized microservices on cloud with automated CI/CD, health checks, and IaC.",
    },
    "Git & Linux / CLI": {
        "category": "Engineering Foundations",
        "aliases": [
            "git", "github", "gitlab", "linux", "bash", "shell", "cli",
            "version control", "unix", "terminal", "ssh",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 12,
        "resource_title": "MIT Missing Semester of CS",
        "resource_url": "https://missing.csail.mit.edu/",
        "secondary_url": "https://learngitbranching.js.org/",
        "quick_win_project": "Write a bash automation script for log parsing + master rebase/cherry-pick workflows.",
        "deep_mastery_task": "Maintain clean commit history, semantic releases, and Linux process/networking debugging.",
    },
    "Testing & Debugging": {
        "category": "Engineering Foundations",
        "aliases": [
            "testing", "unit testing", "pytest", "jest", "junit", "selenium",
            "tdd", "debugging", "qa", "integration testing", "playwright",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 15,
        "resource_title": "Pytest Docs + Google Testing Blog",
        "resource_url": "https://docs.pytest.org/en/stable/",
        "secondary_url": "https://testing.googleblog.com/",
        "quick_win_project": "Add 85%+ pytest/jest unit & API test coverage with mocking to an existing project.",
        "deep_mastery_task": "Build an automated E2E regression suite in CI with fixtures, fuzzing, and load tests.",
    },
    "OS & Computer Networks": {
        "category": "Core CS",
        "aliases": [
            "operating systems", "os", "computer networks", "networking", "tcp/ip",
            "http", "dns", "concurrency", "threads", "processes", "deadlock",
            "memory management", "sockets",
        ],
        "mode_tag": "mastery",
        "xp_reward": 110,
        "estimated_hours": 28,
        "resource_title": "OSTEP Free Book + Networking Fundamentals",
        "resource_url": "https://pages.cs.wisc.edu/~remzi/OSTEP/",
        "secondary_url": "https://www.youtube.com/@hnasr",
        "quick_win_project": "Build a multi-threaded HTTP/TCP echo server and document TCP 3-way handshake & scheduling.",
        "deep_mastery_task": "Implement a thread pool + LRU page replacement simulator and trace DNS/TLS packet flows.",
    },
    "Machine Learning & Scikit-Learn": {
        "category": "AI / ML",
        "aliases": [
            "machine learning", "ml", "scikit-learn", "sklearn", "regression",
            "classification", "clustering", "xgboost", "random forest",
            "feature engineering", "supervised learning", "unsupervised", "lightgbm",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 35,
        "resource_title": "Kaggle Intro to ML + Scikit-Learn Guide",
        "resource_url": "https://www.kaggle.com/learn/intro-to-machine-learning",
        "secondary_url": "https://scikit-learn.org/stable/user_guide.html",
        "quick_win_project": "Train & evaluate an end-to-end churn/price predictor with cross-validation and SHAP explainability.",
        "deep_mastery_task": "Compete in a Kaggle tabular competition with feature pipelines, ensembling, and error analysis.",
    },
    "Deep Learning (PyTorch/TF)": {
        "category": "AI / ML",
        "aliases": [
            "deep learning", "pytorch", "tensorflow", "keras", "neural networks",
            "cnn", "rnn", "transformers", "computer vision", "opencv", "nlp",
            "backpropagation",
        ],
        "mode_tag": "mastery",
        "xp_reward": 120,
        "estimated_hours": 40,
        "resource_title": "PyTorch Tutorials + Karpathy Zero to Hero",
        "resource_url": "https://pytorch.org/tutorials/",
        "secondary_url": "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ",
        "quick_win_project": "Fine-tune a pretrained ResNet or DistilBERT model on a custom dataset with clean evaluation.",
        "deep_mastery_task": "Implement a mini GPT / Transformer block from scratch in PyTorch and benchmark training curves.",
    },
    "Generative AI & LLMs": {
        "category": "AI / ML",
        "aliases": [
            "llm", "llms", "generative ai", "genai", "langchain", "rag",
            "prompt engineering", "gemini", "openai", "hugging face", "huggingface",
            "embeddings", "vector database", "fine-tuning", "agents", "langgraph",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 25,
        "resource_title": "Google Gemini API Docs + DeepLearning.AI",
        "resource_url": "https://ai.google.dev/gemini-api/docs",
        "secondary_url": "https://www.deeplearning.ai/short-courses/",
        "quick_win_project": "Build a structured-output RAG or AI agent app using Gemini API + vector retrieval.",
        "deep_mastery_task": "Build an evaluation harness (hallucination, latency, groundedness) + LoRA fine-tune a small model.",
    },
    "MLOps & Model Deployment": {
        "category": "AI / ML",
        "aliases": [
            "mlops", "mlflow", "model deployment", "onnx", "hugging face spaces",
            "serving", "monitoring", "drift", "kubeflow", "streamlit", "gradio",
            "bentoml", "vllm",
        ],
        "mode_tag": "mastery",
        "xp_reward": 110,
        "estimated_hours": 25,
        "resource_title": "Made With ML + MLflow Quickstart",
        "resource_url": "https://madewithml.com/",
        "secondary_url": "https://mlflow.org/docs/latest/getting-started/index.html",
        "quick_win_project": "Wrap an ML model in FastAPI + Docker and track experiments in MLflow.",
        "deep_mastery_task": "Create automated data validation, model registry promotion, and latency/drift monitoring.",
    },
    "Mathematics & Statistics": {
        "category": "Data & Math",
        "aliases": [
            "statistics", "probability", "linear algebra", "calculus",
            "hypothesis testing", "a/b testing", "bayesian", "distributions",
            "regression analysis", "variance", "correlation", "math",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 28,
        "resource_title": "StatQuest + 3Blue1Brown Essence of Linear Algebra",
        "resource_url": "https://www.youtube.com/@statquest",
        "secondary_url": "https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab",
        "quick_win_project": "Run a full A/B test simulation notebook with p-values, confidence intervals, and power analysis.",
        "deep_mastery_task": "Derive gradient descent, SVD, and Bayesian updating from scratch in NumPy.",
    },
    "Python Data Stack (Pandas/NumPy)": {
        "category": "Data & Analytics",
        "aliases": [
            "pandas", "numpy", "data wrangling", "data cleaning", "eda",
            "exploratory data analysis", "scipy", "jupyter", "matplotlib", "seaborn",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 22,
        "resource_title": "Kaggle Pandas Course",
        "resource_url": "https://www.kaggle.com/learn/pandas",
        "secondary_url": "https://www.youtube.com/playlist?list=PL-osiE80TeTsWmV9i9c58mdDCSskIFdDS",
        "quick_win_project": "Perform deep EDA on a messy real-world dataset (100k+ rows) and publish an executive insight report.",
        "deep_mastery_task": "Build vectorized Pandas/Polars pipelines cutting memory & runtime by 10x.",
    },
    "BI & Data Visualization": {
        "category": "Data & Analytics",
        "aliases": [
            "tableau", "power bi", "powerbi", "plotly", "looker", "dashboards",
            "data visualization", "kpi", "storytelling", "charts", "metabase",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 20,
        "resource_title": "Kaggle Data Viz + Alex The Analyst BI",
        "resource_url": "https://www.kaggle.com/learn/data-visualization",
        "secondary_url": "https://www.youtube.com/@AlexTheAnalyst",
        "quick_win_project": "Publish an interactive Power BI / Tableau / Plotly KPI dashboard with drill-down filters.",
        "deep_mastery_task": "Build an automated executive metrics portal connected to live SQL warehouse tables.",
    },
    "Excel & Business Metrics": {
        "category": "Data & Analytics",
        "aliases": [
            "excel", "google sheets", "pivot tables", "vlookup", "xlookup",
            "business analytics", "product metrics", "funnel", "cohort",
            "retention", "roi", "kpi",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 15,
        "resource_title": "ExcelIsFun + Product Analytics Metrics",
        "resource_url": "https://www.youtube.com/@excelisfun",
        "secondary_url": "https://www.reforge.com/blog/retention-engagement-growth",
        "quick_win_project": "Build a cohort retention & funnel conversion workbook using Pivot Tables and XLOOKUP.",
        "deep_mastery_task": "Model SaaS unit economics (CAC, LTV, Churn) with scenario sensitivity analysis.",
    },
    "ETL & Data Warehousing": {
        "category": "Data Engineering",
        "aliases": [
            "etl", "elt", "airflow", "spark", "pyspark", "snowflake", "bigquery",
            "redshift", "dbt", "data pipeline", "data warehouse", "warehousing",
        ],
        "mode_tag": "mastery",
        "xp_reward": 110,
        "estimated_hours": 30,
        "resource_title": "Data Engineering Zoomcamp",
        "resource_url": "https://github.com/DataTalksClub/data-engineering-zoomcamp",
        "secondary_url": "https://courses.getdbt.com/",
        "quick_win_project": "Build a scheduled Python/SQL ETL pipeline loading clean star-schema tables into SQLite/DuckDB.",
        "deep_mastery_task": "Orchestrate an incremental dbt + Airflow pipeline with data quality assertions.",
    },
    "HTML5 / CSS3 / Tailwind": {
        "category": "Frontend",
        "aliases": [
            "html", "html5", "css", "css3", "tailwind", "tailwindcss",
            "bootstrap", "responsive design", "sass", "flexbox", "grid", "ui",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 18,
        "resource_title": "MDN Web Docs Learn + Kevin Powell CSS",
        "resource_url": "https://developer.mozilla.org/en-US/docs/Learn",
        "secondary_url": "https://www.youtube.com/@KevinPowell",
        "quick_win_project": "Build a responsive SaaS landing page in Tailwind CSS scoring 95+ on Lighthouse.",
        "deep_mastery_task": "Craft an accessible design system with CSS Grid, dark mode tokens, and micro-interactions.",
    },
    "JavaScript & TypeScript": {
        "category": "Frontend",
        "aliases": [
            "javascript", "js", "typescript", "ts", "es6", "dom",
            "async/await", "promises", "fetch",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 30,
        "resource_title": "JavaScript.info + TypeScript Handbook",
        "resource_url": "https://javascript.info/",
        "secondary_url": "https://www.typescriptlang.org/docs/handbook/intro.html",
        "quick_win_project": "Build an async Kanban/Search app in strict TypeScript with debouncing and local persistence.",
        "deep_mastery_task": "Master event loop internals, generics, closures, and zero-any strict TypeScript architecture.",
    },
    "React / Next.js Frontend": {
        "category": "Frontend",
        "aliases": [
            "react", "reactjs", "react.js", "next.js", "nextjs", "redux",
            "hooks", "vite", "vue", "angular", "frontend", "spa", "zustand",
        ],
        "mode_tag": "sprint",
        "xp_reward": 100,
        "estimated_hours": 35,
        "resource_title": "React Official Learn + Next.js Learn",
        "resource_url": "https://react.dev/learn",
        "secondary_url": "https://nextjs.org/learn",
        "quick_win_project": "Ship a multi-page React/Next.js dashboard with custom hooks, routing, and API integration.",
        "deep_mastery_task": "Implement SSR/RSC, optimistic updates, state management, and bundle code-splitting.",
    },
    "Web Security & Performance": {
        "category": "Frontend & Web",
        "aliases": [
            "web security", "cors", "xss", "csrf", "https", "lighthouse",
            "web vitals", "seo", "caching", "cdn", "accessibility", "a11y", "owasp",
        ],
        "mode_tag": "mastery",
        "xp_reward": 110,
        "estimated_hours": 18,
        "resource_title": "web.dev Learn + OWASP Top 10",
        "resource_url": "https://web.dev/learn",
        "secondary_url": "https://owasp.org/www-project-top-ten/",
        "quick_win_project": "Audit an app with Lighthouse & fix Core Web Vitals, CSP headers, and WCAG contrast.",
        "deep_mastery_task": "Harden full-stack auth (HTTPOnly cookies, CSRF tokens, rate limits) and optimize LCP < 1.5s.",
    },
}

ALL_CANONICAL_SKILLS: List[str] = list(SKILL_CATALOG.keys())

# Exact JD skill weightages (every dictionary MUST sum to exactly 100)
ROLE_COMPANY_WEIGHTAGES: Dict[str, Dict[str, Dict[str, int]]] = {
    "Software Development Engineer (SDE)": {
        GENERAL_COMPANY_MODE: {
            "Data Structures & Algorithms": 30,
            "System Design & Architecture": 15,
            "Python / Java / C++ Proficiency": 15,
            "SQL & Databases": 12,
            "REST APIs & Backend": 10,
            "Git & Linux / CLI": 8,
            "Testing & Debugging": 5,
            "OS & Computer Networks": 5,
        },
        "Google": {
            "Data Structures & Algorithms": 38,
            "System Design & Architecture": 20,
            "Python / Java / C++ Proficiency": 16,
            "OS & Computer Networks": 10,
            "SQL & Databases": 6,
            "Testing & Debugging": 5,
            "Git & Linux / CLI": 5,
        },
        "Microsoft": {
            "Data Structures & Algorithms": 30,
            "System Design & Architecture": 18,
            "Python / Java / C++ Proficiency": 16,
            "Cloud & DevOps (AWS/Docker)": 10,
            "SQL & Databases": 10,
            "REST APIs & Backend": 8,
            "Testing & Debugging": 8,
        },
        "Amazon": {
            "Data Structures & Algorithms": 32,
            "System Design & Architecture": 18,
            "Cloud & DevOps (AWS/Docker)": 14,
            "REST APIs & Backend": 12,
            "SQL & Databases": 10,
            "Python / Java / C++ Proficiency": 9,
            "Testing & Debugging": 5,
        },
        "Infosys / Service-Based Tech": {
            "Python / Java / C++ Proficiency": 24,
            "SQL & Databases": 20,
            "Data Structures & Algorithms": 18,
            "REST APIs & Backend": 14,
            "OS & Computer Networks": 10,
            "Git & Linux / CLI": 7,
            "Testing & Debugging": 7,
        },
        "High-Growth Startup": {
            "REST APIs & Backend": 24,
            "React / Next.js Frontend": 18,
            "SQL & Databases": 16,
            "Cloud & DevOps (AWS/Docker)": 14,
            "Data Structures & Algorithms": 12,
            "Git & Linux / CLI": 8,
            "System Design & Architecture": 8,
        },
    },
    "AI / Machine Learning Engineer": {
        GENERAL_COMPANY_MODE: {
            "Machine Learning & Scikit-Learn": 22,
            "Python / Java / C++ Proficiency": 16,
            "Deep Learning (PyTorch/TF)": 16,
            "Generative AI & LLMs": 14,
            "Mathematics & Statistics": 12,
            "Python Data Stack (Pandas/NumPy)": 10,
            "MLOps & Model Deployment": 5,
            "Data Structures & Algorithms": 5,
        },
        "Google": {
            "Deep Learning (PyTorch/TF)": 24,
            "Machine Learning & Scikit-Learn": 20,
            "Data Structures & Algorithms": 18,
            "Mathematics & Statistics": 15,
            "Generative AI & LLMs": 13,
            "Python / Java / C++ Proficiency": 10,
        },
        "Microsoft": {
            "Generative AI & LLMs": 22,
            "Machine Learning & Scikit-Learn": 18,
            "Deep Learning (PyTorch/TF)": 16,
            "Cloud & DevOps (AWS/Docker)": 14,
            "Python / Java / C++ Proficiency": 12,
            "MLOps & Model Deployment": 10,
            "Data Structures & Algorithms": 8,
        },
        "Amazon": {
            "Machine Learning & Scikit-Learn": 22,
            "MLOps & Model Deployment": 16,
            "Cloud & DevOps (AWS/Docker)": 15,
            "Data Structures & Algorithms": 14,
            "Deep Learning (PyTorch/TF)": 13,
            "Mathematics & Statistics": 10,
            "SQL & Databases": 10,
        },
        "Infosys / Service-Based Tech": {
            "Python / Java / C++ Proficiency": 22,
            "Machine Learning & Scikit-Learn": 20,
            "Python Data Stack (Pandas/NumPy)": 18,
            "SQL & Databases": 15,
            "Generative AI & LLMs": 12,
            "Mathematics & Statistics": 8,
            "REST APIs & Backend": 5,
        },
        "High-Growth Startup": {
            "Generative AI & LLMs": 28,
            "REST APIs & Backend": 18,
            "Machine Learning & Scikit-Learn": 16,
            "MLOps & Model Deployment": 14,
            "Cloud & DevOps (AWS/Docker)": 12,
            "Python / Java / C++ Proficiency": 12,
        },
    },
    "Data Analyst": {
        GENERAL_COMPANY_MODE: {
            "SQL & Databases": 28,
            "Python Data Stack (Pandas/NumPy)": 18,
            "BI & Data Visualization": 18,
            "Excel & Business Metrics": 16,
            "Mathematics & Statistics": 14,
            "ETL & Data Warehousing": 6,
        },
        "Google": {
            "SQL & Databases": 28,
            "Mathematics & Statistics": 24,
            "Python Data Stack (Pandas/NumPy)": 18,
            "BI & Data Visualization": 14,
            "Excel & Business Metrics": 10,
            "ETL & Data Warehousing": 6,
        },
        "Microsoft": {
            "BI & Data Visualization": 25,
            "SQL & Databases": 25,
            "Excel & Business Metrics": 18,
            "Python Data Stack (Pandas/NumPy)": 14,
            "Mathematics & Statistics": 10,
            "ETL & Data Warehousing": 8,
        },
        "Amazon": {
            "SQL & Databases": 30,
            "Excel & Business Metrics": 22,
            "ETL & Data Warehousing": 16,
            "BI & Data Visualization": 14,
            "Mathematics & Statistics": 10,
            "Python Data Stack (Pandas/NumPy)": 8,
        },
        "Infosys / Service-Based Tech": {
            "SQL & Databases": 26,
            "Excel & Business Metrics": 24,
            "BI & Data Visualization": 22,
            "Python Data Stack (Pandas/NumPy)": 14,
            "ETL & Data Warehousing": 8,
            "Mathematics & Statistics": 6,
        },
        "High-Growth Startup": {
            "SQL & Databases": 26,
            "Python Data Stack (Pandas/NumPy)": 22,
            "Excel & Business Metrics": 18,
            "BI & Data Visualization": 16,
            "Mathematics & Statistics": 10,
            "ETL & Data Warehousing": 8,
        },
    },
    "Full-Stack Web Developer": {
        GENERAL_COMPANY_MODE: {
            "React / Next.js Frontend": 22,
            "JavaScript & TypeScript": 20,
            "REST APIs & Backend": 20,
            "SQL & Databases": 14,
            "HTML5 / CSS3 / Tailwind": 10,
            "Git & Linux / CLI": 6,
            "Cloud & DevOps (AWS/Docker)": 4,
            "Web Security & Performance": 4,
        },
        "Google": {
            "JavaScript & TypeScript": 24,
            "React / Next.js Frontend": 20,
            "Data Structures & Algorithms": 18,
            "Web Security & Performance": 14,
            "REST APIs & Backend": 12,
            "HTML5 / CSS3 / Tailwind": 6,
            "Testing & Debugging": 6,
        },
        "Microsoft": {
            "JavaScript & TypeScript": 24,
            "React / Next.js Frontend": 22,
            "REST APIs & Backend": 18,
            "Cloud & DevOps (AWS/Docker)": 12,
            "SQL & Databases": 10,
            "Testing & Debugging": 8,
            "Git & Linux / CLI": 6,
        },
        "Amazon": {
            "REST APIs & Backend": 24,
            "React / Next.js Frontend": 18,
            "JavaScript & TypeScript": 18,
            "Cloud & DevOps (AWS/Docker)": 14,
            "SQL & Databases": 12,
            "System Design & Architecture": 8,
            "Testing & Debugging": 6,
        },
        "Infosys / Service-Based Tech": {
            "HTML5 / CSS3 / Tailwind": 20,
            "JavaScript & TypeScript": 20,
            "REST APIs & Backend": 20,
            "SQL & Databases": 18,
            "React / Next.js Frontend": 12,
            "Git & Linux / CLI": 5,
            "Testing & Debugging": 5,
        },
        "High-Growth Startup": {
            "React / Next.js Frontend": 26,
            "REST APIs & Backend": 22,
            "JavaScript & TypeScript": 18,
            "SQL & Databases": 12,
            "Cloud & DevOps (AWS/Docker)": 10,
            "HTML5 / CSS3 / Tailwind": 7,
            "Web Security & Performance": 5,
        },
    },
}

# Verify every JD dictionary sums to 100 at import time
for _role, _companies in ROLE_COMPANY_WEIGHTAGES.items():
    for _company, _weights in _companies.items():
        _total = sum(_weights.values())
        if _total != 100:
            raise ValueError(f"Weightage mismatch for {_role} / {_company}: {_total} != 100")

COMPANY_METADATA: Dict[str, Dict[str, Any]] = {
    GENERAL_COMPANY_MODE: {
        "focus": "Balanced universal skills extracted across 50+ verified industry JDs.",
        "boss_name": "The Silicon Standard Warden",
        "portal_links": [
            ("LinkedIn Jobs", "https://www.linkedin.com/jobs/"),
            ("Unstop Opportunities", "https://unstop.com/jobs"),
            ("Wellfound Tech Roles", "https://wellfound.com/jobs"),
        ],
    },
    "Google": {
        "focus": "Heavy emphasis on algorithmic rigor, clean optimal code, and scalable architecture.",
        "boss_name": "Googleyness & Scale Guardian",
        "portal_links": [
            ("Google Careers (Students)", "https://www.google.com/about/careers/applications/students/"),
            ("Google STEP & Internships", "https://buildyourfuture.withgoogle.com/internships"),
        ],
    },
    "Microsoft": {
        "focus": "Strong DSA fundamentals blended with practical cloud engineering and clean design.",
        "boss_name": "Redmond Cloud Architect",
        "portal_links": [
            ("Microsoft University Careers", "https://careers.microsoft.com/students/us/en"),
            ("Microsoft Explore & Internships", "https://careers.microsoft.com/v2/global/en/home.html"),
        ],
    },
    "Amazon": {
        "focus": "High bar for scalable backend/AWS thinking, Leadership Principles, and solid coding.",
        "boss_name": "Bar Raiser Sentinel",
        "portal_links": [
            ("Amazon University Talent", "https://www.amazon.jobs/en/business_categories/student-programs"),
            ("Amazon Jobs Portal", "https://www.amazon.jobs/"),
        ],
    },
    "Infosys / Service-Based Tech": {
        "focus": "Core language fluency, relational SQL mastery, enterprise backend APIs, and CS basics.",
        "boss_name": "Enterprise Delivery Lead",
        "portal_links": [
            ("Infosys Careers", "https://www.infosys.com/careers/"),
            ("InfyTQ / HackWithInfy", "https://www.infosys.com/careers/hackwithinfy.html"),
        ],
    },
    "High-Growth Startup": {
        "focus": "0-to-1 shipping speed, full-stack & GenAI product building, and cloud ownership.",
        "boss_name": "Founding CTO Final Boss",
        "portal_links": [
            ("Wellfound Startup Jobs", "https://wellfound.com/jobs"),
            ("Y Combinator Work at a Startup", "https://www.workatastartup.com/"),
        ],
    },
}

LEVEL_THRESHOLDS = [
    (0, "Noob"),
    (150, "Beginner"),
    (400, "Learner"),
    (800, "Warrior"),
    (1400, "Pro"),
    (2200, "Legend"),
]

SAMPLE_RESUME_TEXT = """AARAV SHARMA
Email: aarav.sharma@college.edu | Phone: 9876543210
GitHub: https://github.com/aarav-sharma-dev | LinkedIn: https://www.linkedin.com/in/aarav-sharma-dev
Education: B.Tech in Computer Science & Engineering (3rd Year), CGPA: 8.6/10

TECHNICAL SKILLS
Languages: Python, Java, SQL, HTML5, CSS3, JavaScript
Frameworks & Libraries: FastAPI, Pandas, NumPy, Scikit-Learn, Git, Linux
Databases: PostgreSQL, SQLite, MySQL
Core CS: Data Structures & Algorithms (180+ LeetCode problems solved), OOP

PROJECTS
1. Smart Campus API & Portal (Python, FastAPI, PostgreSQL, Git)
   - Built REST APIs with JWT authentication for student event management serving 500+ test users.
   - Wrote unit tests using pytest and improved SQL query latency by 35% via indexing.
2. Student Dropout Predictor (Python, Pandas, Scikit-Learn)
   - Performed EDA and trained Random Forest & Logistic Regression classifiers achieving 88% F1-score.

ACHIEVEMENTS & EXTRACURRICULARS
- Finalist at Campus Smart Hackathon 2026 (built AI study scheduler).
- Active member of ACM Student Chapter; mentored freshmen in Python & Git.
"""

DAILY_LOOT_QUESTIONS: List[Dict[str, Any]] = [
    {
        "id": "loot_google_dsa",
        "company": "Google",
        "role": "Software Development Engineer (SDE)",
        "title": "Google OA Debug: Sliding Window Trap",
        "prompt": (
            "You need the longest subarray with sum <= K where array elements can be NEGATIVE as well as positive. "
            "A candidate writes a two-pointer sliding window shrinking `left` when `curr_sum > K`. Why does it fail?"
        ),
        "options": [
            "Two-pointer shrinking assumes monotonicity (non-negative elements); negative numbers can make a larger window valid again.",
            "Sliding window cannot run in O(n) time in Python.",
            "Prefix sums cannot store negative integers in a hashmap.",
            "The loop must start from right = n - 1 instead of 0.",
        ],
        "correct_index": 0,
        "explanation": "With negative values, expanding `right` can decrease the sum and shrinking `left` can increase it, breaking monotonicity. Use Prefix Sums + Monotonic Deque (or TreeMap/Binary Search).",
        "xp": 50,
    },
    {
        "id": "loot_amazon_lp",
        "company": "Amazon",
        "role": "Software Development Engineer (SDE)",
        "title": "Amazon Architecture & Scale Challenge",
        "prompt": (
            "An Amazon checkout microservice experiences sudden 10x traffic spikes during flash sales, overwhelming the primary SQL database. "
            "Which combination best protects database stability while keeping writes reliable?"
        ),
        "options": [
            "Introduce an SQS/Kafka message queue for async non-critical writes + Redis read caching + connection pooling.",
            "Increase client-side retry loops with 0ms backoff.",
            "Store all order transactions exclusively in browser localStorage.",
            "Disable database indexes during peak traffic.",
        ],
        "correct_index": 0,
        "explanation": "Decoupling spike traffic via durable queues (SQS/Kafka), offloading hot reads to Redis, and bounding DB connections protects the RDBMS from cascading failure.",
        "xp": 50,
    },
    {
        "id": "loot_ml_leakage",
        "company": "All Companies (Core Industry Standard)",
        "role": "AI / Machine Learning Engineer",
        "title": "ML Pipeline Bug: Silent Data Leakage",
        "prompt": (
            "Your validation accuracy jumped to 99.4%, but production accuracy dropped to 61%. "
            "Reviewing your code, you ran `StandardScaler().fit_transform(X)` BEFORE `train_test_split(X, y)`. What happened?"
        ),
        "options": [
            "Test set mean/variance leaked into training preprocessing, causing over-optimistic validation metrics.",
            "StandardScaler deleted categorical columns automatically.",
            "train_test_split shuffled the target y differently from X.",
            "Cross-validation requires unscaled floats only.",
        ],
        "correct_index": 0,
        "explanation": "Always fit scalers, imputers, and encoders ONLY on training folds inside a `sklearn.pipeline.Pipeline` to avoid data leakage.",
        "xp": 50,
    },
    {
        "id": "loot_da_sql",
        "company": "Microsoft",
        "role": "Data Analyst",
        "title": "SQL Analytics Bug: NULLs in NOT IN",
        "prompt": (
            "A SQL query `SELECT user_id FROM signups WHERE user_id NOT IN (SELECT user_id FROM banned_users)` "
            "returns ZERO rows even though most users are not banned. Why?"
        ),
        "options": [
            "`banned_users.user_id` contains at least one NULL value, causing `NOT IN` three-valued logic to evaluate to UNKNOWN.",
            "SQL does not allow subqueries inside a WHERE clause.",
            "`NOT IN` only works on VARCHAR columns, not integers.",
            "SELECT requires a GROUP BY whenever NOT IN is used.",
        ],
        "correct_index": 0,
        "explanation": "In SQL, `x NOT IN (1, NULL)` becomes `x != 1 AND x != NULL` -> UNKNOWN. Use `NOT EXISTS` or filter `WHERE user_id IS NOT NULL` inside the subquery.",
        "xp": 50,
    },
    {
        "id": "loot_fs_react",
        "company": "High-Growth Startup",
        "role": "Full-Stack Web Developer",
        "title": "React State Bug: Stale Closure in Interval",
        "prompt": (
            "In a React countdown timer inside `useEffect(..., [])`, `setSeconds(seconds - 1)` stays stuck at `59` forever. "
            "What is the cleanest fix?"
        ),
        "options": [
            "Use the functional state updater `setSeconds(prev => prev - 1)` so React always reads the latest state.",
            "Replace `useState` with a global `window.seconds` variable.",
            "Remove the cleanup `clearInterval` function.",
            "Force reload `window.location.reload()` every second.",
        ],
        "correct_index": 0,
        "explanation": "An empty dependency array captures the initial `seconds` value in a closure. Functional updates (`prev => prev - 1`) eliminate stale closures cleanly.",
        "xp": 50,
    },
    {
        "id": "loot_infosys_oop",
        "company": "Infosys / Service-Based Tech",
        "role": "Software Development Engineer (SDE)",
        "title": "Database Transaction & ACID Check",
        "prompt": (
            "In a banking transfer (debit Account A, credit Account B), the server crashes right after debiting A. "
            "Which ACID property ensures Account A's money is rolled back safely?"
        ),
        "options": [
            "Atomicity — transactions are all-or-nothing.",
            "Isolation — concurrent transactions never read dirty data.",
            "Normalization — removing duplicate columns.",
            "Sharding — splitting tables horizontally.",
        ],
        "correct_index": 0,
        "explanation": "Atomicity guarantees that either all statements in a transaction commit together or the entire transaction rolls back.",
        "xp": 50,
    },
]

BEYOND_SKILLS_VAULT: Dict[str, List[Dict[str, str]]] = {
    "Software Development Engineer (SDE)": [
        {
            "type": "Hackathon",
            "title": "Smart India Hackathon (SIH)",
            "badge": "National Prestige",
            "why": "Demonstrates end-to-end teamwork, rapid engineering under deadlines, and real problem solving.",
            "url": "https://www.sih.gov.in/",
        },
        {
            "type": "Open Source",
            "title": "Google Summer of Code (GSoC)",
            "badge": "Top Resume Signal",
            "why": "Signals production-grade code reviews, large codebase navigation, and mentorship.",
            "url": "https://summerofcode.withgoogle.com/",
        },
        {
            "type": "Certification",
            "title": "AWS Certified Cloud Practitioner",
            "badge": "Cloud Foundation",
            "why": "Validates cloud deployment & architecture fluency prized by Amazon, Microsoft, and startups.",
            "url": "https://aws.amazon.com/certification/certified-cloud-practitioner/",
        },
        {
            "type": "Extracurricular",
            "title": "ICPC / LeetCode Weekly Contests",
            "badge": "DSA Proof",
            "why": "Public contest ratings (Knight/Guardian) cut through resume screening immediately.",
            "url": "https://leetcode.com/contest/",
        },
    ],
    "AI / Machine Learning Engineer": [
        {
            "type": "Hackathon",
            "title": "Kaggle Competitions & Featured Challenges",
            "badge": "Industry Standard",
            "why": "Kaggle medals or top-10% notebooks prove hands-on feature engineering and validation discipline.",
            "url": "https://www.kaggle.com/competitions",
        },
        {
            "type": "Hackathon",
            "title": "Amazon ML Challenge / Google Solution Challenge",
            "badge": "Company Direct",
            "why": "Direct recruiter visibility for student AI/ML internship pipelines.",
            "url": "https://developers.google.com/community/gdsc-solution-challenge",
        },
        {
            "type": "Certification",
            "title": "DeepLearning.AI Machine Learning / GenAI Specialization",
            "badge": "Structured Mastery",
            "why": "Solid mathematical & LLM architecture grounding recognized across AI teams.",
            "url": "https://www.deeplearning.ai/",
        },
        {
            "type": "Extracurricular",
            "title": "Hugging Face Open-Source Models & Spaces",
            "badge": "Portfolio Proof",
            "why": "Deploying live demos and clean model cards sets student candidates apart.",
            "url": "https://huggingface.co/spaces",
        },
    ],
    "Data Analyst": [
        {
            "type": "Hackathon",
            "title": "Maven Analytics & Kaggle EDA Challenges",
            "badge": "Portfolio Gold",
            "why": "Showcases storytelling, executive dashboards, and clear business recommendations.",
            "url": "https://mavenanalytics.io/challenges",
        },
        {
            "type": "Certification",
            "title": "Google Data Analytics Professional Certificate",
            "badge": "Recruiter Recognized",
            "why": "Covers SQL, spreadsheets, R/Python cleaning, and stakeholder visualization.",
            "url": "https://grow.google/certificates/data-analytics/",
        },
        {
            "type": "Certification",
            "title": "Microsoft Certified: Power BI Data Analyst (PL-300)",
            "badge": "High Hiring Signal",
            "why": "Directly requested in enterprise & consulting Data Analyst JDs.",
            "url": "https://learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/",
        },
        {
            "type": "Extracurricular",
            "title": "Campus Analytics Club Case Studies",
            "badge": "Business Impact",
            "why": "Working on real campus/NGO datasets proves communication with non-technical stakeholders.",
            "url": "https://www.kaggle.com/datasets",
        },
    ],
    "Full-Stack Web Developer": [
        {
            "type": "Hackathon",
            "title": "MLH Global Hackathons & ETHIndia / Devfolio",
            "badge": "Ship Fast",
            "why": "48-hour shipped web products with live URLs prove real full-stack execution.",
            "url": "https://mlh.io/seasons/2026/events",
        },
        {
            "type": "Open Source",
            "title": "Hacktoberfest & CNCF / React Ecosystem PRs",
            "badge": "Engineering Rigor",
            "why": "Merged PRs show Git fluency, issue debugging, and TypeScript/React discipline.",
            "url": "https://hacktoberfest.com/",
        },
        {
            "type": "Certification",
            "title": "Meta Front-End / Full-Stack Developer Track",
            "badge": "UI/UX & React",
            "why": "Validates modern React architecture, accessibility, and responsive engineering.",
            "url": "https://www.coursera.org/meta",
        },
        {
            "type": "Extracurricular",
            "title": "Build in Public + Live Deployed SaaS Micro-Tools",
            "badge": "Startup Magnet",
            "why": "Startups hire builders with real users and crisp product demos over GPA alone.",
            "url": "https://vercel.com/templates",
        },
    ],
}

# Fallback bank of 24+ realistic role & skill-specific interview questions + model answers
FALLBACK_INTERVIEW_BANK: List[Dict[str, Any]] = [
    # --- SDE (7 questions) ---
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "Data Structures & Algorithms",
        "company": "Google",
        "question": "How would you design an LRU Cache supporting O(1) `get` and `put` operations? Explain the data structures and edge cases.",
        "key_concepts": ["hashmap", "hash map", "dictionary", "doubly linked list", "o(1)", "evict", "capacity", "head", "tail"],
        "hint": "Pair a HashMap (key -> node) for O(1) lookup with a Doubly Linked List for O(1) recency promotion and tail eviction.",
        "model_answer": "Combine a HashMap mapping keys to Doubly Linked List nodes with a Doubly Linked List ordered by recency. On `get(key)`, look up the node in O(1), move it to the head (most recently used), and return its value. On `put(key, val)`, update & promote if present; otherwise insert at the head, and if size exceeds capacity, remove the tail node and delete its key from the HashMap. Edge cases include capacity 0/1 and updating an existing key without increasing count.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "System Design & Architecture",
        "company": "Amazon",
        "question": "Design a distributed Rate Limiter for an API gateway handling 50k requests/second. Which algorithm and storage layer would you pick?",
        "key_concepts": ["token bucket", "sliding window", "redis", "atomic", "lua", "latency", "fail open", "distributed", "ttl"],
        "hint": "Consider Token Bucket or Sliding Window Counter backed by Redis with atomic Lua scripts and TTL expiry.",
        "model_answer": "Use the Token Bucket (allows controlled bursts) or Sliding Window Counter algorithm stored in a Redis cluster for sub-millisecond centralized state. Execute checks and decrements atomically using a Redis Lua script to avoid race conditions, attach TTLs to expire idle user buckets, shard keys by user/IP, and configure a fail-open policy with local in-memory fallback if Redis is temporarily unreachable.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "SQL & Databases",
        "company": "Infosys / Service-Based Tech",
        "question": "Explain how database B-Tree indexes speed up reads, why over-indexing hurts writes, and what a composite index ordering rule is.",
        "key_concepts": ["b-tree", "log", "write", "insert", "update", "leftmost", "selectivity", "scan", "storage"],
        "hint": "Cover balanced tree search vs full table scan, extra index maintenance on INSERT/UPDATE, and the leftmost-prefix rule.",
        "model_answer": "A B-Tree index keeps sorted key pointers in balanced multi-way nodes, reducing lookups from O(N) full table scans to O(log N). However, every INSERT, UPDATE, or DELETE must also rebalance and write to each index, slowing writes and increasing storage. For composite indexes `(a, b, c)`, follow the leftmost-prefix rule: queries filtering on `a` or `(a, b)` use the index efficiently, while queries filtering only on `b` usually cannot—so place the most selective/equality columns first.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "REST APIs & Backend",
        "company": "High-Growth Startup",
        "question": "How do you design idempotent REST APIs for payment or order creation so duplicate retries never double-charge a user?",
        "key_concepts": ["idempotency key", "unique", "header", "retry", "transaction", "409", "cache", "post", "atomic"],
        "hint": "Think client-generated Idempotency-Key header stored atomically with the response in DB/Redis.",
        "model_answer": "Require clients to send a unique `Idempotency-Key` UUID in request headers on POST/PATCH retries. On the server, wrap key lookup and record insertion inside a database transaction (or unique constraint) so concurrent duplicate requests collide safely: if the key exists with a completed response, return the cached response; if still in-flight, return 409 Conflict or wait; only execute the charge once.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "Cloud & DevOps (AWS/Docker)",
        "company": "Microsoft",
        "question": "How do multi-stage Dockerfiles reduce image size and improve security, and how would you configure zero-downtime deployments?",
        "key_concepts": ["multi-stage", "builder", "alpine", "distroless", "non-root", "rolling", "blue-green", "health check", "readiness"],
        "hint": "Mention separating build dependencies from final runtime image + readiness probes with rolling/blue-green deploys.",
        "model_answer": "Multi-stage Dockerfiles compile dependencies in a heavy builder stage and copy only compiled artifacts/wheels into a minimal `slim` or `distroless` runtime image, shrinking size and attack surface (no compilers/shells in prod) while running as a non-root user. For zero-downtime deploys, use rolling updates or blue-green deployments gated by readiness probes so traffic shifts only after new containers pass health checks, and drain existing connections gracefully on SIGTERM.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "OS & Computer Networks",
        "company": "Google",
        "question": "What happens at the network and OS level from typing a URL in a browser until the first HTTP response arrives?",
        "key_concepts": ["dns", "tcp", "handshake", "tls", "http", "socket", "arp", "load balancer", "syn"],
        "hint": "Trace DNS resolution -> TCP 3-way handshake -> TLS handshake -> HTTP request -> server socket & response.",
        "model_answer": "The browser checks DNS caches (browser, OS, recursive resolver) to resolve the domain to an IP. It opens a TCP socket via the OS kernel and completes the 3-way handshake (SYN, SYN-ACK, ACK), followed by the TLS handshake (certificate verification and session key exchange for HTTPS). Next, it sends the HTTP request over the encrypted stream; the server's load balancer/reverse proxy routes it to an app worker, which returns the HTTP response packets.",
    },
    {
        "role": "Software Development Engineer (SDE)",
        "skill": "Testing & Debugging",
        "company": "All Companies (Core Industry Standard)",
        "question": "How do you decide what to cover with unit tests vs integration tests, and how do you avoid flaky tests in CI?",
        "key_concepts": ["pyramid", "mock", "unit", "integration", "deterministic", "seed", "clock", "isolation", "fixture"],
        "hint": "Discuss the Testing Pyramid, isolating external I/O, and eliminating non-determinism (time, randomness, shared state).",
        "model_answer": "Follow the Testing Pyramid: write fast, isolated unit tests (mocking DBs/external APIs) for business logic and edge cases, paired with focused integration tests exercising real DB queries and API serialization. Prevent CI flakiness by avoiding fixed `sleep()` calls, freezing/injecting clocks, seeding randomness, isolating database state per test via transactions or fresh schemas, and pinning dependencies.",
    },
    # --- AI / ML Engineer (6 questions) ---
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "Machine Learning & Scikit-Learn",
        "company": "Amazon",
        "question": "Your fraud detection dataset has 99.5% legitimate transactions and 0.5% fraud. Why is accuracy misleading, and how would you train and evaluate the model?",
        "key_concepts": ["imbalanced", "precision", "recall", "pr-auc", "f1", "class weight", "smote", "threshold", "stratified"],
        "hint": "Discuss accuracy paradox, Precision-Recall AUC / F2, stratified splits, class weights, and threshold tuning.",
        "model_answer": "Predicting 'not fraud' for every row gets 99.5% accuracy while catching zero fraud. Use Stratified K-Fold splits, evaluate with Precision-Recall AUC (PR-AUC), Recall, and cost-weighted F-beta scores instead of raw accuracy. Address imbalance via `class_weight='balanced'` or calibrated focal loss (never oversample before splitting!), and tune the decision threshold based on business false-positive vs false-negative costs.",
    },
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "Generative AI & LLMs",
        "company": "High-Growth Startup",
        "question": "How would you design a production RAG (Retrieval-Augmented Generation) pipeline and measure whether it hallucinates?",
        "key_concepts": ["chunk", "embedding", "hybrid search", "bm25", "rerank", "citation", "groundedness", "evaluation", "context"],
        "hint": "Cover chunking, hybrid (dense + BM25) retrieval + reranking, grounding prompts, and faithfulness/RAGAS metrics.",
        "model_answer": "Split documents with semantic/overlap chunking and metadata tags, index them using hybrid search (dense vector embeddings + sparse BM25 keywords), and apply a cross-encoder reranker to boost top-k precision. Instruct the LLM to answer strictly from retrieved context with inline citations and refuse when evidence is missing. Evaluate continuously on golden datasets tracking Retrieval Recall@K, Faithfulness (groundedness against context), and Answer Relevance.",
    },
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "Deep Learning (PyTorch/TF)",
        "company": "Google",
        "question": "Explain why vanishing/exploding gradients happen in deep networks and how Residual Connections, LayerNorm/BatchNorm, and Attention scaling solve them.",
        "key_concepts": ["chain rule", "residual", "skip connection", "norm", "sqrt", "softmax", "gradient", "identity", "variance"],
        "hint": "Tie chain-rule multiplication to identity skip paths (`x + F(x)`), activation normalization, and `1/sqrt(d_k)` scaling.",
        "model_answer": "During backpropagation, multiplying many small (<1) or large (>1) Jacobians across deep layers causes gradients to shrink exponentially or explode. Residual skip connections (`y = x + F(x)`) create an uninterrupted additive gradient highway (`1 + dF/dx`). BatchNorm/LayerNorm stabilize intermediate activation means and variances, while Transformers scale dot-product attention by `1/sqrt(d_k)` to keep softmax inputs out of flat saturation regions.",
    },
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "MLOps & Model Deployment",
        "company": "Microsoft",
        "question": "Once an ML model is deployed behind an API, how do you detect data drift, concept drift, and safely roll out a new model version?",
        "key_concepts": ["data drift", "concept drift", "psi", "ks test", "canary", "shadow", "monitoring", "rollback", "feature"],
        "hint": "Distinguish input shift (P(X)) vs relationship shift (P(Y|X)), statistical tests (PSI/KS), and shadow/canary rollouts.",
        "model_answer": "Track input feature distributions (`P(X)`) against training baselines using Population Stability Index (PSI) or Kolmogorov-Smirnov tests to catch data drift, and monitor delayed ground-truth labels/business KPIs (`P(Y|X)`) for concept drift. Roll out new models via shadow deployment (logging predictions without affecting users) followed by canary traffic splits (5% -> 25% -> 100%) with automated rollback on latency or error spikes.",
    },
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "Mathematics & Statistics",
        "company": "All Companies (Core Industry Standard)",
        "question": "Explain the Bias-Variance Tradeoff and how L1 (Lasso) vs L2 (Ridge) regularization affect model weights and variance.",
        "key_concepts": ["bias", "variance", "overfitting", "underfitting", "l1", "l2", "sparse", "shrinkage", "regularization"],
        "hint": "Connect complexity to high variance/low bias, L1 penalty (|w|) to sparsity/feature selection, and L2 (w^2) to smooth shrinkage.",
        "model_answer": "High bias means an overly simple model underfits systematic patterns; high variance means an overly flexible model memorizes training noise and overfits. Regularization adds a complexity penalty to reduce variance: L1 (Lasso, `lambda * sum|w|`) produces diamond constraint geometry driving weak feature weights to exact zero (feature selection), whereas L2 (Ridge, `lambda * sum(w^2)`) smoothly shrinks correlated weights toward zero without zeroing them out.",
    },
    {
        "role": "AI / Machine Learning Engineer",
        "skill": "Python Data Stack (Pandas/NumPy)",
        "company": "Infosys / Service-Based Tech",
        "question": "Why is vectorized NumPy/Pandas computation orders of magnitude faster than Python `iterrows()` loops, and how would you prevent data leakage during preprocessing?",
        "key_concepts": ["c", "simd", "contiguous", "vectorized", "iterrows", "pipeline", "fit", "transform", "split"],
        "hint": "Contrast dynamic Python object boxing per row against contiguous C-level typed arrays, plus `sklearn.Pipeline` after split.",
        "model_answer": "Python loops like `iterrows()` allocate boxed Python objects and run dynamic type checks on every row, whereas NumPy/Pandas vectorization executes compiled C/SIMD loops over contiguous typed memory buffers. To prevent leakage, split train/validation/test first, then fit all imputers, scalers, and target encoders exclusively on the training set inside a `Pipeline` before transforming validation/test data.",
    },
    # --- Data Analyst (6 questions) ---
    {
        "role": "Data Analyst",
        "skill": "SQL & Databases",
        "company": "Amazon",
        "question": "Write or explain a SQL approach to find the top 3 highest-spending customers per city in the last 30 days, handling ties gracefully.",
        "key_concepts": ["cte", "dense_rank", "rank", "partition by", "order by", "group by", "sum", "where", "window"],
        "hint": "Aggregate spend per customer+city with `GROUP BY`, then apply `DENSE_RANK() OVER (PARTITION BY city ORDER BY total_spend DESC)`.",
        "model_answer": "First filter orders to the last 30 days and aggregate `SUM(amount) AS total_spend` grouped by `city, customer_id` inside a CTE. Next, compute `DENSE_RANK() OVER (PARTITION BY city ORDER BY total_spend DESC) AS rnk` in a second step (since window functions run after GROUP BY), and filter `WHERE rnk <= 3`. `DENSE_RANK()` preserves tied top spenders without skipping ranks.",
    },
    {
        "role": "Data Analyst",
        "skill": "Mathematics & Statistics",
        "company": "Google",
        "question": "You ran an A/B test on a checkout button color. The p-value is 0.03 after checking results early on Day 2 of a 14-day test. Should you ship it immediately? Why or why not?",
        "key_concepts": ["peeking", "multiple testing", "novelty", "sample size", "power", "false positive", "weekday", "confidence"],
        "hint": "Mention the peeking problem (inflated Type I error), insufficient statistical power, and day-of-week/novelty effects.",
        "model_answer": "No—do not ship early. Repeatedly peeking at p-values before reaching the pre-calculated sample size inflates the false-positive rate (alpha inflation) well above 5%. Moreover, Day 2 misses weekly seasonality (weekday vs weekend buyers) and novelty bias. Wait until the pre-registered sample size and full business cycle complete, then verify both statistical significance and practical effect size (confidence interval) plus guardrail metrics.",
    },
    {
        "role": "Data Analyst",
        "skill": "BI & Data Visualization",
        "company": "Microsoft",
        "question": "A product manager notices overall conversion rate dropped by 4%, yet conversion rate went UP in both Mobile and Desktop segments. How is this possible, and how would you visualize it?",
        "key_concepts": ["simpson", "paradox", "mix shift", "traffic", "segment", "weighted", "volume", "stacked", "breakdown"],
        "hint": "Think Simpson's Paradox driven by a traffic mix shift toward a lower-converting segment.",
        "model_answer": "This is Simpson's Paradox caused by a mix shift in traffic volume: for example, if Mobile converts at 5% and Desktop at 20%, and a marketing campaign surged Mobile share from 50% to 85% of total traffic, total weighted conversion drops even while both Mobile (5% -> 6%) and Desktop (20% -> 22%) improved individually. Visualize both segment conversion trends alongside a 100% stacked traffic-share chart so leadership sees the volume shift immediately.",
    },
    {
        "role": "Data Analyst",
        "skill": "Excel & Business Metrics",
        "company": "High-Growth Startup",
        "question": "Daily Active Users (DAU) suddenly dropped 18% yesterday. Walk through a structured root-cause investigation framework.",
        "key_concepts": ["logging", "telemetry", "segment", "platform", "ios", "android", "geo", "funnel", "release", "seasonality"],
        "hint": "Verify data/logging health first -> compare WoW seasonality -> slice by platform/OS/region/acquisition channel -> inspect funnel & recent deploys.",
        "model_answer": "1) Sanity-check data integrity first: did ETL pipelines fail or client analytics events break? 2) Check seasonality/holidays (compare Day-over-Week, not just yesterday). 3) Slice the drop by platform (iOS vs Android vs Web), app version, country, and new vs returning users to isolate the blast radius. 4) Correlate against recent app releases, outages, or marketing campaign pauses, and inspect step-by-step login/onboarding funnel drop-offs.",
    },
    {
        "role": "Data Analyst",
        "skill": "Python Data Stack (Pandas/NumPy)",
        "company": "All Companies (Core Industry Standard)",
        "question": "How do you diagnose and handle missing values and extreme outliers in a customer revenue dataset before reporting average revenue per user?",
        "key_concepts": ["mcar", "mar", "median", "iqr", "percentile", "mean", "impute", "outlier", "domain", "log"],
        "hint": "Check whether missingness is random or meaningful (e.g., non-payers), verify data bugs vs whales, and report median/P90 alongside mean.",
        "model_answer": "First investigate *why* values are missing (e.g., NULL revenue might mean $0 non-converted users vs broken tracking—blindly dropping or filling with mean biases ARPU). For outliers, verify whether extreme values are data-entry bugs (negative or 100x spikes) vs legitimate enterprise 'whale' customers. Rather than silently deleting real whales, report trimmed metrics or Median + P90 alongside Mean, and winsorize only when modeling requires stability.",
    },
    {
        "role": "Data Analyst",
        "skill": "ETL & Data Warehousing",
        "company": "Infosys / Service-Based Tech",
        "question": "What is the difference between a Star Schema (Fact vs Dimension tables) and a normalized OLTP schema, and why do analytics teams prefer Star Schemas?",
        "key_concepts": ["fact", "dimension", "oltp", "olap", "joins", "star schema", "denormalized", "aggregation", "bi"],
        "hint": "Compare write-optimized normalized OLTP tables against read/aggregation-optimized Fact + Dimension tables.",
        "model_answer": "OLTP schemas are highly normalized (3NF) to prevent duplicate writes and keep transactions consistent, which forces analysts to write slow multi-table joins. A Star Schema (OLAP) separates quantitative events/metrics into central Fact tables (orders, clicks) surrounded by descriptive denormalized Dimension tables (users, dates, products). Analysts prefer Star Schemas because queries require fewer joins, run faster in columnar warehouses, and map naturally to BI tools like Power BI.",
    },
    # --- Full-Stack Web Developer (6 questions) ---
    {
        "role": "Full-Stack Web Developer",
        "skill": "React / Next.js Frontend",
        "company": "High-Growth Startup",
        "question": "When does a React app suffer unnecessary re-renders, and how do you profile and optimize a sluggish list or dashboard?",
        "key_concepts": ["profiler", "key", "memo", "usememo", "usecallback", "virtualization", "state", "colocate", "reconciliation"],
        "hint": "Start by profiling with React DevTools, colocate state, fix unstable keys/props, and virtualize large lists.",
        "model_answer": "Unnecessary re-renders happen when high-level state updates trigger entire subtrees, unstable inline objects/callbacks break memoization, or list items use array indexes as `key`. First measure with React DevTools Profiler rather than guessing. Then colocate state closer to leaf components, split contexts, apply `React.memo`/`useMemo`/`useCallback` only where profiling proves benefit, and use windowing/virtualization (`react-window` / TanStack Virtual) for thousands of DOM rows.",
    },
    {
        "role": "Full-Stack Web Developer",
        "skill": "JavaScript & TypeScript",
        "company": "Google",
        "question": "Explain the JavaScript Event Loop: how do Call Stack, Microtask Queue (Promises), and Macrotask Queue (`setTimeout`) execute?",
        "key_concepts": ["call stack", "microtask", "macrotask", "promise", "settimeout", "event loop", "async", "non-blocking"],
        "hint": "Synchronous stack clears -> ALL microtasks drain completely -> one macrotask / render tick runs.",
        "model_answer": "JavaScript runs synchronously on a single Call Stack. Async Web APIs offload I/O or timers and enqueue callbacks when ready. Whenever the Call Stack empties, the Event Loop drains the entire Microtask Queue (`Promise.then`, `queueMicrotask`, `await` continuations) BEFORE picking the next single task from the Macrotask Queue (`setTimeout`, DOM events) or rendering a frame—which is why resolved Promises execute before `setTimeout(..., 0)`.",
    },
    {
        "role": "Full-Stack Web Developer",
        "skill": "REST APIs & Backend",
        "company": "Amazon",
        "question": "Compare session-cookie authentication vs JWT bearer tokens in localStorage. How do you protect against XSS and CSRF?",
        "key_concepts": ["httponly", "xss", "csrf", "samesite", "jwt", "refresh", "revoke", "stateless", "cookie"],
        "hint": "Discuss JS-accessible `localStorage` vulnerability to XSS vs `HttpOnly; Secure; SameSite` cookies + CSRF mitigation.",
        "model_answer": "Storing JWTs in `localStorage` exposes tokens to any injected JavaScript (XSS). Storing a session ID or short-lived token in an `HttpOnly`, `Secure`, `SameSite=Lax/Strict` cookie blocks JavaScript access (mitigating XSS theft), while `SameSite` plus anti-CSRF tokens defend against cross-site request forgery. Additionally, stateful server sessions (or Redis-backed refresh token allowlists) enable instant logout/revocation, which pure stateless JWTs cannot do alone.",
    },
    {
        "role": "Full-Stack Web Developer",
        "skill": "Web Security & Performance",
        "company": "Microsoft",
        "question": "Your full-stack web page has a slow Largest Contentful Paint (LCP) of 4.8s. What frontend and backend bottlenecks would you check and fix?",
        "key_concepts": ["lcp", "cdn", "cache", "bundle", "code splitting", "webp", "preload", "waterfall", "ssr"],
        "hint": "Check TTFB/server latency, render-blocking JS/CSS, unoptimized hero images, and client-side fetch waterfalls.",
        "model_answer": "Inspect Chrome DevTools Waterfall & Lighthouse across the 4 LCP phases: 1) Slow TTFB -> add CDN caching, DB indexing, or SSR/streaming. 2) Render-blocking resources -> defer non-critical scripts, inline critical CSS, code-split heavy bundles. 3) Unoptimized hero media -> serve compressed WebP/AVIF, explicit dimensions, `fetchpriority='high'`, and `<link rel='preload'>`. 4) Client fetch waterfalls -> preload or fetch API data on the server.",
    },
    {
        "role": "Full-Stack Web Developer",
        "skill": "SQL & Databases",
        "company": "Infosys / Service-Based Tech",
        "question": "What is the N+1 query problem in ORMs (like Django/Prisma/SQLAlchemy), and how do you detect and eliminate it?",
        "key_concepts": ["n+1", "join", "eager", "select_related", "prefetch", "include", "batch", "query log"],
        "hint": "1 query fetches N parent rows + N extra queries in a loop for children; fix with JOINs or batched IN-queries.",
        "model_answer": "The N+1 problem occurs when code runs 1 query to fetch N parent records (e.g., 50 posts) and then lazily triggers 1 extra query per parent inside a loop to load child data (e.g., post author), producing 51 round-trips. Detect it via SQL query logging/APM tools, and fix it with eager loading (`JOIN` via `select_related` or batched `WHERE id IN (...)` via `prefetch_related` / Prisma `include`) or DataLoader batching.",
    },
    {
        "role": "Full-Stack Web Developer",
        "skill": "HTML5 / CSS3 / Tailwind",
        "company": "All Companies (Core Industry Standard)",
        "question": "Why do semantic HTML and ARIA landmarks matter for both accessibility and SEO, and when should you choose CSS Grid vs Flexbox?",
        "key_concepts": ["semantic", "screen reader", "keyboard", "aria", "grid", "flexbox", "1d", "2d", "focus"],
        "hint": "Native semantic tags give free keyboard & screen-reader semantics; Flexbox is 1D axis alignment, Grid is 2D layout.",
        "model_answer": "Semantic HTML (`<nav>`, `<main>`, `<button>`, `<article>`) provides built-in keyboard navigation, focus management, and screen-reader landmarks while clarifying page structure for search crawlers; native `<button>` elements avoid broken `<div onClick>` accessibility. Use Flexbox for 1-dimensional component alignment (navbars, button rows) and CSS Grid for 2-dimensional page/card layouts controlling rows and columns simultaneously.",
    },
]


def get_default_deadlines() -> List[Dict[str, str]]:
    """Return realistic pre-loaded upcoming 2027 internship/placement deadlines."""
    base_year_start = date(2027, 1, 1)
    anchor = max(base_year_start, date.today() + timedelta(days=14))
    if anchor == base_year_start:
        dates = [
            "2027-01-15",
            "2027-02-01",
            "2027-02-18",
            "2027-02-10",
            "2027-03-05",
            "2027-01-24",
        ]
    else:
        dates = [
            (anchor + timedelta(days=offset)).isoformat()
            for offset in (14, 31, 48, 40, 63, 23)
        ]

    return [
        {
            "title": "Google STEP & SWE Summer Internship",
            "company": "Google",
            "role": "Software Development Engineer (SDE)",
            "deadline_date": dates[0],
            "category": "Internship",
            "link": "https://www.google.com/about/careers/applications/students/",
            "notes": "Focus on 2 medium-hard DSA rounds + resume projects.",
        },
        {
            "title": "Microsoft University SDE / Explore Application",
            "company": "Microsoft",
            "role": "Software Development Engineer (SDE)",
            "deadline_date": dates[1],
            "category": "Internship",
            "link": "https://careers.microsoft.com/students/us/en",
            "notes": "Prepare DSA + Azure/Cloud fundamentals + system design basics.",
        },
        {
            "title": "Amazon ML Summer School / Applied AI Intern",
            "company": "Amazon",
            "role": "AI / Machine Learning Engineer",
            "deadline_date": dates[2],
            "category": "Internship / Program",
            "link": "https://www.amazon.jobs/en/business_categories/student-programs",
            "notes": "Covers ML math, Scikit-Learn/PyTorch, and 2 coding problems.",
        },
        {
            "title": "Infosys HackWithInfy & Specialist Programmer Drive",
            "company": "Infosys / Service-Based Tech",
            "role": "Software Development Engineer (SDE)",
            "deadline_date": dates[3],
            "category": "Placement Drive",
            "link": "https://www.infosys.com/careers/hackwithinfy.html",
            "notes": "Strong DSA + SQL + Core Python/Java round.",
        },
        {
            "title": "YC Startup Summer Engineering Fellowship",
            "company": "High-Growth Startup",
            "role": "Full-Stack Web Developer",
            "deadline_date": dates[4],
            "category": "Full-Time / Intern",
            "link": "https://www.workatastartup.com/",
            "notes": "Ship 2 live deployed full-stack or GenAI links on resume.",
        },
        {
            "title": "Smart India Hackathon (SIH) 2027 Campus Round",
            "company": "All Companies (Core Industry Standard)",
            "role": "Full-Stack Web Developer",
            "deadline_date": dates[5],
            "category": "Hackathon",
            "link": "https://www.sih.gov.in/",
            "notes": "Submit 6-member team PPT + working prototype demo.",
        },
    ]


def get_weightages(role: str, company: str) -> Dict[str, int]:
    """Return exact skill weightage map for the selected role & company."""
    role_map = ROLE_COMPANY_WEIGHTAGES.get(role) or ROLE_COMPANY_WEIGHTAGES[ROLES[0]]
    return dict(role_map.get(company) or role_map[GENERAL_COMPANY_MODE])


def compute_level_info(xp: int) -> Dict[str, Any]:
    """Compute current level name, progress toward next level, and thresholds."""
    current_idx = 0
    for idx, (thresh, _) in enumerate(LEVEL_THRESHOLDS):
        if xp >= thresh:
            current_idx = idx

    cur_thresh, cur_name = LEVEL_THRESHOLDS[current_idx]
    if current_idx + 1 < len(LEVEL_THRESHOLDS):
        next_thresh, next_name = LEVEL_THRESHOLDS[current_idx + 1]
        span = max(1, next_thresh - cur_thresh)
        pct = min(100, int(((xp - cur_thresh) / span) * 100))
    else:
        next_thresh, next_name = cur_thresh, "Max Level"
        pct = 100

    return {
        "level_name": cur_name,
        "level_index": current_idx + 1,
        "next_level": next_name,
        "next_threshold": next_thresh,
        "xp_to_next": max(0, next_thresh - xp),
        "progress_pct": pct,
    }
