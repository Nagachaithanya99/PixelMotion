
import cv2
import numpy as np


def enhance_colors(frame, saturation=1.25, brightness=1.05):
    """
    Enhance particle colors for a cinematic appearance.
    """

    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV).astype(np.float32)

    hsv[:, :, 1] *= saturation
    hsv[:, :, 2] *= brightness

    hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)

    enhanced = cv2.cvtColor(
        hsv.astype(np.uint8),
        cv2.COLOR_HSV2RGB
    )

    return enhanced


def add_glow(frame, intensity=0.35, blur_size=21):
    """
    Add a soft glow around bright particles.
    """

    if blur_size < 3:
        blur_size = 3

    if blur_size % 2 == 0:
        blur_size += 1

    glow_layer = cv2.GaussianBlur(
        frame,
        (blur_size, blur_size),
        sigmaX=0
    )

    result = cv2.addWeighted(
        frame,
        1.0,
        glow_layer,
        intensity,
        0
    )

    return result


def add_motion_trails(current_frame, previous_frame, trail_strength=0.18):
    """
    Blend a previous frame to create subtle motion trails.
    """

    if previous_frame is None:
        return current_frame

    if previous_frame.shape != current_frame.shape:
        return current_frame

    result = cv2.addWeighted(
        current_frame,
        1.0,
        previous_frame,
        trail_strength,
        0
    )

    return result


def apply_cinematic_effects(
    frame,
    previous_frame=None,
    glow=True,
    color_enhancement=True,
    motion_trails=False
):
    """
    Apply selected cinematic effects to a frame.
    """

    result = frame.copy()

    if color_enhancement:
        result = enhance_colors(result)

    if glow:
        result = add_glow(result)

    if motion_trails:
        result = add_motion_trails(
            result,
            previous_frame
        )

    return result
