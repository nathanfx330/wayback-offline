import os
from pathlib import Path
from playwright.sync_api import sync_playwright

def block_external_requests(route):
    """
    Interceptor to block external network requests.
    Prevents the browser from hanging while trying to load dead external assets.
    """
    url = route.request.url
    if url.startswith("file://") or url.startswith("data:"):
        route.continue_()
    else:
        route.abort()

def render_html_to_image(html_file_path, output_dir):
    abs_path = os.path.abspath(html_file_path)
    file_url = f"file://{abs_path}"
    
    # Create a safe filename for the PNG based on the HTML file's relative path or name
    base_name = os.path.basename(html_file_path).replace('.html', '').replace('.htm', '')
    parent_dir_name = os.path.basename(os.path.dirname(abs_path))
    output_filename = f"{parent_dir_name}_{base_name}.png"
    output_path = os.path.join(output_dir, output_filename)

    with sync_playwright() as p:
        # Launch Chromium (Headless)
        browser = p.chromium.launch(headless=True)
        
        # Set viewport to standard 1080p width (height will expand for full_page=True)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        
        # Apply the offline network interceptor
        page.route("**/*", block_external_requests)

        print(f"[*] Loading: {abs_path}")
        try:
            # Use 'domcontentloaded' instead of 'networkidle' for offline files
            page.goto(file_url, wait_until="domcontentloaded", timeout=10000)
            
            # Wait a brief moment for local JavaScript/layout to settle
            page.wait_for_timeout(2000) 
            
            # Take the documentary-ready full page screenshot
            page.screenshot(path=output_path, full_page=True)
            print(f"[+] Render saved to: {output_path}")
            
        except Exception as e:
            print(f"[-] Error rendering {abs_path}: {e}")
            
        finally:
            browser.close()

def process_renders(target_dir):
    if not os.path.isdir(target_dir):
        print(f"[-] Directory not found: {target_dir}")
        return

    # Create a renders directory to store the output PNGs
    renders_dir = os.path.join(target_dir, "_renders")
    os.makedirs(renders_dir, exist_ok=True)
    print(f"[*] PNG renders will be saved to: {renders_dir}")

    # Walk directory and render all HTML files
    processed_count = 0
    for root, dirs, files in os.walk(target_dir):
        # Skip the renders directory itself
        if "_renders" in root:
            continue
            
        for file in files:
            if file.lower().endswith('.html') or file.lower().endswith('.htm'):
                file_path = os.path.join(root, file)
                render_html_to_image(file_path, renders_dir)
                processed_count += 1

    print(f"\n[+] Rendering complete! {processed_count} pages captured.")

if __name__ == "__main__":
    print("=== Offline Web Page Renderer ===")
    print("This will generate full-page, 1080p-width PNGs of your offline archive.")
    archive_dir = input("Enter the path to the downloaded archive directory: ").strip()
    
    process_renders(archive_dir)