import json
import os
import subprocess
import uuid

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse

# ==================================================
# CONFIG
# ==================================================

DRY_RUN = True  # Set False when using real RVC
BASE_DIR = os.getcwd()

UPLOADS = os.path.join(BASE_DIR, "uploads")
OUTPUTS = os.path.join(BASE_DIR, "outputs")
JOBS = os.path.join(BASE_DIR, "jobs")

for d in [UPLOADS, OUTPUTS, JOBS]:
    os.makedirs(d, exist_ok=True)


# ==================================================
# APP
# ==================================================

app = FastAPI(
    title="RVC Local API", description="Train + Convert Voice with RVC", version="1.0"
)


# ==================================================
# HEALTH
# ==================================================


@app.get("/health")
def health():
    return {"status": "ok", "dry_run": DRY_RUN}


# ==================================================
# TRAIN
# ==================================================


@app.post("/train")
async def train(audio: UploadFile = File(...)):

    job_id = str(uuid.uuid4())

    wav_path = os.path.join(UPLOADS, f"{job_id}.wav")
    job_file = os.path.join(JOBS, f"{job_id}.json")

    # Save uploaded file
    with open(wav_path, "wb") as f:
        f.write(await audio.read())

    # ---------------- DRY RUN ----------------
    if DRY_RUN:

        with open(job_file, "w") as f:
            json.dump({"status": "done", "mode": "dry_run"}, f)

        return {"job_id": job_id, "status": "mock training finished"}

    # ---------------- REAL TRAINING ----------------

    with open(job_file, "w") as f:
        json.dump({"status": "training", "mode": "real"}, f)

    # ⚠️ Adjust this command to your RVC training script
    cmd = ["python", "infer-web.py", "--train", wav_path, job_id]

    subprocess.Popen(cmd)

    return {"job_id": job_id, "status": "training started"}


# ==================================================
# STATUS
# ==================================================


@app.get("/status/{job_id}")
def status(job_id: str):

    job_file = os.path.join(JOBS, f"{job_id}.json")

    if not os.path.exists(job_file):
        return {"error": "job not found"}

    with open(job_file) as f:
        return json.load(f)


# ==================================================
# CONVERT
# ==================================================


@app.post("/convert/{job_id}")
async def convert(job_id: str, audio: UploadFile = File(...)):

    job_file = os.path.join(JOBS, f"{job_id}.json")

    if not os.path.exists(job_file):
        return {"error": "job not found"}

    with open(job_file) as f:
        job = json.load(f)

    if job["status"] != "done":
        return {"error": "model not ready"}

    # ---------------- DRY RUN ----------------
    if DRY_RUN:

        out_file = os.path.join(OUTPUTS, f"{uuid.uuid4()}.wav")

        # Fake WAV header + silence
        fake_wav = (
            b"RIFF$\x00\x00\x00WAVEfmt "
            b"\x10\x00\x00\x00\x01\x00"
            b"\x01\x00@\x1f\x00\x00"
            b"\x80>\x00\x00\x02\x00"
            b"\x10\x00data\x00\x00\x00\x00"
        )

        with open(out_file, "wb") as f:
            f.write(fake_wav)

        return FileResponse(out_file, filename="converted.wav")

    # ---------------- REAL CONVERSION ----------------

    in_file = os.path.join(UPLOADS, f"{uuid.uuid4()}.wav")

    out_file = os.path.join(OUTPUTS, f"{uuid.uuid4()}.wav")

    with open(in_file, "wb") as f:
        f.write(await audio.read())

    model_path = os.path.join(BASE_DIR, "logs", job_id, "G_latest.pth")

    if not os.path.exists(model_path):
        return {"error": "model file not found"}

    # ⚠️ Adjust this to your RVC CLI
    cmd = [
        "python",
        "infer_cli.py",
        "--model",
        model_path,
        "--input",
        in_file,
        "--output",
        out_file,
    ]

    subprocess.run(cmd, check=True)

    return FileResponse(out_file, filename="converted.wav")
