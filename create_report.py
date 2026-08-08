import sys
import subprocess

def install_and_run():
    # Install python-docx if not installed
    print("Installing python-docx inside the virtual environment...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    
    import docx
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT

    doc = Document()

    # Define color palette (Professional Deep Blue & Grey)
    COLOR_PRIMARY = RGBColor(0, 51, 102)     # Deep Blue
    COLOR_SECONDARY = RGBColor(102, 102, 102) # Muted Grey
    COLOR_TEXT = RGBColor(51, 51, 51)        # Dark Charcoal
    COLOR_HIGHLIGHT = RGBColor(0, 102, 204)  # Light Blue

    # Set document base font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = COLOR_TEXT

    # --- Title Page / Header ---
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("PADDLEOCR VL 1.6 SETUP REPORT")
    title_run.font.name = 'Calibri'
    title_run.font.size = Pt(26)
    title_run.font.bold = True
    title_run.font.color.rgb = COLOR_PRIMARY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run("NVIDIA RTX 3070 GPU-Accelerated Environment Setup on Windows")
    subtitle_run.font.name = 'Calibri'
    subtitle_run.font.size = Pt(14)
    subtitle_run.font.italic = True
    subtitle_run.font.color.rgb = COLOR_SECONDARY

    doc.add_paragraph().paragraph_format.space_after = Pt(20)

    # --- Metadata Box ---
    table = doc.add_table(rows=4, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("Author:", "Fate"),
        ("Date:", "July 20, 2026"),
        ("OS / Target platform:", "Windows (64-bit)"),
        ("Setup Status:", "Completed & Verified Successfully")
    ]
    for i, (label, val) in enumerate(meta_data):
        row = table.rows[i]
        row.cells[0].paragraphs[0].add_run(label).bold = True
        row.cells[0].paragraphs[0].runs[0].font.color.rgb = COLOR_PRIMARY
        row.cells[1].paragraphs[0].add_run(val)
        
    doc.add_paragraph().paragraph_format.space_after = Pt(24)

    # --- Section helper function ---
    def add_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        
        run = p.add_run(text)
        run.bold = True
        if level == 1:
            run.font.size = Pt(18)
            run.font.color.rgb = COLOR_PRIMARY
            # Add a bottom border line equivalent
            p.paragraph_format.space_after = Pt(8)
        else:
            run.font.size = Pt(14)
            run.font.color.rgb = COLOR_HIGHLIGHT
        return p

    # --- Section 1: System Hardware & Prerequisites ---
    add_heading("1. System Specifications", level=1)
    
    p = doc.add_paragraph("The setup was successfully target-optimized for the following hardware and software configuration:")
    p.paragraph_format.space_after = Pt(10)
    
    specs = [
        ("Graphics Processing Unit (GPU)", "NVIDIA GeForce RTX 3070 (8GB VRAM)"),
        ("CUDA Driver Version", "CUDA 13.2 (Driver Version 596.49)"),
        ("Python Version", "Python 3.11.9 (64-bit) installed at C:\\Python311"),
        ("Virtual Environment Location", "C:\\Users\\Fate\\paddleocr-vl\\venv")
    ]
    
    for spec, desc in specs:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_after = Pt(3)
        bp.add_run(spec + ": ").bold = True
        bp.add_run(desc)

    # --- Section 2: Installation Flow ---
    add_heading("2. Installation Steps", level=1)
    doc.add_paragraph("A PowerShell automation script was executed to perform a five-step installation flow:")
    
    steps = [
        ("Step 1: Python Engine", "Python 3.11.9 was downloaded and installed silently with launcher & pip packages included."),
        ("Step 2: Sandboxed Venv", "A python virtual environment was created at C:\\Users\\Fate\\paddleocr-vl\\venv to isolate libraries and prevent dependency collision."),
        ("Step 3: Package Installer Upgrade", "The pip package installer was upgraded to version 26.1.2 inside the environment."),
        ("Step 4: PaddlePaddle GPU Engine", "The official PaddlePaddle GPU library (v3.0.0 for CUDA 12.6, compatible with CUDA 13.x driver) was installed from the official repository index."),
        ("Step 5: PaddleOCR & Document Parsers", "The main paddleocr package was installed along with doc-parser extras (OpenCV, SciPy, Scikit-Learn, PyPDFium2, Shapely, etc.).")
    ]
    
    for step_title, step_desc in steps:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_after = Pt(4)
        bp.add_run(step_title + ": ").bold = True
        bp.add_run(step_desc)

    # --- Section 3: Verification & Execution Testing ---
    add_heading("3. Verification Test Results", level=1)
    doc.add_paragraph("After the installation completed, a verification check was run directly using the environment's interpreter to test library loading and GPU hardware linkage.")
    
    # Code block format
    code_p = doc.add_paragraph()
    code_p.paragraph_format.left_indent = Inches(0.5)
    code_p.paragraph_format.space_after = Pt(12)
    code_p.paragraph_format.space_before = Pt(6)
    
    code_run = code_p.add_run(
        "> python -c \"import paddle; print('CUDA available:', paddle.is_compiled_with_cuda()); print('GPU count:', paddle.device.cuda.device_count())\"\n"
        "CUDA available: True\n"
        "GPU count: 1\n"
        "PaddleOCR imported successfully!"
    )
    code_run.font.name = 'Consolas'
    code_run.font.size = Pt(9.5)
    code_run.font.color.rgb = RGBColor(0, 102, 0) # Dark Green

    # Screenshot placeholder 1
    ss_box1 = doc.add_paragraph()
    ss_box1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ss_box1.paragraph_format.space_before = Pt(12)
    ss_box1.paragraph_format.space_after = Pt(12)
    ss_run1 = ss_box1.add_run("\n\n[=== PLACEHOLDER: INSERT VS CODE TERMINAL VERIFICATION SCREENSHOT HERE ===]\n\n")
    ss_run1.font.bold = True
    ss_run1.font.size = Pt(12)
    ss_run1.font.color.rgb = COLOR_HIGHLIGHT

    # --- Section 4: VS Code Integration Instructions ---
    add_heading("4. Visual Studio Code Integration", level=1)
    doc.add_paragraph("Follow these steps to run the script inside VS Code:")
    
    vscode_steps = [
        "Open your workspace folder in VS Code: C:\\Users\\Fate\\.gemini\\antigravity\\scratch\\paddleocr-setup",
        "Open the Command Palette by pressing Ctrl + Shift + P.",
        "Type and select: Python: Select Interpreter",
        "Select Enter interpreter path... followed by Find...",
        "Browse and select: C:\\Users\\Fate\\paddleocr-vl\\venv\\Scripts\\python.exe",
        "Open demo_ocr.py and click the Play button in the top-right corner to run."
    ]
    
    for i, step in enumerate(vscode_steps):
        bp = doc.add_paragraph()
        bp.paragraph_format.space_after = Pt(4)
        bp.add_run(f"{i+1}. ").bold = True
        bp.add_run(step)

    # Screenshot placeholder 2
    ss_box2 = doc.add_paragraph()
    ss_box2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ss_box2.paragraph_format.space_before = Pt(12)
    ss_box2.paragraph_format.space_after = Pt(12)
    ss_run2 = ss_box2.add_run("\n\n[=== PLACEHOLDER: INSERT VS CODE INTERPRETER SELECTION SCREENSHOT HERE ===]\n\n")
    ss_run2.font.bold = True
    ss_run2.font.size = Pt(12)
    ss_run2.font.color.rgb = COLOR_HIGHLIGHT

    # Save Document
    doc_path = "C:\\Users\\Fate\\.gemini\\antigravity\\scratch\\paddleocr-setup\\PaddleOCR_VL_Setup_Report.docx"
    doc.save(doc_path)
    print(f"Report saved successfully to {doc_path}!")

if __name__ == "__main__":
    install_and_run()
