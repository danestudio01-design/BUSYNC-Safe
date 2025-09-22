# BUSyncPrimeDirectory-Safe.py
# An enhanced Python script to synchronize directories, with a crucial safety
# feature: it verifies that the destination drive's name contains a backup-
# related keyword before allowing a sync with the --delete flag.

import subprocess
import os
import time

# --- CONFIGURATION ---

# 1. Source Directory: The primary folder with your data.
#    The trailing slash `/` is important.
#    Example: "/Volumes/PrimarySSD/MyData/"
SOURCE_DIRECTORY = "/path/to/your/source_directory/"

# 2. Destination Directory: The folder on your backup drive.
#    Example: "/Volumes/BackupHD/MyDataBackup/"
DESTINATION_DIRECTORY = "/path/to/your/destination_directory/"

# 3. Dry Run Mode:
#    If True, simulates the sync. Set to False for the real sync.
DRY_RUN = True

# 4. SAFETY CONFIGURATION: Allowed keywords in the destination drive name.
#    The script will abort if the destination volume name does not contain
#    one of these (case-insensitive) strings.
SAFE_KEYWORDS = ['backup', '-bu', '_bu']

# --- SCRIPT LOGIC ---

def get_volume_name(path):
    """
    Extracts the volume name from a macOS path (e.g., /Volumes/DriveName/...).
    Returns the drive name or None if the path is not on an external volume.
    """
    if not path.startswith('/Volumes/'):
        return None

    # Normalize path to handle trailing slashes and split it into parts
    parts = os.path.normpath(path).split(os.sep)

    # The volume name is the component after '/Volumes/' (parts[2])
    if len(parts) > 2:
        return parts[2]
    return None

def run_safe_directory_sync():
    """
    Performs validation, including the destination drive name check,
    and then executes the rsync command.
    """
    print("--- Starting Safe Prime Directory Sync Script ---")
    print(f"Source:      {SOURCE_DIRECTORY}")
    print(f"Destination: {DESTINATION_DIRECTORY}")

    # --- SAFETY CHECK 1: Destination Drive Name ---
    print("\nVerifying destination drive safety...")
    dest_volume = get_volume_name(DESTINATION_DIRECTORY)

    if not dest_volume:
        print("\nFATAL ERROR: Destination path is not on a recognized external volume.")
        print("For safety, this script can only sync to paths starting with '/Volumes/'.")
        print("Operation Aborted.")
        return

    if not any(keyword.lower() in dest_volume.lower() for keyword in SAFE_KEYWORDS):
        print("\nFATAL ERROR: Destination drive name does not meet safety criteria.")
        print(f"The drive name '{dest_volume}' does not contain any of the required keywords: {SAFE_KEYWORDS}")
        print("This is a safeguard to prevent accidental data loss on a non-backup drive.")
        print("Operation Aborted.")
        return

    print(f"✅ Safety check passed. Destination drive '{dest_volume}' is a valid backup target.")

    # --- SAFETY CHECK 2: Path Existence ---
    if not os.path.isdir(SOURCE_DIRECTORY):
        print(f"\nERROR: Source directory not found at {SOURCE_DIRECTORY}")
        return
    if not os.path.isdir(DESTINATION_DIRECTORY):
        print(f"\nERROR: Destination directory not found at {DESTINATION_DIRECTORY}")
        print("Please create it first before running the script.")
        return

    # Construct the rsync command.
    rsync_command = [
        'rsync', '-av', '--progress', '--delete',
        SOURCE_DIRECTORY, DESTINATION_DIRECTORY
    ]

    if DRY_RUN:
        rsync_command.insert(1, '--dry-run')
        print("\n*** RUNNING IN DRY-RUN MODE. NO FILES WILL BE CHANGED. ***\n")
    else:
        # --- SAFETY CHECK 3: Final User Confirmation (Live Mode Only) ---
        source_volume = get_volume_name(SOURCE_DIRECTORY) or "local storage"
        source_dir_name = os.path.basename(os.path.normpath(SOURCE_DIRECTORY))
        dest_dir_name = os.path.basename(os.path.normpath(DESTINATION_DIRECTORY))

        print("\n" + "="*60)
        print("!! FINAL CONFIRMATION REQUIRED !!".center(60))
        print("="*60)
        print(f"Source:      '{source_dir_name}' on drive '{source_volume}'")
        print(f"Destination: '{dest_dir_name}' on drive '{dest_volume}'")
        print("\nThe destination will be modified to become an exact mirror of the source.")
        print("This may involve DELETING files in the destination.")

        while True:
            confirm = input("\nAre you sure you want to continue? [yes/no]: ").lower()
            if confirm in ['yes', 'y']:
                print("Confirmation received. Proceeding with sync...")
                break
            elif confirm in ['no', 'n']:
                print("Operation aborted by user.")
                return
            else:
                print("Invalid input. Please type 'yes' or 'no'.")

    # Execute the command.
    try:
        print(f"Executing command: {' '.join(rsync_command)}\n")
        subprocess.run(rsync_command, check=True)
        print("\n--- Directory Sync Completed Successfully! ---")
    except subprocess.CalledProcessError as e:
        print(f"\n--- ERROR during rsync operation: {e} ---")
    except KeyboardInterrupt:
        print("\n--- Sync operation cancelled by user. ---")

if __name__ == "__main__":
    run_safe_directory_sync()