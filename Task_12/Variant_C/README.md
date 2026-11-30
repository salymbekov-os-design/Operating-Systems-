
## Task 4: Journaling vs Non-Journaling

I created two ext4 filesystem images.

The first image uses journaling.
The second image has journaling disabled.

### Journaling

Journaling records important filesystem changes
to support recovery after an unexpected crash.

### Non-Journaling

Without journaling, the filesystem may require
more extensive consistency checks after a crash.

### Experiment

I created two virtual filesystem images and
checked their features using dumpe2fs.

I also performed a controlled metadata corruption
test on disposable copies and checked the results
using fsck.ext4.

This test does not reproduce a real power failure
or measure journal recovery performance.

### Conclusion

Journaling generally helps a filesystem recover
its metadata consistency after unexpected shutdowns.

However, journaling does not guarantee that all
recently written file data will be preserved.
