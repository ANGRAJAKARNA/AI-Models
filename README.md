# CareerMatch AI

A professional-grade AI platform that analyzes resumes and provides comprehensive career guidance including job recommendations, ATS compatibility scoring, salary estimation, and personalized career roadmaps.

## 🎯 Key Features

### Core Resume Analysis
- **Multi-format Resume Parsing**: Support for PDF, DOCX, TXT files, and **images (PNG/JPG) via OCR**
- **OCR Support**: Extract text from scanned PDFs and image-based resumes using Tesseract
- **Intelligent Feature Extraction**:
  - Skills detection via fuzzy matching against configurable skill taxonomy
  - Years of experience extraction (patterns like "X years" and date ranges)
  - Education degree detection (PhD, Master, Bachelor, Diploma)
  - Project snippet extraction

### AI-Powered Recommendations
- **Semantic Job Matching**: Uses Sentence Transformers (all-MiniLM-L6-v2) for intelligent job recommendations
- **Hybrid Scoring System**: Combines semantic similarity with skill overlap analysis
- **Domain Detection**: Automatically identifies career field (IT, Finance, Healthcare, etc.)
- **Explainability**: See why each job was recommended with matching resume sentences
- **Upskilling Suggestions**: Actionable recommendations for skills to learn

### 🆕 Professional Features

#### ATS Compatibility Analyzer
- **Real-time ATS scoring** (0-100 scale) with color-coded feedback
- **Contact information detection** (email, phone, LinkedIn)
- **Action verb density analysis** (targets 15+ action verbs)
- **Quantifiable achievements detection** (numbers, percentages, dollar amounts)
- **Formatting best practices** validation
- **Prioritized recommendations** for improving ATS compatibility

#### Salary Estimator
- **Experience-based salary ranges**:
  - Entry level (0-2 years): $50-70K
  - Mid-level (3-5 years): $75-95K
  - Senior (5-10 years): $95-130K
  - Expert (10+ years): $130K+
- **High-demand skill multipliers** (AI/ML: +35%, Cloud: +25%, React: +18%)
- **Domain-specific adjustments** (IT: +10%, Finance: +8%, Healthcare: +12%)
- **Confidence scoring** based on data completeness
- **Contributing factors breakdown** showing what drives your salary

#### Career Analytics Dashboard
- **Profile Strength Score** (0-100) combining ATS, skills, and experience
- **Market Demand Indicator** (High/Medium/Low) based on skill trends
- **Skill Gap Analysis** with prioritized learning recommendations
- **Career Competitiveness Score** showing market position
- **Personalized Improvement Roadmap** with timeline and impact scores
- **Trending Skills Insights** for your domain

### User Management & Authentication
- **User Registration & Login** with password hashing
- **Admin Dashboard** with full user management capabilities
- **Analytics Tracking** for page visits and user sessions
- **Secure Access Control** for all features

## 🚀 Quick Start

### Local Setup

```bash
# Clone the repository
git clone https://github.com/NaveenKumar-Eng01/CareerMatch-AI.git
cd CareerMatch-AI

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download required models
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt punkt_tab

# (Optional) Install Tesseract for OCR support - for image-based resumes
# macOS:
brew install tesseract

# Ubuntu/Debian:
# sudo apt-get install tesseract-ocr

# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki

# Run the app
streamlit run app.py
```

The app will be available at `http://localhost:8501`

### Login Credentials

**Admin Access:**
- Username: `ADMIN`
- Password: `admin123`

**Regular Users:**
- Register a new account via the registration page

### Using Make

```bash
make install   # Install all dependencies and download models
make run       # Run the Streamlit app
make test      # Run tests
```

### Using Docker

```bash
# Build the Docker image
docker build -t careermatch-ai .

# Run the container
docker run -p 8501:8501 careermatch-ai
```

Or using docker-compose:

```bash
docker-compose up -d
```

## 📖 Usage Guide

### 1. Authentication
- **Login** with existing credentials or register a new account
- **Admin** users have access to user management and analytics

### 2. Resume Upload
- Navigate to CareerMatch AI from the AI Model Hub
- Upload resume (PDF, DOCX, TXT, or image PNG/JPG) or paste text directly
- Click **"Analyze Resume"**

### 3. Instant Profile Analysis
View comprehensive results including:
- **Quick Profile**: Education, experience, skills detected
- **Resume Preview**: Text extraction preview
- **Detected Skills**: Visual skill pills with taxonomy matching

### 4. ATS Compatibility Check
- Overall ATS score with color-coded rating (Red <60, Yellow 60-80, Green >80)
- Detailed breakdown by category
- Prioritized recommendations for improvement

### 5. Salary Estimation
- Estimated salary range with min/median/max
- Confidence level indicator
- Contributing factors (experience, skills, domain)
- Market insights for your profile

### 6. Career Analytics Dashboard
- **Profile Strength**: Overall career profile score
- **ATS Score**: Resume optimization status
- **Estimated Salary**: Market value indicator
- **Market Demand**: Skill set demand level
- **Top Skills to Learn**: Prioritized learning recommendations
- **Career Roadmap**: Timeline-based action plan with impact scores
- **Trending Skills**: What's hot in your field

### 7. Job Recommendations
- Top 5 matched jobs with scores
- Matched vs. missing skills visualization
- Domain-specific filtering
- Explanation of why each job matches

### 8. Download Report
- Export complete analysis as JSON
- Includes all scores, recommendations, and insights

## 🎨 Customization

### Editing the Job Taxonomy

The job taxonomy (`job_taxonomy.json`) defines available jobs and their required skills.

#### Via UI
1. Open the sidebar (⚙️ Job Taxonomy Settings)
2. Expand "Edit Taxonomy (JSON)"
3. Modify the JSON and click "Save Taxonomy Changes"

#### Via File
Edit `job_taxonomy.json` directly. Format:

```json
[
  {
    "title": "Data Scientist",
    "description": "Analyze datasets and build predictive models...",
    "domain": "IT",
    "skills": ["python", "sql", "machine learning", "statistics"]
  }
]
```

Skills should be lowercase and normalized.

#### Upload Custom Taxonomy
Use the "Upload Custom Taxonomy (JSON)" button in the sidebar.

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test modules
pytest tests/test_parsing.py -v
pytest tests/test_ats_analyzer.py -v
pytest tests/test_salary_estimator.py -v

# Run with coverage (if pytest-cov installed)
pytest tests/ --cov=. --cov-report=html
```

## 📁 Project Structure

```
CareerMatch-AI/
├── app.py                      # Main application entry point
├── requirements.txt            # Python dependencies
├── job_taxonomy.json           # Job definitions and skills
├── Dockerfile                  # Docker image configuration
├── docker-compose.yml          # Docker Compose setup
├── Makefile                    # Common commands
├── README.md                   # This file
├── .gitignore                  # Git ignore rules
├── pages/                      # Application pages
│   ├── resume_recommender.py   # CareerMatch AI main page
│   ├── personal_meeting.py     # Personal Meeting AI (placeholder)
│   ├── healthcare_ai.py        # Healthcare AI (placeholder)
│   ├── movie_recommender.py    # Movie Recommender (placeholder)
│   └── auth/                   # Authentication pages
│       ├── login.py            # User login
│       ├── register.py         # User registration
│       └── admin_dashboard.py  # Admin panel
├── utils/                      # Core utilities
│   ├── resume_parser.py        # Resume text extraction
│   ├── skills_extractor.py     # Skills and profile extraction
│   ├── job_recommender.py      # Job matching engine
│   ├── ats_analyzer.py         # ATS compatibility scoring
│   ├── salary_estimator.py     # Salary range estimation
│   ├── analytics.py            # Career analytics and insights
│   ├── auth.py                 # Authentication utilities
│   ├── common.py               # Shared utilities and CSS
│   └── sample_resumes/         # Sample resumes for testing
├── data/                       # Application data
│   ├── users.json              # User accounts
│   └── analytics.json          # Usage analytics
└── tests/                      # Test suite
    ├── test_parsing.py         # Resume parsing tests
    ├── test_skills.py          # Skill extraction tests
    ├── test_recommendations.py # Job recommendation tests
    ├── test_ats_analyzer.py    # ATS scoring tests (NEW)
    ├── test_salary_estimator.py# Salary estimation tests (NEW)
    └── test_analytics.py       # Analytics tests (NEW)
```

## 🔧 Technology Stack

| Component | Technology |
|-----------|-----------|
| **Web Framework** | Streamlit |
| **AI/ML** | Sentence Transformers, spaCy, NLTK |
| **Resume Parsing** | pdfplumber, python-docx, pytesseract |
| **Matching** | Cosine Similarity, Fuzzy Matching |
| **Authentication** | Password hashing with hashlib |
| **Data Storage** | JSON (local file storage) |
| **Testing** | pytest |
| **Containerization** | Docker, Docker Compose |

## 📊 Performance Optimizations

- **Model Caching**: Sentence Transformer model cached with `@st.cache_resource`
- **Efficient Parsing**: Optimized text extraction from multiple formats
- **Lazy Loading**: Components loaded only when needed
- **Memory Management**: Proper resource cleanup and disposal

## 🐛 Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'spacy'**
```bash
pip install spacy
python -m spacy download en_core_web_sm
```

**NLTK punkt not found**
```bash
python -m nltk.downloader punkt punkt_tab
```

**PDF parsing returns empty text**
- The PDF may be scanned/image-based
- Install Tesseract OCR for image-based PDF support
- Try DOCX or TXT format instead

**Model loading is slow**
- First run downloads the sentence transformer model (~90MB)
- Subsequent runs use cached model
- Model is cached in memory for fast access

### Memory Requirements

The application requires approximately:
- **Minimum**: 2GB RAM
- **Recommended**: 4GB RAM (for ML models)
- **Docker**: Allocate at least 4GB memory

```yaml
# docker-compose.yml
deploy:
  resources:
    limits:
      memory: 4G
```

## 🚀 Future Enhancements

- [ ] Cover letter generator using LLMs
- [ ] LinkedIn profile integration
- [ ] Resume builder with templates
- [ ] Interview preparation questions
- [ ] Job application tracker
- [ ] Resume comparison tool
- [ ] Career path prediction
- [ ] Industry benchmarking
- [ ] Skills certification recommendations
- [ ] Network effects (referrals, connections)

## 📄 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for the embedding model
- [Streamlit](https://streamlit.io/) for the web framework
- [spaCy](https://spacy.io/) for NLP capabilities
- [scikit-learn](https://scikit-learn.org/) for ML utilities

## 📧 Contact

For questions, suggestions, or issues, please open a GitHub issue or reach out to the maintainers.

---

**CareerMatch AI** - Your AI-Powered Career Partner 🚀
