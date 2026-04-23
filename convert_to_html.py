import markdown
import os

def convert_md_to_html(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Extensions for better HTML (tables, code highlighting, etc.)
    html_body = markdown.markdown(text, extensions=['tables', 'fenced_code', 'codehilite'])
    
    # Premium CSS
    css = """
    body {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
        line-height: 1.6;
        color: #333;
        max-width: 900px;
        margin: 40px auto;
        padding: 0 20px;
        background-color: #f9fafb;
    }
    h1, h2, h3 {
        color: #111827;
        margin-top: 1.5em;
    }
    h1 {
        font-size: 2.5em;
        border-bottom: 2px solid #3b82f6;
        padding-bottom: 0.3em;
        text-align: center;
        background: linear-gradient(90deg, #1e3a8a, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    h2 {
        border-left: 5px solid #3b82f6;
        padding-left: 15px;
        background: rgba(59, 130, 246, 0.05);
        padding-top: 10px;
        padding-bottom: 10px;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 25px 0;
        font-size: 0.9em;
        box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        overflow: hidden;
        background: white;
    }
    table thead tr {
        background-color: #1e3a8a;
        color: #ffffff;
        text-align: left;
        font-weight: bold;
    }
    table th, table td {
        padding: 12px 15px;
        border-bottom: 1px solid #edf2f7;
    }
    table tbody tr:nth-of-type(even) {
        background-color: #f3f4f6;
    }
    table tbody tr:last-of-type {
        border-bottom: 2px solid #1e3a8a;
    }
    table tbody tr:hover {
        background-color: #ebf4ff;
    }
    code {
        background-color: #edf2f7;
        padding: 2px 5px;
        border-radius: 4px;
        font-family: 'Fira Code', monospace;
        font-size: 0.9em;
    }
    pre {
        background-color: #1a202c;
        color: #e2e8f0;
        padding: 20px;
        border-radius: 10px;
        overflow-x: auto;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    pre code {
        background-color: transparent;
        padding: 0;
        color: inherit;
    }
    .container {
        background: white;
        padding: 40px;
        border-radius: 15px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
    }
    a {
        color: #2563eb;
        text-decoration: none;
    }
    a:hover {
        text-decoration: underline;
    }
    blockquote {
        border-left: 4px solid #3b82f6;
        margin: 1.5em 10px;
        padding: 0.5em 10px;
        color: #4a5568;
        background: #f0f7ff;
    }
    """
    
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Survey Analysis Comparison: R vs Python</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>{css}</style>
</head>
<body>
    <div class="container">
        {html_body}
    </div>
</body>
</html>"""

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_html)
    print(f"Successfully converted {input_file} to {output_file}")

if __name__ == "__main__":
    convert_md_to_html('survey_svy_comparison.md', 'survey_svy_comparison.html')
    convert_md_to_html('comparacao_survey_svy.md', 'comparacao_survey_svy.html')


