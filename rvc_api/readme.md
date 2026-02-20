# RVC Voice Conversion – Docker Setup (GPU Required)

This project runs Retrieval-based Voice Conversion (RVC) inside Docker using NVIDIA GPU acceleration.

⚠️ A compatible NVIDIA GPU is **required**. CPU-only systems are not supported for training/inference.

---

## ✅ System Requirements

- Linux (Ubuntu 20.04+ recommended)
- NVIDIA GPU (RTX / GTX / Tesla etc.)
- NVIDIA Drivers installed
- Docker
- NVIDIA Container Toolkit
- Internet connection (for model downloads)

---

## 🔍 Step 1: Check GPU Driver

Run:

```bash
nvidia-smi
```

If this works and shows your GPU, continue.

If not, install NVIDIA drivers first.

---

## 🐳 Step 2: Install Docker

```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin -y
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
newgrp docker
```

Log out and log back in after this.

---

## 🎮 Step 3: Install NVIDIA Container Toolkit

```bash
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)

curl -s -L https://nvidia.github.io/libnvidia-container/gpgkey | sudo apt-key add -

curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list \
| sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt update
sudo apt install nvidia-container-toolkit -y
sudo systemctl restart docker
```

---

## 🧪 Step 4: Test GPU Inside Docker

Run:

```bash
docker run --rm --gpus all nvidia/cuda:11.6.2-base-ubuntu20.04 nvidia-smi
```

You should see GPU info.

If this fails, GPU support is not configured correctly.

---

## 📦 Step 5: Clone the Project

```bash
git clone <REPO_URL>
cd <PROJECT_FOLDER>
```

Replace `<REPO_URL>` with the actual repository link.

---

## 🚀 Step 6: Build and Run

Start the container:

```bash
docker compose up --build
```

First run will take time (downloads models and dependencies).

---

## 🌐 Step 7: Open Web Interface

Open browser:

```
http://localhost:7865
```

RVC WebUI should load.

---

## 📁 Persistent Data

These folders are mounted automatically:

| Folder      | Purpose              |
| ----------- | -------------------- |
| `./weights` | Trained voice models |
| `./opt`     | Output files         |

They persist even after container stops.

---

## ⏹ Stop Server

Press:

```
CTRL + C
```

Or run:

```bash
docker compose down
```

---

## ❗ Common Problems

### ❌ "could not select device driver"

GPU runtime not installed.

Reinstall NVIDIA Container Toolkit.

---

### ❌ "No supported Nvidia GPU"

Driver not working.

Check:

```bash
nvidia-smi
```

---

### ❌ Slow performance

- Make sure GPU is detected
- Do not run on CPU

---

## 📌 Notes

- Training and inference require GPU
- First startup is slow (downloads ~2–3GB)
- Keep Docker running during usage
- Do not delete `weights/` unless you want to lose models

---

## 📞 Support

If setup fails, send:

- Output of `nvidia-smi`
- Output of `docker run --rm --gpus all nvidia/cuda:11.6.2-base-ubuntu20.04 nvidia-smi`
- Error logs

to the project owner.
