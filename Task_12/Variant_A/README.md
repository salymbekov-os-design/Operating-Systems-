# Variant A — Linux File Systems

## Task 1: Directories, Files, and Inodes

I created three directories: Documents, Images, and Videos.

I created several files and used `ls -li` to display their metadata.

### Explanation

- Inode: A unique file identifier within a filesystem.
- Link count: Number of hard links pointing to the inode.
- Permissions: Defines who can read, write, or execute the file.
- Size: Shows the file size in bytes.

The `ls -li` command displays inode numbers and detailed file information.

## Task 2: Hard Links and Symbolic Links

I created an original file and two links.

- Hard link: Created using `ln`. It shares the same inode as the original file.
- Symbolic link: Created using `ln -s`. It points to the original file's path.

After deleting the original file:
- The hard link continued working.
- The symbolic link stopped working because its target path no longer existed.

Conclusion: Hard links refer to an inode, while symbolic links refer to a path.


## Task 3: File Permissions

Linux uses permissions to control file access.

There are three user categories:
- Owner
- Group
- Others

I used `chmod 640` to give the owner read/write access,
the group read-only access, and others no access.

I also used `chmod u=rw,g=r,o=` to demonstrate
symbolic permission notation.

I created a second user to test permissions.

Results:
- An unrelated user could not read the file.
- After joining the file's group, the second user could read it.
- The second user could not modify the file.

Conclusion: Linux permissions protect files by controlling
which users can read, write, or execute them.


## Task 4: Finding Files

I used the `find` command to search for files
based on their size and modification time.

### Commands

`find . -type f -size +1M`

Finds regular files larger than 1 MiB.

`find . -type f -mtime -1`

Finds files modified within the last 24 hours.

`find . -type f -mtime +2`

Finds files modified more than two days ago,
using find's whole-day rounding rules.

### Conclusion

The `find` command helps users search for
files by size, type, date, and other properties.
