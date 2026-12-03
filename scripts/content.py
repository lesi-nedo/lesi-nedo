"""Everything the cards say. Edit here, then run: python scripts/build_static.py"""

HERO_BLURB = (
    "I build software that learns, and the software around it: semantic matching with small "
    "language models and HNSW search, Python pipelines for sensor and weather data, disease-risk "
    "models, and the Django platforms that put them in front of people."
)

# (big number, small unit, label)
HERO_STATS = [
    ("59/60", "", "ProbLog agent wins vs MctsAi23i"),
    ("106", "/110", "B.Sc. Computer Science, Pisa"),
    ("M.SC.", "", "Computer Science, AI curriculum"),
    ("3", "", "Languages: UK · IT · EN"),
]

# (number, title, kicker, file slug)
SECTIONS = [
    ("01", "About", "The short version", "about"),
    ("02", "Experience", "Where the work went", "experience"),
    ("03", "Projects", "Selected", "projects"),
    ("04", "Skills", "The toolbox", "skills"),
    ("05", "Activity", "Rebuilt daily", "activity"),
    # Back when nedo.im is online again:
    # ("06", "Writing", "From the blog", "writing"),
]

FACTS = [
    ("Based in", "Padua, Italy"),
    ("Citizenship", "Italian"),
    ("Studying", "M.Sc. Computer Science (AI), University of Pisa"),
    ("Daily driver", "Arch Linux"),
]

# (language, level, pips out of 6)
TONGUES = [
    ("Ukrainian", "NATIVE", 6),
    ("Italian", "C1", 5),
    ("English", "B2", 4),
]

JOBS = [
    {
        "role": "Software Engineer",
        "company": "TD Group Italia S.r.l.",
        "place": "Vecchiano, Italy",
        "when": "Jul 2025 – Jul 2026",
        "points": [
            "Improved RapidFuzz source-to-target matching with semantic embeddings: small language models run through ONNX, searched with HNSW indexes.",
            "Built scheduled Python ETL pipelines for sensor and weather data in agritech and healthcare IoT.",
            "Developed grapevine disease-risk prediction models and the Highcharts and ECharts dashboards that show them.",
            "Built a Django/MySQL platform that monitors the radiation doctors receive during surgery: database design, Keycloak login, live dashboards, notifications and data export.",
        ],
        "tags": ["Python", "Django", "MySQL", "ONNX", "HNSW", "RapidFuzz", "MQTT", "WebSockets", "Keycloak", "ECharts"],
    },
    {
        "role": "Full-Stack Developer",
        "company": "TAI Solutions S.r.l.",
        "place": "Pisa, Italy",
        "when": "Sep – Nov 2022",
        "points": [
            "Built a Java/Spring microservice and an Angular application for tenant and user management, with Keycloak authentication for multiple clients.",
        ],
        "tags": ["Java", "Spring", "Angular", "Keycloak"],
    },
]

GH = "https://github.com/lesi-nedo/"
PROJECTS = [
    {
        "title": "ProbLog Agent",
        "tag": "FightingICE · probabilistic AI",
        "text": "An agent for the FightingICE fighting game built on a ProbLog knowledge base, re-estimating the probability of each move during the fight. It won 59 of 60 matches (98.3%) against MctsAi23i.",
        "stack": ["ProbLog", "Python"],
        "href": GH + "problog-2D-game-agent",
        "link": "View on GitHub",
    },
    {
        "title": "Neural Network from Scratch",
        "tag": "Machine learning",
        "text": "A neural network in plain NumPy, trained on the MONK's classification tasks and the CUP 3D regression: backpropagation, Nesterov momentum, L1/L2 regularisation, grid search and early stopping.",
        "stack": ["Python", "NumPy"],
        "href": GH + "NN-from-the-ground-up",
        "link": "View on GitHub",
    },
    {
        "title": "Financial News Sentiment",
        "tag": "NLP · LLMs",
        "text": "Three-class sentiment on forex news, from a hand-written Naive Bayes and a CRF to an MLP, a custom Transformer encoder in Keras, and prompted Llama 3 8B and Phi-3 Mini.",
        "stack": ["Python", "TensorFlow", "Llama 3", "CRF"],
        "href": GH + "HLT_project",
        "link": "View on GitHub",
    },
    {
        "title": "Distributed Random Forest",
        "tag": "Parallel computing",
        "text": "Random Forest training that scales from one machine to a cluster: shared-memory versions in FastFlow and OpenMP, and a hybrid multi-node version on MPI, benchmarked on UCI datasets.",
        "stack": ["C++", "MPI", "OpenMP", "FastFlow"],
        "href": GH + "PDS-unipi-project",
        "link": "View on GitHub",
    },
    {
        "title": "Cycling Finish Classification",
        "tag": "Data mining · group project",
        "text": "Professional cycling data cleaned up with imputation, feature engineering, outlier handling and DBSCAN, then a PyTorch binary classifier for race finishes, evaluated on a temporal split.",
        "stack": ["Python", "PyTorch", "scikit-learn", "Pandas"],
        "href": GH + "dm_project24_group_11",
        "link": "View on GitHub",
    },
    {
        "title": "Client-Server File Storage",
        "tag": "Systems · C",
        "text": "A concurrent file storage server in C with its own socket protocol: many clients at once, managed worker threads, file operations with careful error handling, and cache management.",
        "stack": ["C", "Sockets", "Pthreads"],
        "href": GH + "another_brick_in_the_wall",
        "link": "View on GitHub",
    },
]

SKILLS = [
    ("Machine learning", ["PyTorch", "scikit-learn", "TensorFlow", "NumPy", "Pandas", "ProbLog"]),
    ("Semantic matching", ["Embeddings", "ONNX", "HNSW", "RapidFuzz"]),
    ("Programming", ["Python", "C/C++", "Java", "Rust", "TypeScript/JavaScript", "SQL"]),
    ("Backend & data", ["Django", "REST", "MQTT", "WebSockets", "Redis", "MySQL", "PostgreSQL", "APScheduler", "BeautifulSoup"]),
    ("Frontend", ["Svelte", "WebGL2", "Angular", "Tailwind", "ECharts", "Highcharts"]),
    ("Linux & DevOps", ["Arch Linux", "Debian", "Bash", "Docker", "Git", "Nginx/Apache"]),
    ("Edge hardware", ["Jetson Orin Nano", "Arduino Uno"]),
]
# How many leading items of each group are drawn as filled (strongest) chips.
SKILL_HIGHLIGHT = {
    "Machine learning": 2,
    "Semantic matching": 2,
    "Programming": 1,
    "Backend & data": 1,
    "Linux & DevOps": 1,
}

QUOTE = "The function of good software is to make the complex appear to be simple."
QUOTE_BY = "Grady Booch"
