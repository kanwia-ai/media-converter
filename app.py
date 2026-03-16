import os
import subprocess
import uuid
import shutil
from pathlib import Path

from flask import Flask, request, jsonify, send_file, send_from_directory

app = Flask(__name__, static_folder="static")

UPLOAD_DIR = Path(__file__).parent / "uploads"
OUTPUT_DIR = Path(__file__).parent / "output"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

FORMATS = {
    "audio": ["mp3", "m4a", "wav", "flac", "ogg", "aac", "wma"],
    "video": ["mp4", "mov", "avi", "mkv", "webm", "gif"],
}

ALL_FORMATS = FORMATS["audio"] + FORMATS["video"]


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/formats")
def get_formats():
    return jsonify(FORMATS)


@app.route("/api/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    target_format = request.form.get("format", "mp3").lower()

    if target_format not in ALL_FORMATS:
        return jsonify({"error": f"Unsupported format: {target_format}"}), 400

    job_id = uuid.uuid4().hex[:10]
    input_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
    file.save(input_path)

    stem = Path(file.filename).stem
    output_filename = f"{stem}.{target_format}"
    output_path = OUTPUT_DIR / f"{job_id}_{output_filename}"

    cmd = ["ffmpeg", "-i", str(input_path), "-y"]

    # Format-specific settings
    if target_format == "mp3":
        cmd += ["-codec:a", "libmp3lame", "-qscale:a", "2"]
    elif target_format == "wav":
        cmd += ["-codec:a", "pcm_s16le"]
    elif target_format == "flac":
        cmd += ["-codec:a", "flac"]
    elif target_format == "ogg":
        cmd += ["-codec:a", "libvorbis", "-qscale:a", "5"]
    elif target_format == "aac":
        cmd += ["-codec:a", "aac", "-b:a", "192k"]
    elif target_format == "m4a":
        cmd += ["-codec:a", "aac", "-b:a", "192k"]
    elif target_format == "gif":
        cmd += ["-vf", "fps=15,scale=480:-1:flags=lanczos", "-loop", "0"]
    elif target_format in ("mp4", "mov"):
        cmd += ["-codec:v", "libx264", "-preset", "medium", "-crf", "23",
                "-codec:a", "aac", "-b:a", "192k"]
    elif target_format == "webm":
        cmd += ["-codec:v", "libvpx", "-crf", "30", "-b:v", "0",
                "-codec:a", "libvorbis"]
    elif target_format == "mkv":
        cmd += ["-codec:v", "libx264", "-preset", "medium", "-crf", "23",
                "-codec:a", "aac", "-b:a", "192k"]

    cmd.append(str(output_path))

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            return jsonify({"error": f"Conversion failed: {result.stderr[-500:]}"}), 500
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Conversion timed out (5 min limit)"}), 500
    finally:
        input_path.unlink(missing_ok=True)

    return jsonify({
        "success": True,
        "filename": output_filename,
        "download_url": f"/api/download/{job_id}_{output_filename}",
    })


@app.route("/api/download/<filename>")
def download(filename):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return jsonify({"error": "File not found"}), 404

    # Get the clean filename (without job_id prefix)
    clean_name = "_".join(filename.split("_")[1:])
    response = send_file(path, as_attachment=True, download_name=clean_name)

    # Clean up after sending
    @response.call_on_close
    def cleanup():
        path.unlink(missing_ok=True)

    return response


if __name__ == "__main__":
    print("Media Converter running at http://localhost:5111")
    app.run(host="127.0.0.1", port=5111, debug=True)
