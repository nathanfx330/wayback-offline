import os
import sys

# Import our custom modules
from download import download_snapshot
from normalize import process_directory as normalize_directory
from fetch_assets import process_assets
from render import process_renders

def select_archive_directory():
    """Scans the archives folder and lets the user pick a directory from a numbered list."""
    archives_path = "archives"
    
    if not os.path.isdir(archives_path):
        print("[-] No 'archives' directory found. Please download a snapshot first.")
        return None
        
    folders = [f for f in os.listdir(archives_path) if os.path.isdir(os.path.join(archives_path, f))]
    
    if not folders:
        print("[-] The 'archives' directory is empty.")
        return None
        
    print("\nAvailable Archives:")
    for i, folder in enumerate(folders, 1):
        print(f"{i}. {folder}")
        
    while True:
        try:
            choice = input("\nSelect an archive by number (or 0 to cancel): ").strip()
            if choice == '0':
                return None
            
            index = int(choice) - 1
            if 0 <= index < len(folders):
                return os.path.join(archives_path, folders[index])
            else:
                print("[-] Invalid number. Please select a number from the list.")
        except ValueError:
            print("[-] Invalid input. Please enter a number.")

def main():
    while True:
        print("\n=== Wayback Offline Reconstruction Toolkit ===")
        print("1. Download a Website Snapshot")
        print("2. Normalize an Offline Archive (Fix Links & Remove UI)")
        print("3. Fetch Missing Assets (Images & CSS)")
        print("4. Render an Offline Archive to PNGs")
        print("5. Run Full Pipeline (Download -> Normalize -> Fetch Assets -> Render)")
        print("0. Exit")
        
        choice = input("\nSelect an option (0-5): ").strip()
        
        if choice == '1':
            url = input("Enter the URL to archive (e.g., example.com): ").strip()
            year = int(input("Enter the target year (e.g., 2010): ").strip())
            download_snapshot(url, year)
            
        elif choice == '2':
            target_dir = select_archive_directory()
            if target_dir:
                normalize_directory(target_dir)

        elif choice == '3':
            target_dir = select_archive_directory()
            if target_dir:
                process_assets(target_dir)
            
        elif choice == '4':
            target_dir = select_archive_directory()
            if target_dir:
                process_renders(target_dir)
            
        elif choice == '5':
            url = input("Enter the URL to archive (e.g., example.com): ").strip()
            year = int(input("Enter the target year (e.g., 2010): ").strip())
            
            print("\n--- STEP 1: DOWNLOADING ---")
            # Capture the output directory automatically
            target_dir = download_snapshot(url, year)
            
            # Check if the download succeeded and returned a valid directory
            if target_dir and os.path.isdir(target_dir):
                print("\n--- STEP 2: NORMALIZING ---")
                normalize_directory(target_dir)
                
                print("\n--- STEP 3: FETCHING ASSETS ---")
                process_assets(target_dir)
                
                print("\n--- STEP 4: RENDERING ---")
                process_renders(target_dir)
                
                print("\n[+] Full pipeline complete!")
            else:
                print("\n[-] Download failed or directory not found. Pipeline aborted.")
                
        elif choice == '0':
            print("Exiting toolkit. Goodbye!")
            sys.exit(0)
            
        else:
            print("[-] Invalid choice. Please try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Process interrupted by user. Exiting...")
        sys.exit(0)