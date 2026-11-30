
import os
import sys
import stat
import time
import errno

from threading import RLock
from fuse import FUSE, FuseOSError, Operations


class SimpleFS(Operations):

    def __init__(self):
        self.files = {}
        self.fs_mutex = RLock()
        self.created_at = time.time()

    def getattr(self, path, fh=None):
        if path == "/":
            return {
                "st_mode": stat.S_IFDIR | 0o755,
                "st_nlink": 2,
                "st_uid": os.getuid(),
                "st_gid": os.getgid(),
                "st_size": 0,
                "st_atime": self.created_at,
                "st_mtime": self.created_at,
                "st_ctime": self.created_at,
            }

        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            return self.files[path]["attrs"].copy()

    def readdir(self, path, fh):
        if path != "/":
            raise FuseOSError(errno.ENOENT)

        with self.fs_mutex:
            return [".", ".."] + [
                name[1:] for name in self.files
            ]

    def create(self, path, mode, fi=None):
        with self.fs_mutex:
            if path in self.files:
                raise FuseOSError(errno.EEXIST)

            now = time.time()

            self.files[path] = {
                "data": bytearray(),
                "read_count": 0,
                "write_count": 0,
                "attrs": {
                    "st_mode": stat.S_IFREG | (mode & 0o777),
                    "st_nlink": 1,
                    "st_uid": os.getuid(),
                    "st_gid": os.getgid(),
                    "st_size": 0,
                    "st_atime": now,
                    "st_mtime": now,
                    "st_ctime": now,
                },
            }

            print(f"CREATED: {path}", flush=True)
            return 0

    def open(self, path, flags):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

        return 0

    def read(self, path, size, offset, fh):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            file = self.files[path]
            file["read_count"] += 1
            file["attrs"]["st_atime"] = time.time()

            print(
                f"READ {path} | "
                f"Reads: {file['read_count']} | "
                f"Writes: {file['write_count']}",
                flush=True
            )

            return bytes(
                file["data"][offset:offset + size]
            )

    def write(self, path, data, offset, fh):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            file = self.files[path]
            content = file["data"]

            end = offset + len(data)

            if end > len(content):
                content.extend(
                    b"\x00" * (end - len(content))
                )

            content[offset:end] = data
            file["write_count"] += 1

            now = time.time()

            file["attrs"]["st_size"] = len(content)
            file["attrs"]["st_mtime"] = now
            file["attrs"]["st_ctime"] = now

            print(
                f"WRITE {path} | "
                f"Reads: {file['read_count']} | "
                f"Writes: {file['write_count']}",
                flush=True
            )

            return len(data)

    def truncate(self, path, length, fh=None):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            file = self.files[path]
            content = file["data"]

            if length < len(content):
                del content[length:]
            else:
                content.extend(
                    b"\x00" * (length - len(content))
                )

            now = time.time()

            file["attrs"]["st_size"] = length
            file["attrs"]["st_mtime"] = now
            file["attrs"]["st_ctime"] = now

        return 0

    def unlink(self, path):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            file = self.files[path]

            print(
                f"DELETED: {path} | "
                f"Total Reads: {file['read_count']} | "
                f"Total Writes: {file['write_count']}",
                flush=True
            )

            del self.files[path]

        return 0

    def utimens(self, path, times=None):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            now = time.time()
            atime, mtime = times if times else (now, now)

            self.files[path]["attrs"]["st_atime"] = atime
            self.files[path]["attrs"]["st_mtime"] = mtime

        return 0

    def chmod(self, path, mode):
        with self.fs_mutex:
            if path not in self.files:
                raise FuseOSError(errno.ENOENT)

            attrs = self.files[path]["attrs"]
            attrs["st_mode"] = (
                stat.S_IFREG | (mode & 0o7777)
            )
            attrs["st_ctime"] = time.time()

        return 0

    def flush(self, path, fh):
        return 0

    def release(self, path, fh):
        return 0


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python filesystem.py <mountpoint>")
        sys.exit(1)

    mountpoint = os.path.abspath(sys.argv[1])

    if not os.path.isdir(mountpoint):
        print("Mountpoint does not exist.")
        sys.exit(1)

    print("Starting SimpleFS...", flush=True)
    print("File Access Counter: ENABLED", flush=True)
    print("Mountpoint:", mountpoint, flush=True)

    FUSE(
        SimpleFS(),
        mountpoint,
        foreground=True,
        nothreads=True,
        fsname="simplefs",
    )
