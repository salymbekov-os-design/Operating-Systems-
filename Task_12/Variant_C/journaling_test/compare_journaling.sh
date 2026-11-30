
#!/bin/bash

set -euo pipefail

echo "=== JOURNALING COMPARISON ==="

for image in journal.img nojournal.img
do
    echo ""
    echo "Image: $image"

    echo "Filesystem features:"
    dumpe2fs -h "$image" 2>/dev/null |
        grep "Filesystem features"

    echo "Checking filesystem before corruption:"
    fsck.ext4 -fn "$image" || true

    echo "Creating a disposable copy..."
    cp "$image" "test_$image"

    echo "Simulating interrupted metadata write..."

    # Modify a small area of metadata in the copy.
    # Never perform this on a real device.
    printf '\x00\x00\x00\x00' |
        dd of="test_$image" bs=1 seek=1024 conv=notrunc status=none

    echo "Checking filesystem after modification:"
    fsck.ext4 -fn "test_$image" || true

    echo "--------------------------------"
done

echo ""
echo "Comparison finished."
