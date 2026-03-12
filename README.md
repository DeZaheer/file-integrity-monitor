# File Integrity Monitor

A Python security tool that monitors a folder for any changes
to its files. Detects modifications, deletions, and new files
by comparing SHA256 hash fingerprints against a saved baseline.

## What it does
- Takes a baseline snapshot of all files in a watched folder
- Generates a unique SHA256 hash fingerprint for every file
- Detects files that have been modified
- Detects files that have been deleted
- Detects new files that have been added
- Reports all changes with timestamps

## How it works
A hash is a unique digital fingerprint generated from a file's
contents. If even one character in the file changes, the hash
changes completely. This makes it impossible to secretly modify
a file without being detected.

## How to run it
```bash
python file_integrity_monitor.py
```

## Usage
- Choose option 1 to take a baseline snapshot
- Make some changes to files in the watched folder
- Choose option 2 to scan for changes

## Real world use case
This is how enterprise tools like Tripwire and OSSEC work.
They are used in hospitals, banks and government systems to
detect hackers tampering with critical files.

## Technologies Used
- Python 3
- hashlib (SHA256 hashing)
- json (saving snapshots)
- os (file system interaction)
- No extra installations needed