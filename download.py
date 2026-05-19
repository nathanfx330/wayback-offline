import os
import subprocess
from datetime import datetime
import waybackpy

# Waybackpy requires a user agent to query the CDX API without getting blocked
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OfflineReconstruction/1.0"

def download_snapshot(url, year):
    print(f"[*] Searching for snapshots of {url} around {year}...")
    
    # Target mid-year to get a representative snapshot
    target_date = datetime(year, 6, 15) 
    wb = waybackpy.WaybackMachineCDXServerAPI(url, USER_AGENT)
    
    try:
        # Fetch the closest snapshot
        closest = wb.near(year=target_date.year, month=target_date.month, day=target_date.day)
        timestamp = closest.timestamp
        archive_url = closest.archive_url
        
        print(f"[+] Found closest snapshot: {closest.datetime_timestamp}")
        print(f"[+] Archive URL: {archive_url}")
        print(f"[*] Starting bulk download via waybackpack...")
        
        # Ensure the master archives directory exists
        os.makedirs("archives", exist_ok=True)
        
        # Create a safe directory name and place it inside the archives folder
        safe_domain = url.replace("http://", "").replace("https://", "").replace("/", "_").replace("www.", "")
        folder_name = f"archive_{safe_domain}_{timestamp}"
        output_dir = os.path.join("archives", folder_name)
        
        # Build the waybackpack command using from-date and to-date for a specific snapshot
        command = [
            "waybackpack",
            url,
            "--from-date", timestamp,
            "--to-date", timestamp,
            "--follow-redirects",       # Chases down 301/302 redirects instead of saving empty files
            "--user-agent", USER_AGENT, # Pass our custom User-Agent to avoid API blocking
            "--max-retries", "5",       # Retry on temporary Archive.org server errors
            "--progress",               # Shows a verbose progress bar
            "-d", output_dir
        ]
        
        # Execute the download
        subprocess.run(command, check=True)
        
        print(f"\n[+] Download complete!")
        print(f"[+] Files saved locally to directory: {output_dir}")
        
        # Return the output directory so main.py can use it automatically
        return output_dir
        
    except waybackpy.exceptions.NoCDXRecordFound:
        print(f"[-] No snapshots found for {url} near {year}.")
        return None
    except subprocess.CalledProcessError as e:
        print(f"[-] Error during download process: {e}")
        return None
    except Exception as e:
        print(f"[-] An unexpected error occurred: {e}")
        return None

if __name__ == "__main__":
    print("=== Wayback Machine Offline Downloader ===")
    target_url = input("Enter the URL to archive (e.g., example.com): ").strip()
    target_year = int(input("Enter the target year (e.g., 2010): ").strip())
    
    download_snapshot(target_url, target_year)