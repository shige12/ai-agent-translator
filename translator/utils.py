import os
import re
from bs4 import BeautifulSoup
from readability import Document

def clean_html(html: str) -> str:
    """Extract main text from HTML using readability and BeautifulSoup cleaning."""
    doc = Document(html)
    summary_html = doc.summary()
    soup = BeautifulSoup(summary_html, "html.parser")
    # remove scripts, styles
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    text = soup.get_text(separator='\n')
    # normalize whitespace
    text = re.sub(r'\n\s+\n', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def save_markdown(filename: str, content: str):
    os.makedirs(os.path.dirname(filename) or '.', exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
