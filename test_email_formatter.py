import re

def markdown_to_email_bodies(md_text: str):
    # 1. Plain text with all asterisks stripped and bullet points standardized
    lines = md_text.strip().split("\n")
    clean_lines = []
    for line in lines:
        if line.startswith("# "):
            clean_lines.append(line.replace("# ", "").strip())
        elif line.startswith("## "):
            clean_lines.append(line.replace("## ", "").strip())
        elif line.strip() == "---":
            continue
        else:
            # Strip **bold** asterisks
            l = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
            # Standardize bullets
            if l.strip().startswith("* "):
                l = "  • " + l.strip()[2:]
            clean_lines.append(l)

    clean_plain = "\n".join(clean_lines).strip()
    clean_plain += "\n\n---\nAttached Documents (PDF):\n1. Vinayak_Gangan_Cover_Letter.pdf\n2. Vinayak_Gangan_Resume.pdf\n"

    # 2. Professional HTML body in Times New Roman
    html_paragraphs = []
    in_list = False

    for line in lines:
        s = line.strip()
        if not s:
            if in_list:
                html_paragraphs.append("</ul>")
                in_list = False
            continue
        if s.startswith("# ") or s.startswith("## ") or s == "---":
            continue

        # Convert **text** to <strong>text</strong>
        formatted = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", s)

        if s.startswith("* "):
            if not in_list:
                html_paragraphs.append("<ul style=\"margin: 8px 0 14px 22px; padding: 0;\">")
                in_list = True
            item_text = formatted[2:].strip()
            html_paragraphs.append(f"<li style=\"margin-bottom: 6px; line-height: 1.5;\">{item_text}</li>")
        else:
            if in_list:
                html_paragraphs.append("</ul>")
                in_list = False
            html_paragraphs.append(f"<p style=\"margin-bottom: 12px; line-height: 1.6;\">{formatted}</p>")

    if in_list:
        html_paragraphs.append("</ul>")

    body_inner = "\n".join(html_paragraphs)

    html_email = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{
    font-family: 'Times New Roman', Times, Georgia, serif;
    font-size: 15px;
    line-height: 1.6;
    color: #111827;
    background-color: #ffffff;
    margin: 0;
    padding: 10px 0;
  }}
  p {{ margin-bottom: 12px; line-height: 1.6; }}
  ul {{ margin: 8px 0 14px 22px; padding: 0; }}
  li {{ margin-bottom: 6px; line-height: 1.5; }}
  strong {{ font-weight: bold; color: #0f172a; }}
  .header-block {{ border-bottom: 2px solid #1e3a8a; padding-bottom: 10px; margin-bottom: 18px; }}
  .name {{ font-size: 20px; font-weight: bold; color: #1e3a8a; letter-spacing: 0.5px; }}
  .contact {{ font-size: 13px; color: #475569; margin-top: 3px; }}
  .attachment-box {{
    margin-top: 22px;
    padding: 12px 16px;
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #1e3a8a;
    border-radius: 4px;
    font-size: 13.5px;
    color: #334155;
    line-height: 1.5;
  }}
</style>
</head>
<body>
  <div class="header-block">
    <div class="name">VINAYAK GANGAN</div>
    <div class="contact">vinayak.gangan14@gmail.com | Nigeria | Open to Relocation</div>
  </div>
  {body_inner}
  <div class="attachment-box">
    <strong>Attached Documents (PDF):</strong><br>
    &bull; Vinayak_Gangan_Cover_Letter.pdf<br>
    &bull; Vinayak_Gangan_Resume.pdf
  </div>
</body>
</html>"""

    return clean_plain, html_email

test_md = """# VINAYAK GANGAN
**vinayak.gangan14@gmail.com | Nigeria**

Dear Julie,

I am writing to express my strong interest in the **Senior Production Manager** role at **Bell Recruitment**.

My experience includes measurable operational improvements:
* **Batch Cycle Time:** Reduced batch cycle time from **36 hours down to 28 hours**.
* **Yield Improvement:** Improved batch yield by **200 kg on an 8 MT batch**.

Yours sincerely,
**Vinayak Gangan**"""

plain, html = markdown_to_email_bodies(test_md)
print("--- PLAIN TEXT CHECK (Should have 0 asterisks) ---")
print(plain)
assert "**" not in plain, "Error: asterisks found in plain text!"

print("\n--- HTML TEXT CHECK (Should have 0 asterisks and Times New Roman font) ---")
print("Times New Roman present:", "Times New Roman" in html)
assert "**" not in html, "Error: asterisks found in HTML!"
print("Test passed with 100% success!")
