# AI Resume Matcher (Groq Version)

This is a Streamlit-based **AI Resume Matcher** that keeps the same frontend design and uses **Groq** to compare a resume against a job description.

## Features

- Upload **PDF** or **DOCX** resume files
- Paste a **job description**
- Get:
  - **Match score**
  - **Matched skills**
  - **Missing skills**
  - **Summary**
  - **Suggestions**
- Download a simple PDF report
- Same frontend UI, with Groq-only backend logic

## Project Structure

```bash
.
├── app.py
├── matcher.py
├── resume_parser.py
├── utils.py
├── extras.py
├── requirements.txt
├── Dockerfile
└── README.md
```

## Requirements

- Python 3.10+
- A valid **Groq API key**

## Environment Variable

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

## Run Locally

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the app

```bash
streamlit run app.py
```

### 3. Open in browser

```bash
http://localhost:8501
```

## Run with Docker

### 1. Build the image

```bash
docker build -t ai-resume-matcher .
```

### 2. Run the container

```bash
docker run -p 8501:8501 --env GROQ_API_KEY=your_groq_api_key_here ai-resume-matcher
```

Then open:

```bash
http://localhost:8501
```

## How It Works

1. The user uploads a resume file.
2. Resume text is extracted from PDF or DOCX.
3. The job description is cleaned and prepared.
4. Groq receives both resume text and job description.
5. Groq returns structured JSON with the analysis.
6. The frontend displays the results without changing the original UI design.

## Notes

- Supported resume formats: **.pdf** and **.docx**
- The app depends on the `GROQ_API_KEY` being available.
- The `AI Chat` section in the frontend is currently UI-only unless you connect it to backend chat logic.

## Main Dependencies

- `streamlit`
- `plotly`
- `pdfplumber`
- `python-docx`
- `reportlab`
- `groq`
- `python-dotenv`

## Troubleshooting

### Error: `GROQ_API_KEY not found`
Make sure:
- `.env` file exists in the project root, or
- you pass the environment variable directly when running Docker or Python

### Resume text not extracting properly
- Use readable, text-based PDFs
- Avoid scanned image-only PDFs unless OCR is added

## License

This project is for learning and project/demo use.
