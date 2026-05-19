import os
import re
import hashlib
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OfflineReconstruction/1.0"

def get_safe_filename(url):
    """Generates a unique, safe filename for an asset based on its URL."""
    parsed = urlparse(url)
    basename = os.path.basename(parsed.path)
    if not basename:
        basename = "asset_file"
    
    # Prepend a short hash of the URL to prevent overwriting files with the same name
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()[:8]
    return f"{url_hash}_{basename}"

def download_asset(original_url, timestamp, save_path):
    """Downloads the raw asset from the Wayback Machine."""
    # The 'id_' modifier tells Wayback to send the raw, unmodified file (perfect for images/CSS)
    wayback_url = f"https://web.archive.org/web/{timestamp}id_/{original_url}"
    
    print(f"      -> Requesting from Wayback: {wayback_url}")
    
    headers = {"User-Agent": USER_AGENT}
    try:
        response = requests.get(wayback_url, headers=headers, timeout=15)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            print(f"      [+] SUCCESS: Saved to {os.path.basename(save_path)}")
            return True
        else:
            print(f"      [-] FAILED: HTTP Status {response.status_code}")
            return False
    except Exception as e:
        print(f"      [-] ERROR: {e}")
        return False

def process_assets(directory):
    if not os.path.exists(directory):
        print(f"[-] Directory not found: {directory}")
        return

    # Extract domain and timestamp from the folder name
    folder_name = os.path.basename(os.path.normpath(directory))
    match = re.search(r'archive_(.*)_(\d{14})', folder_name)
    
    if not match:
        print("[-] Could not parse domain and timestamp from directory name. Skipping asset fetch.")
        return
        
    domain = match.group(1)
    timestamp = match.group(2)
    base_url = f"http://{domain}"
    
    # Create the local assets directory
    assets_dir = os.path.join(directory, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    
    print(f"\n[*] FETCHING MISSING ASSETS for {domain} (Snapshot: {timestamp})")
    
    # Walk through HTML files
    for root, _, files in os.walk(directory):
        if "assets" in root or "_renders" in root:
            continue
            
        for file in files:
            if file.lower().endswith('.html') or file.lower().endswith('.htm'):
                filepath = os.path.join(root, file)
                print(f"\n  [*] Scanning file: {file}")
                
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    
                soup = BeautifulSoup(content, 'lxml')
                changed = False
                
                # We will build a list of tuples: (Tag_Object, Attribute_Name)
                assets_to_fetch = []
                
                # 1. Standard Images, Scripts, and CSS
                for tag in soup.find_all(['img', 'script']):
                    if tag.has_attr('src'):
                        assets_to_fetch.append((tag, 'src'))
                        
                for tag in soup.find_all('link', rel=lambda x: x and 'stylesheet' in x.lower()):
                    if tag.has_attr('href'):
                        assets_to_fetch.append((tag, 'href'))
                        
                # 2. Image Inputs (Search buttons in the early 2000s)
                for tag in soup.find_all('input', type=lambda t: t and t.lower() == 'image'):
                    if tag.has_attr('src'):
                        assets_to_fetch.append((tag, 'src'))
                        
                # 3. Retro Table/Body Backgrounds (Very common in late 90s / early 00s)
                for tag in soup.find_all(['body', 'table', 'td', 'tr', 'th']):
                    if tag.has_attr('background'):
                        assets_to_fetch.append((tag, 'background'))
                
                print(f"    -> Found {len(assets_to_fetch)} potential asset(s) to process.")
                
                for tag, attr in assets_to_fetch:
                    original_link = tag.get(attr)
                    
                    # Skip empty links, data URIs, internal anchors, or files we already localized
                    if not original_link or original_link.startswith(('data:', '#', 'javascript:', 'assets/')):
                        continue
                        
                    # Skip Wayback-injected banner assets that normalize.py might have missed
                    if 'archive.org' in original_link or 'banner-styles' in original_link or 'donations.css' in original_link:
                        print(f"    -> SKIPPING Wayback Artifact: {original_link}")
                        continue
                        
                    print(f"    -> Processing: {original_link}")
                        
                    # Resolve relative URLs (like /images/logo.gif) to absolute URLs
                    absolute_url = urljoin(base_url, original_link)
                    
                    filename = get_safe_filename(absolute_url)
                    save_path = os.path.join(assets_dir, filename)
                    
                    # Download it if we haven't already
                    if not os.path.exists(save_path):
                        success = download_asset(absolute_url, timestamp, save_path)
                    else:
                        print(f"      [+] CACHED: Already downloaded as {filename}")
                        success = True
                        
                    if success:
                        # Rewire the HTML to point to the local file
                        relative_html_path = os.path.relpath(assets_dir, root)
                        tag[attr] = os.path.join(relative_html_path, filename).replace('\\', '/')
                        changed = True
                        
                # Save the updated HTML
                if changed:
                    print(f"  [+] Saving updated HTML for {file} with localized links.")
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(str(soup))
                        
    print("\n[+] Asset fetching and rewiring complete!")

if __name__ == "__main__":
    print("=== Offline Asset Fetcher ===")
    target_dir = input("Enter the path to your downloaded archive directory: ").strip()
    process_assets(target_dir)