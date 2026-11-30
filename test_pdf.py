from xhtml2pdf import pisa
import os

test_html = """<!DOCTYPE html>
<html>
<head>
<style>
  @page { size: letter portrait; margin: 1.5cm; }
  body { font-family: Helvetica, Arial, sans-serif; font-size: 10pt; color: #1e293b; }
  h1 { font-size: 18pt; color: #1e3a8a; text-align: center; margin-bottom: 2px; }
  .contact { text-align: center; font-size: 9pt; color: #64748b; margin-bottom: 15px; }
  h2 { font-size: 11pt; color: #1e3a8a; border-bottom: 1px solid #cbd5e1; margin-top: 12px; }
  p, li { font-size: 9.5pt; line-height: 1.4; }
</style>
</head>
<body>
  <h1>VINAYAK GANGAN</h1>
  <div class="contact">vinayak.gangan14@gmail.com | Nigeria | Open to Relocation</div>
  <h2>Executive Summary</h2>
  <p>Proven Operations Leader managing 2,000 MT/month chemical and polymer manufacturing operations.</p>
</body>
</html>"""

out_path = "data/generated_docs/test_sample.pdf"
with open(out_path, "wb") as f:
    res = pisa.CreatePDF(test_html, dest=f)

print("PDF Created successfully:", res.err == 0, "Size:", os.path.getsize(out_path), "bytes")
