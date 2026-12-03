"""Reference, launch geometry and boundary model for vector addition."""


def reference(a, b):
    if len(a) != len(b):
        raise ValueError("inputs must have equal lengths")
    return [left + right for left, right in zip(a, b)]


def launch_grid(size, threads=128):
    if size < 0 or threads <= 0:
        raise ValueError("invalid vector length or block size")
    return size // threads + (size % threads != 0)


def execute_into(a, b, output, threads=128):
    size = len(a)
    if len(b) != size or len(output) < size:
        raise ValueError("incompatible buffer lengths")
    for block in range(launch_grid(size, threads)):
        for lane in range(threads):
            index = block * threads + lane
            if index < size:
                output[index] = a[index] + b[index]


if __name__ == "__main__":
    left, right = [0.5, -2, 5], [0.25, 3, -1]
    output = [None] * (len(left) + 1)
    execute_into(left, right, output)
    print("CPU model:", output)
    print("The final None is an untouched guard.")
