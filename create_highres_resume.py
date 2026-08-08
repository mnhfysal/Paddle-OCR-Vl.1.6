from PIL import Image, ImageDraw, ImageFont
import os

def create_resume():
    # 1200 x 1600 high-resolution canvas
    width, height = 1200, 1600
    img = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Try loading clean fonts, fallback to default if not available
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 36)
        font_header = ImageFont.truetype("arialbd.ttf", 24)
        font_sub = ImageFont.truetype("arialbd.ttf", 18)
        font_body = ImageFont.truetype("arial.ttf", 16)
        font_bold = ImageFont.truetype("arialbd.ttf", 16)
    except Exception:
        font_title = font_header = font_sub = font_body = font_bold = ImageFont.load_default()

    # Header - Name & Title
    draw.text((50, 40), "MANIHA FAISAL", fill=(30, 30, 30), font=font_title)
    draw.text((50, 90), "BIOINFORMATICIAN", fill=(100, 100, 100), font=font_header)
    draw.line([(50, 135), (1150, 135)], fill=(220, 50, 120), width=3)

    # Left Column (Contact, Education, Technical Skills)
    left_x = 50

    # Contact
    draw.text((left_x, 160), "CONTACT", fill=(30, 30, 30), font=font_header)
    draw.text((left_x, 200), "+923335593081", fill=(50, 50, 50), font=font_body)
    draw.text((left_x, 230), "mnhfysal@gmail.com", fill=(50, 50, 50), font=font_body)
    draw.text((left_x, 260), "Islamabad, Pakistan", fill=(50, 50, 50), font=font_body)
    draw.text((left_x, 290), "https://www.linkedin.com/in/mnhfysal/", fill=(50, 50, 50), font=font_body)

    # Education
    draw.text((left_x, 350), "EDUCATION", fill=(30, 30, 30), font=font_header)
    draw.text((left_x, 390), "2023 - Present", fill=(80, 80, 80), font=font_sub)
    draw.text((left_x, 420), "COMSATS UNIVERSITY", fill=(30, 30, 30), font=font_bold)
    draw.text((left_x, 450), "BS Bioinformatics (6th sem)", fill=(50, 50, 50), font=font_body)

    draw.text((left_x, 490), "RELEVANT COURSEWORK", fill=(80, 80, 80), font=font_sub)
    coursework = [
        "Data Science & AI", "Programming Fundamentals", "Data Structures",
        "Machine Learning", "Structural Bioinformatics", "Advanced Biochemistry"
    ]
    y_c = 520
    for c in coursework:
        draw.text((left_x + 10, y_c), f"• {c}", fill=(50, 50, 50), font=font_body)
        y_c += 28

    # Technical Skills
    draw.text((left_x, y_c + 20), "TECHNICAL SKILLS", fill=(30, 30, 30), font=font_header)
    y_s = y_c + 60
    draw.text((left_x, y_s), "Programming & AI:", fill=(30, 30, 30), font=font_bold)
    draw.text((left_x, y_s + 25), "Python, R, C, C++, Data Structures, Machine Learning, pandas, NumPy", fill=(50, 50, 50), font=font_body)

    draw.text((left_x, y_s + 65), "Bioinformatics:", fill=(30, 30, 30), font=font_bold)
    draw.text((left_x, y_s + 90), "Genomic Data Analysis, Protein Structure Analysis, Molecular Biology", fill=(50, 50, 50), font=font_body)

    draw.text((left_x, y_s + 130), "Media & Automation:", fill=(30, 30, 30), font=font_bold)
    draw.text((left_x, y_s + 155), "YouTube Automation, Video Editing, Motion Graphics, After Effects", fill=(50, 50, 50), font=font_body)

    # Right Column (Profile, Projects & Experience)
    right_x = 550

    # Profile
    draw.text((right_x, 160), "PROFILE", fill=(30, 30, 30), font=font_header)
    profile_text = (
        "Sixth-semester Bioinformatics student (CGPA 3.58) with a strong foundation\n"
        "in Data Science, Artificial Intelligence, and scientific programming. Proficient\n"
        "in C, C++, Python, and R, with practical experience bridging computational\n"
        "biology and software automation. Seeking an internship at a software house\n"
        "to apply analytical skills, programming expertise, and robust background."
    )
    draw.text((right_x, 200), profile_text, fill=(50, 50, 50), font=font_body)

    # Projects & Experience
    draw.text((right_x, 350), "PROJECTS & EXPERIENCE", fill=(30, 30, 30), font=font_header)
    draw.line([(right_x, 385), (1150, 385)], fill=(220, 50, 120), width=2)

    projects = [
        ("Potato Blight Detection (CNN)", "Developed a computer vision model to classify early/late blight in agricultural imagery."),
        ("Breast Cancer Classification", "Trained a high-precision machine learning model to classify tumors as benign or malignant."),
        ("Diabetes Prediction System", "Engineered a predictive data model to analyze health metrics and identify early risk factors."),
        ("Genomic Sequence Toolkit (C++)", "Created a high-performance OOP-driven tool using strict encapsulation and polymorphism to parse FASTA files."),
        ("Hospital Management System", "Built a comprehensive OOP application to efficiently manage patient records, scheduling, and administration."),
        ("GWAS Gene Validation Pipeline", "Executed a bioinformatics pipeline utilizing RNA-seq, GO enrichment, and PPI networks to validate candidate genes.")
    ]

    y_p = 400
    for title, desc in projects:
        draw.text((right_x, y_p), f"• {title}:", fill=(30, 30, 30), font=font_bold)
        y_p += 25
        draw.text((right_x + 20, y_p), desc, fill=(50, 50, 50), font=font_body)
        y_p += 45

    # Leadership
    draw.text((right_x, y_p + 10), "LEADERSHIP & EXTRACURRICULAR", fill=(30, 30, 30), font=font_header)
    draw.text((right_x, y_p + 45), "Media Lead — IEEE Women in Engineering (WIE)", fill=(30, 30, 30), font=font_bold)
    draw.text((right_x + 20, y_p + 70), "Direct comprehensive media strategies, video initiatives, and digital campaigns.", fill=(50, 50, 50), font=font_body)
    draw.text((right_x, y_p + 105), "Additional Director — IEEE", fill=(30, 30, 30), font=font_bold)
    draw.text((right_x + 20, y_p + 130), "Manage digital campaigns, video content, and media outreach for academic events.", fill=(50, 50, 50), font=font_body)

    out_file = "maniha_faisal_resume_highres.png"
    img.save(out_file)
    print(f"High-resolution resume image created successfully: {out_file}")

if __name__ == "__main__":
    create_resume()
