# Variant B — File Systems

## Task 1: Incremental Backup

I created a Bash script called backup.sh.

The script uses rsync to copy files from the source
folder to the backup folder.

### Features

1. Incremental backup — only new or changed files
   are transferred.
2. Logging — operations are saved in backup.log.
3. Permission preservation — rsync -a preserves
   file permissions.
4. Restore mode — backed-up files can be restored.

### Commands

./backup.sh backup

Creates or updates the backup.

./backup.sh restore

Restores files from the backup.

### Conclusion

Incremental backup saves time because it avoids
copying files that have not changed.


## Task 2: Duplicate File Detection

I created a Python program called dedup.py.

The program finds files with identical contents using
SHA-256 hashes.

When duplicates are found, the program replaces
duplicate files with hard links to the original file.

### How It Works

1. Read files from a folder.
2. Calculate a SHA-256 hash for each file.
3. Find files with matching hashes.
4. Replace duplicate files with hard links.
5. Calculate the logical size of deduplicated files.

### Commands

python3 dedup.py duplicates

ls -li duplicates/

### Results

Files with identical contents now share the same
inode number.

This can reduce disk space usage because multiple
filenames can share one copy of the file data.

### Conclusion

Deduplication helps reduce repeated data on a disk.
Hard links allow multiple filenames to reference
the same file data.



## Task 3: Disk Allocation Simulation

I created a Python program that simulates three
disk allocation methods.

### Contiguous Allocation
Stores file blocks next to each other.
It supports fast random access but may fail
when free space is fragmented.

### Linked Allocation
Stores file blocks in different locations.
Each block points to the next block.
It avoids external fragmentation but random
access requires following pointers.

### Indexed Allocation
Uses a special index block containing the
addresses of all file data blocks.
It supports efficient random access but
requires additional storage for the index.

### Fragmentation Experiment
I simulated a disk containing 12 blocks.

The disk had 7 free blocks, but there were
no 4 consecutive free blocks.

Therefore, contiguous allocation could not
store a file requiring 4 blocks.

### Conclusion
Different allocation methods have different
advantages and disadvantages.

Contiguous allocation is fast, linked allocation
is flexible, and indexed allocation supports
efficient random access.

## Task 4: ext4 and Inode Exhaustion

I created a 16 MiB virtual disk using dd.

I formatted the disk using mkfs.ext4 and
mounted it using mount -o loop.

I configured a small number of inodes and
created many empty files.

### Commands

dd if=/dev/zero of=task12_disk.img bs=1M count=16

mkfs.ext4 -F -N 128 task12_disk.img

sudo mount -o loop task12_disk.img mounted_disk

df -h mounted_disk

df -i mounted_disk

### Results

After creating many empty files, the file
system ran out of available inodes.

Even though disk space remained available,
Linux could not create new files.

### Conclusion

Every file needs an inode.

A file system can report "No space left on
device" when all available inodes are used,
even if some storage space is still free.
