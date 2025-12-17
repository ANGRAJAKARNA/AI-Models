# Smart Resume Recommender

A production-ready Streamlit application that parses resumes (PDF/DOCX/TXT/Images), extracts key features, and recommends matching jobs using semantic similarity powered by Sentence Transformers.

## Features

- **Multi-format Resume Parsing**: Support for PDF, DOCX, TXT files, and **images (PNG/JPG) via OCR**
- **OCR Support**: Extract text from scanned PDFs and image-based resumes using Tesseract
- **Intelligent Feature Extraction**:
  - Skills detection via fuzzy matching against configurable skill taxonomy
  - Years of experience extraction (patterns like "X years" and date ranges)
  - Education degree detection (PhD, Master, Bachelor, Diploma)
  - Project snippet extraction
- **AI-Powered Job Recommendations**: Semantic similarity matching using all-MiniLM-L6-v2
- **Explainability**: See why each job was recommended with matching resume sentences
- **Upskilling Suggestions**: Actionable recommendations for skills to learn
- **Customizable Job Taxonomy**: Edit job definitions directly in the UI
- **Export Reports**: Download complete analysis as JSON

## Quick Start

### Local Setup

```bash
# Clone the repository
git clone https://github.com/NaveenKumar-Eng01/smart-resume-recommender.git
cd smart-resume-recommender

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

### Using Make

```bash
make install   # Install all dependencies and download models
make run       # Run the Streamlit app
make test      # Run tests
```

### Using Docker

```bash
# Build the Docker image
docker build -t smart-resume-recommender .

# Run the container
docker run -p 8501:8501 smart-resume-recommender
```

Or using docker-compose:

```bash
docker-compose up -d
```

## Usage

1. **Upload Resume**: Use the file uploader (PDF, DOCX, TXT, or image PNG/JPG) or paste text directly
2. **Click "Analyze Resume"**: The system extracts skills, experience, education, and projects
3. **View Results**: 
   - Quick profile summary (degree, years, skill count)
   - Detected skills displayed as pills
   - Extracted project descriptions
4. **Review Recommendations**: Top 5 job matches with:
   - Match score (0-100%)
   - Matched skills (green pills)
   - Missing skills (red pills)
   - Explanation of why the job matches
5. **Get Upskilling Suggestions**: Top skills to learn based on top job matches
6. **Download Report**: Export complete analysis as JSON

## Editing the Job Taxonomy

The job taxonomy (`job_taxonomy.json`) defines available jobs and their required skills.

### Via UI
1. Open the sidebar (⚙️ Job Taxonomy Settings)
2. Expand "Edit Taxonomy (JSON)"
3. Modify the JSON and click "Save Taxonomy Changes"

### Via File
Edit `job_taxonomy.json` directly. Format:

```json
[
  {
    "title": "Data Scientist",
    "description": "Analyze datasets and build predictive models...",
    "skills": ["python", "sql", "machine learning", "statistics"]
  }
]
```

Skills should be lowercase and normalized.

### Upload Custom Taxonomy
Use the "Upload Custom Taxonomy (JSON)" button in the sidebar.

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_parsing.py -v

# Run with coverage (if pytest-cov installed)
pytest tests/ --cov=. --cov-report=html
```

## Project Structure

```
smart-resume-recommender/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── job_taxonomy.json      # Job definitions and skills
├── Dockerfile             # Docker image configuration
├── docker-compose.yml     # Docker Compose setup
├── Makefile               # Common commands
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── tests/                 # Test suite
│   ├── test_parsing.py    # Resume parsing tests
│   ├── test_skills.py     # Skill extraction tests
│   └── test_recommendations.py  # Job recommendation tests
└── utils/
    └── sample_resumes/    # Sample resumes for testing
        ├── resume_sample_1.txt
        └── resume_sample_2.txt
```

## Improving Model Accuracy

Here are strategies to enhance the recommendation system:

### 1. Collect Labeled Data
- Gather resume → job placement pairs from historical hiring data
- Create a labeled dataset mapping resumes to successful job matches

### 2. Fine-tune the Classifier
- Train a classifier on labeled resume-job pairs
- Consider domain-specific fine-tuning of the sentence transformer
- Use contrastive learning with positive/negative job matches

### 3. Expand Job Corpus
- Add more job titles and descriptions
- Include industry-specific roles
- Use job postings from job boards for realistic descriptions

### 4. Normalize Skills Taxonomy
- Create a comprehensive skills ontology
- Map synonyms (e.g., "ML" → "machine learning")
- Include skill hierarchies (e.g., "PyTorch" → "deep learning" → "machine learning")

### 5. Improve NER for Better Extraction
- Train custom NER models for:
  - Date/duration extraction
  - Job title identification
  - Company name recognition
  - Education institution detection
- Use transformer-based NER (e.g., spaCy transformers)

### 6. Add Contextual Features
- Weight recent experience more heavily
- Consider job progression/seniority
- Factor in industry experience

### 7. User Feedback Loop
- Implement feedback collection on recommendations
- Use feedback to retrain/adjust the model
- Track click-through and application rates

## Troubleshooting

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
- Use OCR software first, then upload the text
- Try DOCX or TXT format instead

**Model loading is slow**
- First run downloads the sentence transformer model (~90MB)
- Subsequent runs use cached model
- Consider using a smaller model for faster loading

### Memory Issues

The application loads the sentence transformer model which requires ~500MB RAM. If running in Docker, ensure sufficient memory is allocated:

```yaml
# docker-compose.yml
deploy:
  resources:
    limits:
      memory: 4G
```

## Dependencies

| Package | Purpose |
|---------|---------|
| streamlit | Web application framework |
| pdfplumber | PDF text extraction |
| python-docx | DOCX file parsing |
| sentence-transformers | Semantic similarity with SBERT |
| spacy | NLP and sentence segmentation |
| rapidfuzz | Fuzzy string matching for skills |
| scikit-learn | Cosine similarity computation |
| nltk | Natural language processing utilities |
| pytest | Testing framework |

## License

MIT License - See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for the embedding model
- [Streamlit](https://streamlit.io/) for the web framework
- [spaCy](https://spacy.io/) for NLP capabilities

# Smart-Resume-Recommender
