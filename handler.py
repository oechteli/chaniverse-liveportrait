import runpod
import base64
import os
import subprocess
import tempfile
import urllib.request


def download_file(url: str, dest: str):
    urllib.request.urlretrieve(url, dest)


def run_liveportrait(photo_path: str, audio_path: str, output_path: str):
    cmd = [
        "python", "inference.py",
        "--source_image", photo_path,
        "--driving_audio", audio_path,
        "--output", output_path,
        "--cfg_scale", "1.0",
    ]
    result = subprocess.run(cmd, cwd="/app/LivePortrait", capture_output=True, text=True, timeout=300)
    if result.returncode != 0:
        raise RuntimeError(f"LivePortrait failed: {result.stderr}")


def handler(job):
    input_data = job["input"]

    photo_url = input_data.get("photo_url")
    audio_url = input_data.get("audio_url")

    if not photo_url or not audio_url:
        return {"error": "photo_url and audio_url required"}

    with tempfile.TemporaryDirectory() as tmp:
        photo_path = os.path.join(tmp, "photo.jpg")
        audio_path = os.path.join(tmp, "audio.wav")
        output_path = os.path.join(tmp, "output.mp4")

        try:
            download_file(photo_url, photo_path)
            download_file(audio_url, audio_path)
            run_liveportrait(photo_path, audio_path, output_path)

            with open(output_path, "rb") as f:
                video_b64 = base64.b64encode(f.read()).decode("utf-8")

            return {
                "status": "success",
                "video_base64": video_b64,
                "format": "mp4"
            }

        except Exception as e:
            return {"error": str(e)}


runpod.serverless.start({"handler": handler})
