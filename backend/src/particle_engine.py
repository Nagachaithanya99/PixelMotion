
import random
import math


def create_particles(
    cells,
    screen_width,
    screen_height,
    image_width,
    image_height
):
    """
    Create particles from processed image cells.

    Each particle receives:
    - Random starting position
    - Target position
    - Original RGB color
    - Particle dimensions
    - Random animation delay
    """

    particles = []

    # Calculate image scaling
    scale = min(
        (screen_width * 0.8) / image_width,
        (screen_height * 0.8) / image_height
    )

    scaled_width = image_width * scale
    scaled_height = image_height * scale

    # Center image on screen
    offset_x = (screen_width - scaled_width) / 2
    offset_y = (screen_height - scaled_height) / 2

    for cell in cells:

        # Original target position
        target_x = offset_x + cell["x"] * scale
        target_y = offset_y + cell["y"] * scale

        # Random starting position
        angle = random.uniform(0, 2 * math.pi)

        distance = random.uniform(
            screen_width * 0.3,
            screen_width * 0.9
        )

        start_x = (
            screen_width / 2
            + math.cos(angle) * distance
        )

        start_y = (
            screen_height / 2
            + math.sin(angle) * distance
        )

        particle = {
            "start_x": start_x,
            "start_y": start_y,

            "target_x": target_x,
            "target_y": target_y,

            "color": cell["color"],

            "width": max(1, int(cell["width"] * scale)),
            "height": max(1, int(cell["height"] * scale)),

            "delay": random.uniform(0, 2.5)
        }

        particles.append(particle)

    print("Particle creation completed!")
    print(f"Total particles: {len(particles)}")

    return particles
