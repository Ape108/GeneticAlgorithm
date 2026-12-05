#Draw the three raw-fitness series in a terminal

from shutil import get_terminal_size


def print_fitness_chart(history, mode):
    width = max(16, min(90, get_terminal_size().columns - 12))
    height = 16
    low = min(row.worst for row in history)
    high = max(row.best for row in history)
    if low == high:
        low -= 1
        high += 1

    # track which series pass through each cell so overlaps are visible.
    grid = [[set() for _ in range(width)] for _ in range(height)]
    first = history[0].generation
    last = history[-1].generation
    for field, symbol in (("best", "B"), ("average", "A"), ("worst", "W")):
        previous = None
        for row in history:
            x = round((row.generation - first) * (width - 1) / max(last - first, 1))
            y = round((high - getattr(row, field)) * (height - 1) / (high - low))
            start_x, start_y = previous if previous is not None else (x, y)
            steps = max(abs(x - start_x), abs(y - start_y), 1)
            for i in range(steps + 1):
                column = round(start_x + (x - start_x) * i / steps)
                line = round(start_y + (y - start_y) * i / steps)
                grid[line][column].add(symbol)
            previous = (x, y)

    print(f"\nRaw fitness over generations ({mode} crossover)")
    for line, cells in enumerate(grid):
        label = high - line * (high - low) / (height - 1)
        marks = ["*" if len(cell) > 1 else next(iter(cell), " ") for cell in cells]
        print(f"{label:7.2f} |{''.join(marks)}")
    print("        +" + "-" * width)
    print("         " + str(first) + str(last).rjust(width - len(str(first))))
    print("         Generation")
    print("B = best    A = average    W = worst    * = overlapping lines")