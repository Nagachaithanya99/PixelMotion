
import numpy as np
import imageio.v2 as imageio
import cv2

from pathlib import Path
from src.effects import apply_cinematic_effects


SUPPORTED_STYLES = {
    "pixel_reveal",
    "particle_explosion",
    "neon_flow",
    "pixel_disintegration",
    "cinematic_reveal"
}


def ease_out(progress):
    return 1.0 - np.power(1.0 - progress, 4)


def ease_in_out(progress):
    return progress * progress * (3.0 - 2.0 * progress)


def parse_background_color(color):
    """Convert HEX background color to RGB."""
    color = color.lstrip("#")

    if len(color) != 6:
        raise ValueError("Background color must be a 6-digit HEX value.")

    try:
        return tuple(
            int(color[index:index + 2], 16)
            for index in (0, 2, 4)
        )
    except ValueError:
        raise ValueError("Invalid background color.")


def run_animation(
    particles,
    original_image,
    output_path,
    screen_width=1280,
    screen_height=720,
    duration=12,
    fps=24,
    animation_style="pixel_reveal",
    movement_speed=1.0,
    background_color="#000000"
):
    """
    Generate HD particle animations with five selectable styles.
    """

    if animation_style not in SUPPORTED_STYLES:
        raise ValueError("Unsupported animation style.")

    if not 0.1 <= movement_speed <= 3.0:
        raise ValueError("Movement speed must be between 0.1 and 3.0.")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    total_frames = int(duration * fps)

    background_rgb = parse_background_color(background_color)

    movement_duration = max(
        duration * 0.67 / movement_speed,
        0.1
    )

    fade_start = duration * 0.75
    fade_duration = max(duration - fade_start, 0.001)

    original_image = np.asarray(
        original_image,
        dtype=np.uint8
    )

    # Ensure RGB image
    if original_image.ndim == 2:
        original_image = cv2.cvtColor(
            original_image,
            cv2.COLOR_GRAY2RGB
        )

    elif original_image.shape[2] == 4:
        original_image = cv2.cvtColor(
            original_image,
            cv2.COLOR_RGBA2RGB
        )

    # Resize image
    image_height, image_width = original_image.shape[:2]

    scale = min(
        (screen_width * 0.8) / image_width,
        (screen_height * 0.8) / image_height
    )

    resized_width = max(1, int(image_width * scale))
    resized_height = max(1, int(image_height * scale))

    image_resized = cv2.resize(
        original_image,
        (resized_width, resized_height),
        interpolation=cv2.INTER_AREA
    )

    offset_x = (screen_width - resized_width) // 2
    offset_y = (screen_height - resized_height) // 2

    final_image = np.zeros(
        (screen_height, screen_width, 3),
        dtype=np.uint8
    )

    final_image[
        offset_y:offset_y + resized_height,
        offset_x:offset_x + resized_width
    ] = image_resized

    if not particles:
        raise ValueError("No particles available.")

    # Convert particle data into NumPy arrays
    start_x = np.asarray(
        [p["start_x"] for p in particles],
        dtype=np.float32
    )

    start_y = np.asarray(
        [p["start_y"] for p in particles],
        dtype=np.float32
    )

    target_x = np.asarray(
        [p["target_x"] for p in particles],
        dtype=np.float32
    )

    target_y = np.asarray(
        [p["target_y"] for p in particles],
        dtype=np.float32
    )

    widths = np.asarray(
        [p["width"] for p in particles],
        dtype=np.int32
    )

    heights = np.asarray(
        [p["height"] for p in particles],
        dtype=np.int32
    )

    delays = np.asarray(
        [p["delay"] for p in particles],
        dtype=np.float32
    )

    colors = np.asarray(
        [p["color"] for p in particles],
        dtype=np.uint8
    )

    # Style-specific timing
    if animation_style == "particle_explosion":
        style_fade_start = duration * 0.82

    elif animation_style == "pixel_disintegration":
        style_fade_start = duration * 0.85

    else:
        style_fade_start = fade_start

    previous_frame = None

    print(f"Selected animation style: {animation_style}")

    with imageio.get_writer(
        str(output_path),
        fps=fps,
        codec="libx264",
        quality=8,
        macro_block_size=16
    ) as writer:

        for frame_number in range(total_frames):

            current_time = frame_number / fps

            frame = np.zeros(
                (screen_height, screen_width, 3),
                dtype=np.uint8
            )

            frame[:] = background_rgb

            # Calculate particle progress
            progress = np.clip(
                (current_time - delays) / movement_duration,
                0.0,
                1.0
            )

            eased = ease_out(progress)

            # Calculate positions
            if animation_style == "pixel_disintegration":

                reverse_progress = 1.0 - eased

                draw_x = np.floor(
                    target_x + (start_x - target_x) * reverse_progress
                ).astype(np.int32)

                draw_y = np.floor(
                    target_y + (start_y - target_y) * reverse_progress
                ).astype(np.int32)

            elif animation_style == "neon_flow":

                wave = np.sin(
                    current_time * 4.0 + delays * 2.0
                ) * 8.0

                draw_x = np.floor(
                    start_x + (target_x - start_x) * eased + wave
                ).astype(np.int32)

                draw_y = np.floor(
                    start_y + (target_y - start_y) * eased
                ).astype(np.int32)

            elif animation_style == "cinematic_reveal":

                smooth_progress = ease_in_out(progress)

                draw_x = np.floor(
                    start_x + (target_x - start_x) * smooth_progress
                ).astype(np.int32)

                draw_y = np.floor(
                    start_y + (target_y - start_y) * smooth_progress
                ).astype(np.int32)

            else:

                draw_x = np.floor(
                    start_x + (target_x - start_x) * eased
                ).astype(np.int32)

                draw_y = np.floor(
                    start_y + (target_y - start_y) * eased
                ).astype(np.int32)

            # Particle visibility
            if animation_style == "pixel_disintegration":
                visible = progress < 1.0
            else:
                visible = np.ones(len(particles), dtype=bool)

            # Draw particles
            for index in range(len(particles)):

                if not visible[index]:
                    continue

                px = draw_x[index]
                py = draw_y[index]

                if (
                    px < screen_width
                    and py < screen_height
                    and px + widths[index] > 0
                    and py + heights[index] > 0
                ):

                    particle_color = colors[index]

                    if animation_style == "neon_flow":
                        particle_color = np.clip(
                            particle_color.astype(np.float32) * 1.35,
                            0,
                            255
                        ).astype(np.uint8)

                    cv2.rectangle(
                        frame,
                        (px, py),
                        (
                            px + widths[index] - 1,
                            py + heights[index] - 1
                        ),
                        tuple(int(c) for c in particle_color),
                        thickness=-1
                    )

            # Reveal final image
            if current_time >= style_fade_start:

                alpha = min(
                    1.0,
                    (current_time - style_fade_start) / fade_duration
                )

                cv2.addWeighted(
                    frame,
                    1.0 - alpha,
                    final_image,
                    alpha,
                    0,
                    frame
                )

            # Cinematic effects
            frame = apply_cinematic_effects(
                frame,
                previous_frame=None,
                glow=True,
                color_enhancement=True,
                motion_trails=False
            )

            writer.append_data(frame)

            if frame_number % fps == 0:
                print(
                    f"Rendering: {current_time:.1f}/{duration:.1f} seconds"
                )

    print("Animation completed!")
    print(f"Style: {animation_style}")
    print(f"Resolution: {screen_width}x{screen_height}")
    print(f"FPS: {fps}")
    print(f"Video saved: {output_path}")

    return str(output_path)
