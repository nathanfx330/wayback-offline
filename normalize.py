import os
import re
from bs4 import BeautifulSoup

def normalize_html_file(filepath):
    print(f"  [*] Processing: {filepath}")
    
    # Open and read the HTML file, ignoring strict encoding errors common in older web pages
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Use lxml parser for robust handling of broken/historical HTML
    soup = BeautifulSoup(content, 'lxml')
    
    # 1. Remove Wayback Machine UI elements (the top banner and print headers)
    ui_elements_to_remove = [
        {'id': 'wm-ipp-base'},
        {'id': 'wm-ipp-print'},
        {'id': '_wm-ext-block'},
        {'class': 'wm-ipp'} # Catch-all for class-based injections
    ]
    
    for attrs in ui_elements_to_remove:
        for element in soup.find_all(attrs=attrs):
            element.decompose()

    # 2. Remove Wayback Machine injected scripts
    for script in soup.find_all('script'):
        if script.get('src') and 'archive.org' in script['src']:
            script.decompose()
        elif script.string and ('__wm' in script.string or 'Wayback' in script.string):
            script.decompose()

    # 3. Clean up links (href and src)
    # Strip the Wayback /web/[timestamp]/ prefix to revert to original URLs
    wayback_regex = re.compile(r'^(?:https?://web\.archive\.org)?/web/\d+(?:im_|js_|cs_|id_)?/(.*)$')

    tags_to_check = {
        'a': 'href',
        'link': 'href',
        'img': 'src',
        'script': 'src'
    }

    for tag, attr in tags_to_check.items():
        for element in soup.find_all(tag):
            link = element.get(attr)
            if link:
                match = wayback_regex.search(link)
                if match:
                    original_url = match.group(1)
                    element[attr] = original_url

    # Save the cleaned HTML back to the file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(str(soup))

def process_directory(directory):
    if not os.path.exists(directory):
        print(f"[-] Directory not found: {directory}")
        return

    print(f"[*] Starting normalization in: {directory}")
    html_files_found = 0

    # Walk through all folders and subfolders
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.html') or file.lower().endswith('.htm'):
                filepath = os.path.join(root, file)
                normalize_html_file(filepath)
                html_files_found += 1

    if html_files_found == 0:
        print("[-] No HTML files found in the specified directory.")
    else:
        print(f"\n[+] Normalization complete! Processed {html_files_found} HTML files.")

if __name__ == "__main__":
    print("=== Offline Archive Normalizer ===")
    print("This will strip Wayback toolbars and clean URLs for offline viewing.")
    target_dir = input("Enter the path to your downloaded archive directory: ").strip()
    
    process_directory(target_dir)