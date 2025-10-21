# Gemini CLI based implementation (uses subprocess to call gemini)
import subprocess
import argparse
import os
from .utils import clean_html, save_markdown

def run_command(cmd):
    print(f"Running: {cmd}")
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        print('Command failed:', res.stderr)
    return res

def fetch_with_gemini(url, workdir='tmp'):
    os.makedirs(workdir, exist_ok=True)
    raw_path = os.path.join(workdir, 'raw.html')
    # gemini fetch --url "<url>" --output raw.html
    cmd = f'gemini fetch --url "{url}" --output "{raw_path}"'
    run_command(cmd)
    if os.path.exists(raw_path):
        with open(raw_path, 'r', encoding='utf-8') as f:
            html = f.read()
        return html, raw_path
    return None, None

def process_and_translate(url, out_dir='output'):
    html, raw_path = fetch_with_gemini(url)
    if not html:
        print('Failed to fetch with Gemini.')
        return
    text = clean_html(html)
    os.makedirs(out_dir, exist_ok=True)
    content_path = os.path.join(out_dir, 'content.txt')
    with open(content_path, 'w', encoding='utf-8') as f:
        f.write(text)
    # translate using gemini translate
    zh_path = os.path.join(out_dir, 'zh.md')
    en_path = os.path.join(out_dir, 'en.md')
    cmd_zh = f'gemini translate "{content_path}" --target zh --output "{zh_path}"'
    cmd_en = f'gemini translate "{content_path}" --target en --output "{en_path}"'
    run_command(cmd_zh)
    run_command(cmd_en)
    # combine
    bilingual = os.path.join(out_dir, 'bilingual.md')
    cmd_combine = f'gemini combine "{zh_path}" "{en_path}" --style parallel --output "{bilingual}"'
    run_command(cmd_combine)
    print('Done. Outputs in', out_dir)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True, help='URL to fetch')
    parser.add_argument('--out', default='output', help='Output directory')
    args = parser.parse_args()
    process_and_translate(args.url, args.out)
