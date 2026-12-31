"""Software encode of the original 24 fps picture."""

import subprocess

from stage import W, H


def encode(path, shots, seconds):
    frames = 0
    with subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-video_size",
            f"{W}x{H}",
            "-framerate",
            "24",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-g",
            "48",
            str(path),
        ],
        stdin=subprocess.PIPE,
    ) as process:
        for image, hold in shots:
            assert image.mode == "RGB" and image.size == (W, H)
            pixels = image.tobytes()
            for _ in range(hold):
                process.stdin.write(pixels)
            frames += hold
        process.stdin.close()
        assert process.wait() == 0 and frames == seconds * 24
