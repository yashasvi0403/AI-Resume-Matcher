from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(result):
    doc = SimpleDocTemplate("resume_report.pdf")
    styles = getSampleStyleSheet()

    content = []

    content.append(Paragraph("AI Resume Analysis Report", styles["Title"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph(f"Match Score: {result['match_score']}%", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("Summary:", styles["Heading2"]))
    content.append(Paragraph(result["summary"], styles["Normal"]))

    content.append(Spacer(1, 10))

    content.append(Paragraph("Missing Skills:", styles["Heading2"]))
    for skill in result["missing_skills"]:
        content.append(Paragraph(f"- {skill}", styles["Normal"]))

    content.append(Spacer(1, 10))

    content.append(Paragraph("Suggestions:", styles["Heading2"]))
    for s in result["suggestions"]:
        content.append(Paragraph(f"- {s}", styles["Normal"]))

    doc.build(content)

    return "resume_report.pdf"