
class Disk:
    def __init__(self, size=16):
        self.blocks = [None] * size

    def show(self):
        print("\nDisk blocks:")
        for i, value in enumerate(self.blocks):
            label = value if value is not None else "FREE"
            print(f"[{i:02}:{label:^5}]", end=" ")
            if (i + 1) % 4 == 0:
                print()
        print()

    def free_blocks(self):
        return [i for i, value in enumerate(self.blocks)
                if value is None]

    def free_segments(self):
        segments = 0
        previous_was_free = False

        for block in self.blocks:
            is_free = block is None

            if is_free and not previous_was_free:
                segments += 1

            previous_was_free = is_free

        return segments


def contiguous_allocation(disk, name, size):
    print(f"\nCONTIGUOUS: Allocating {name} ({size} blocks)")

    for start in range(len(disk.blocks) - size + 1):
        positions = list(range(start, start + size))

        if all(disk.blocks[i] is None for i in positions):
            for i in positions:
                disk.blocks[i] = name

            print("Allocated blocks:", positions)
            print("Random access: 1 block-address calculation")
            return positions

    print("Allocation failed: no large enough continuous space.")
    return None


def linked_allocation(disk, name, size):
    print(f"\nLINKED: Allocating {name} ({size} blocks)")

    free = disk.free_blocks()

    if len(free) < size:
        print("Allocation failed: not enough free blocks.")
        return None

    # Choose scattered blocks to demonstrate linking.
    positions = free[::2] + free[1::2]
    positions = positions[:size]

    for i in positions:
        disk.blocks[i] = name

    links = {}

    for index, block in enumerate(positions):
        links[block] = (
            positions[index + 1]
            if index + 1 < len(positions)
            else None
        )

    print("Allocated blocks:", positions)
    print("Pointers:", links)
    print("Random access: follow pointers one by one")

    return positions


def indexed_allocation(disk, name, size):
    print(f"\nINDEXED: Allocating {name} ({size} data blocks)")

    free = disk.free_blocks()

    if len(free) < size + 1:
        print("Allocation failed: not enough blocks.")
        return None

    index_block = free[0]
    data_blocks = free[1:size + 1]

    disk.blocks[index_block] = f"{name}-IDX"

    for block in data_blocks:
        disk.blocks[block] = name

    print("Index block:", index_block)
    print("Data blocks:", data_blocks)
    print("Random access: use index to find a block")

    return index_block, data_blocks


def fragmentation_demo():
    print("\n" + "=" * 50)
    print("FRAGMENTATION DEMONSTRATION")
    print("=" * 50)

    disk = Disk(12)

    # X = occupied, None = free.
    disk.blocks = [
        "X", None, "X", None,
        "X", None, "X", None,
        "X", None, None, None
    ]

    disk.show()

    print("Free blocks:", len(disk.free_blocks()))
    print("Separate free regions:", disk.free_segments())

    contiguous_allocation(disk, "A", 4)

    print("\nThere are 7 free blocks,")
    print("but no 4 consecutive free blocks.")

    print("Contiguous allocation fails because")
    print("the free space is fragmented.")


def compare_methods():
    print("\n" + "=" * 50)
    print("DISK ALLOCATION COMPARISON")
    print("=" * 50)

    for method in [
        contiguous_allocation,
        linked_allocation,
        indexed_allocation
    ]:
        disk = Disk(16)

        # Some blocks are already occupied.
        for i in [2, 5, 9]:
            disk.blocks[i] = "X"

        method(disk, "A", 4)
        disk.show()

        print("Free regions:", disk.free_segments())
        print("-" * 50)


if __name__ == "__main__":
    compare_methods()
    fragmentation_demo()
