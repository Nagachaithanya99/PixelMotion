
import numpy as np


def process_image(image, cell_size=4):
    """
    Convert an RGB image into colored pixel cells.

    Uses NumPy block processing to reduce Python-loop overhead.
    """

    if image is None:
        raise ValueError("Input image cannot be empty.")

    if cell_size < 1:
        raise ValueError("Cell size must be greater than zero.")

    image = np.asarray(image)

    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Image must have 3 RGB channels.")

    height, width, _ = image.shape

    cells = []

    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):

            y_end = min(y + cell_size, height)
            x_end = min(x + cell_size, width)

            block = image[y:y_end, x:x_end]

            average_color = np.mean(
                block,
                axis=(0, 1)
            ).astype(np.uint8)

            cells.append({
                "x": x,
                "y": y,
                "color": tuple(int(c) for c in average_color),
                "width": x_end - x,
                "height": y_end - y
            })

    print("Image processing completed!")
    print(f"Image dimensions: {width} x {height}")
    print(f"Cell size: {cell_size}")
    print(f"Total pixel cells: {len(cells)}")

    return cells
