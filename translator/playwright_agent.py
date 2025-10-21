# Playwright + MCP implementation
import argparse
import os
from playwright.sync_api import sync_playwright
from .utils import clean_html, save_markdown
try:
    from mcp import MCPClient
except Exception:
    MCPClient = None

def extract_content_playwright(url, timeout=60000):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=timeout)
        # try common article selectors
        content = page.evaluate("""() => {
            const selectors = ['article', 'main', '.post', '.entry', '.content', '#main', '.article'];
            for (const s of selectors) {
                const el = document.querySelector(s);
                if (el && el.innerText.trim().length > 200) return el.innerHTML;
            }
            return document.documentElement.innerHTML;
        }""")
        browser.close()
        return content

def translate_with_mcp(text, target_lang='Chinese'):
    if MCPClient is None:
        raise RuntimeError('MCPClient not installed or unavailable.')
    client = MCPClient(endpoint=os.getenv('MCP_ENDPOINT'))
    prompt = f'Translate the following text to {target_lang}:\n\n{text}'
    return client.run(prompt)

def process_and_translate(url, out_dir='output'):
    html = extract_content_playwright(url)
    text = clean_html(html)
    os.makedirs(out_dir, exist_ok=True)
    content_path = os.path.join(out_dir, 'content.txt')
    with open(content_path, 'w', encoding='utf-8') as f:
        f.write(text)
    # attempt translations: if MCP available use it; otherwise leave content.txt for manual translation
    try:
        zh = translate_with_mcp(text, 'Chinese')
        en = translate_with_mcp(text, 'English')
        save_markdown(os.path.join(out_dir, 'zh.md'), zh)
        save_markdown(os.path.join(out_dir, 'en.md'), en)
        save_markdown(os.path.join(out_dir, 'bilingual.md'), '# English\n\n' + en + '\n\n---\n\n# 中文\n\n' + zh)
        print('Translations saved in', out_dir)
    except RuntimeError as e:
        print('MCP not available:', e)
        print('Content extracted to', content_path, '— please translate manually or configure MCP.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True, help='URL to fetch')
    parser.add_argument('--out', default='output', help='Output directory')
    args = parser.parse_args()
    process_and_translate(args.url, args.out)
