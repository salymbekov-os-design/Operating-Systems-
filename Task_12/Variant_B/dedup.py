import os
import sys
import hashlib
from pathlib import Path
from collections import defaultdict


def calculate_hash(path):
    """Calculate SHA-256 hash of a file."""
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        while True:
            data = file.read(65536)

            if not data:
                break

            sha256.update(data)

    return sha256.hexdigest()


def find_duplicates(folder):
    """Group files by content hash."""
    groups = defaultdict(list)

    for path in sorted(Path(folder).rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue

        file_hash = calculate_hash(path)
        groups[file_hash].append(path)

    return groups


def remove_duplicates(folder):
    groups = find_duplicates(folder)
    saved_bytes = 0

    for file_hash, files in groups.items():

        if len(files) < 2:
            continue

        original = files[0]

        print(f"\nDuplicate group: {file_hash[:12]}...")
        print(f"Original: {original}")

        for duplicate in files[1:]:

            original_stat = original.stat()
            duplicate_stat = duplicate.stat()

            # Hard links must be on the same filesystem.
            if original_stat.st_dev != duplicate_stat.st_dev:
                print(f"Skipped (different filesystem): {duplicate}")
                continue

            # Already the same inode: no space to save.
            if original_stat.st_ino == duplicate_stat.st_ino:
                print(f"Already linked: {duplicate}")
                continue

            # Avoid silently changing file permissions/ownership.
            if (
                original_stat.st_mode != duplicate_stat.st_mode
                or original_stat.st_uid != duplicate_stat.st_uid
                or original_stat.st_gid != duplicate_stat.st_gid
            ):
                print(f"Skipped (different metadata): {duplicate}")
                continue

            # Check contents again before replacing a file.
            if calculate_hash(original) != calculate_hash(duplicate):
                print(f"Skipped (content changed): {duplicate}")
                continue

            # Save the duplicate size before replacing it.
            size = duplicate_stat.st_size

            # Create a temporary hard link, then atomically
            # replace the duplicate's directory entry.
            temp = duplicate.with_name(
                duplicate.name + f".dedup-{os.getpid()}"
            )

            try:
                if temp.exists() or temp.is_symlink():
                    print(f"Skipped (temporary path exists): {duplicate}")
                    continue

                os.link(original, temp)
                os.replace(temp, duplicate)

                # Logical bytes deduplicated, not exact disk usage.
                saved_bytes += size

                print(f"Linked: {duplicate}")
                print(f"Logical bytes saved: {size}")

            except OSError as error:
                print(f"Error processing {duplicate}: {error}")

                if temp.exists():
                    temp.unlink()

    print("\n==========================")
    print("Deduplication completed!")
    print(f"Total logical bytes saved: {saved_bytes}")
    print("==========================")


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python3 dedup.py <folder>")
        sys.exit(1)

    folder = Path(sys.argv[1])

    if not folder.is_dir():
        print("Error: Folder does not exist.")
        sys.exit(1)

    remove_duplicates(folder)
