# file_integrity_monitor.py - File Integrity Monitor
# Watches a folder and detects any changes to files inside it

import os        # os = lets us interact with the operating system
                 # like reading folders and file information

import hashlib   # hashlib = lets us generate hash fingerprints
                 # a hash is a unique code generated from a file's contents
                 # if the file changes even by one letter, the hash changes completely

import json      # json = lets us save and load data in a structured format
                 # we use it to save our snapshots to a file

from datetime import datetime  # lets us record the time changes were detected

# ── SETTINGS ──────────────────────────────────────────────────
FOLDER_TO_WATCH = 'watched-folder'   # the folder we are monitoring
SNAPSHOT_FILE = 'snapshot.json'      # file where we save our fingerprints

# ── GENERATE A HASH FINGERPRINT ───────────────────────────────
def get_file_hash(filepath):
    '''
    Reads a file and generates a unique hash fingerprint.
    Think of it like a digital DNA for the file.
    If even one character in the file changes,
    the hash will be completely different.
    We use SHA256 which is the same algorithm used in blockchain.
    '''
    hasher = hashlib.sha256()  # create a SHA256 hash object

    try:
        with open(filepath, 'rb') as f:  # open file in binary mode (rb)
            # rb means read binary - reads the raw bytes of the file
            # this works for ALL file types: txt, pdf, images, etc
            content = f.read()           # read the entire file
            hasher.update(content)       # feed the content to the hasher
        return hasher.hexdigest()        # return the hash as a string of letters and numbers
    except (IOError, OSError):
        return None  # return None if file cannot be read

# ── TAKE A SNAPSHOT OF THE FOLDER ─────────────────────────────
def take_snapshot(folder):
    '''
    Scans every file in the watched folder and records
    the filename and its hash fingerprint.
    Returns a dictionary like:
    {
        "document1.txt": "a3f5c2d...",
        "document2.txt": "b8e1f4a...",
        "config.txt":    "c2d9e7b..."
    }
    '''
    snapshot = {}  # empty dictionary to store our results

    for filename in os.listdir(folder):
        # os.listdir() lists every file in the folder
        # like running ls in the terminal

        filepath = os.path.join(folder, filename)
        # os.path.join() builds the full path to the file
        # e.g. watched-folder/document1.txt

        if os.path.isfile(filepath):
            # os.path.isfile() checks if it is a file (not a subfolder)
            snapshot[filename] = get_file_hash(filepath)
            # add the filename and its hash to our dictionary

    return snapshot

# ── SAVE SNAPSHOT TO FILE ─────────────────────────────────────
def save_snapshot(snapshot):
    '''
    Saves the snapshot dictionary to a JSON file on disk.
    This is our "baseline" - the record of how files looked
    before any changes happened.
    '''
    with open(SNAPSHOT_FILE, 'w') as f:
        json.dump(snapshot, f, indent=4)
        # json.dump() converts the dictionary to JSON format and saves it
        # indent=4 makes it nicely formatted and readable
    print(f'  Snapshot saved to {SNAPSHOT_FILE}')

# ── LOAD SNAPSHOT FROM FILE ───────────────────────────────────
def load_snapshot():
    '''
    Loads a previously saved snapshot from disk.
    Returns None if no snapshot exists yet.
    '''
    if not os.path.exists(SNAPSHOT_FILE):
        # os.path.exists() checks if the file exists
        return None  # no snapshot taken yet

    with open(SNAPSHOT_FILE, 'r') as f:
        return json.load(f)
        # json.load() reads the JSON file and converts it back to a dictionary

# ── COMPARE TWO SNAPSHOTS ─────────────────────────────────────
def compare_snapshots(old, new):
    '''
    Compares two snapshots and finds:
    - Files that were MODIFIED (same name, different hash)
    - Files that were DELETED (in old snapshot but not in new)
    - Files that were ADDED (in new snapshot but not in old)
    '''
    modified = []  # files whose hash changed
    deleted  = []  # files in old but not in new
    added    = []  # files in new but not in old

    # check for modified and deleted files
    for filename, old_hash in old.items():
        # loop through every file in the OLD snapshot
        if filename not in new:
            deleted.append(filename)
            # file was in old snapshot but not in new = it was deleted
        elif new[filename] != old_hash:
            modified.append(filename)
            # file exists in both but hash is different = it was modified

    # check for added files
    for filename in new:
        if filename not in old:
            added.append(filename)
            # file is in new snapshot but not in old = it was added

    return modified, deleted, added

# ── PRINT THE REPORT ──────────────────────────────────────────
def print_report(modified, deleted, added):
    '''
    Prints a clear report of all detected changes.
    '''
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # datetime.now() gets the current date and time
    # strftime formats it as a readable string

    print('\n' + '=' * 60)
    print('  FILE INTEGRITY MONITOR - SCAN REPORT')
    print('=' * 60)
    print(f'  Scan time : {timestamp}')
    print(f'  Folder    : {FOLDER_TO_WATCH}')
    print('=' * 60)

    if not modified and not deleted and not added:
        print('\n  All clear! No changes detected.')
    else:
        print(f'\n  ALERT! Changes detected:\n')

        if modified:
            print(f'  [!] MODIFIED FILES ({len(modified)}):')
            for f in modified:
                print(f'      * {f} -- file contents were changed')

        if deleted:
            print(f'\n  [!] DELETED FILES ({len(deleted)}):')
            for f in deleted:
                print(f'      * {f} -- file has been removed')

        if added:
            print(f'\n  [+] NEW FILES ADDED ({len(added)}):')
            for f in added:
                print(f'      * {f} -- new file detected')

    print('\n' + '=' * 60 + '\n')

# ── MAIN PROGRAM ──────────────────────────────────────────────
def main():
    print('\n' + '=' * 60)
    print('  FILE INTEGRITY MONITOR')
    print('=' * 60)
    print(f'  Watching folder: {FOLDER_TO_WATCH}\n')

    # check the watched folder actually exists
    if not os.path.exists(FOLDER_TO_WATCH):
        print(f'  ERROR: Folder not found: {FOLDER_TO_WATCH}')
        print(f'  Please create the folder first.')
        return

    print('  Choose an option:')
    print('  1 - Take a new baseline snapshot')
    print('  2 - Scan for changes since last snapshot')
    choice = input('\n  Enter 1 or 2: ').strip()

    if choice == '1':
        # take a fresh snapshot and save it
        print(f'\n  Taking snapshot of {FOLDER_TO_WATCH}...')
        snapshot = take_snapshot(FOLDER_TO_WATCH)
        save_snapshot(snapshot)
        print(f'  Recorded {len(snapshot)} files.')
        print('  Baseline saved! Run option 2 to detect future changes.')

    elif choice == '2':
        # load old snapshot and compare with current state
        old_snapshot = load_snapshot()

        if old_snapshot is None:
            print('\n  No baseline snapshot found!')
            print('  Please run option 1 first to take a baseline snapshot.')
            return

        print(f'\n  Scanning {FOLDER_TO_WATCH} for changes...')
        new_snapshot = take_snapshot(FOLDER_TO_WATCH)
        modified, deleted, added = compare_snapshots(old_snapshot, new_snapshot)
        print_report(modified, deleted, added)

    else:
        print('  Invalid choice. Please enter 1 or 2.')

if __name__ == '__main__':
    main()