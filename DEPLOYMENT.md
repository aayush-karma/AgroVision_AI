# AgroVision AI — Tomato Diagnostic Cloud Deployment Guide 🚀☁️

This guide provides step-by-step instructions for deploying **AgroVision AI (Tomato Leaf Specialist & Quality Gatekeeper)** to **Hugging Face Spaces** and **Render**, as well as running it locally with **Docker**.

---

## 📋 Quick Comparison

| Feature | Hugging Face Spaces (Recommended) | Render (Web Service) |
| :--- | :--- | :--- |
| **Free Tier Specs** | **16 GB RAM, 2 vCPU, 50 GB Disk** | 512 MB RAM, 0.1 vCPU |
| **Model Weights Handling** | Fast build (~3.7 MB model weights) | Lightweight, well under GitHub 100MB limit |
| **Best For** | Machine Learning & Computer Vision apps | Full-stack web apps & custom domains |
| **Default Port** | `7860` | Dynamic `$PORT` (e.g. `10000`) |
| **HTTPS SSL** | Automatic (`https://username-spacename.hf.space`) | Automatic (`https://appname.onrender.com`) |

---

## 🌟 Option 1: Deploy to Hugging Face Spaces (Recommended)

Hugging Face Spaces offers a generous free tier with **16 GB RAM**, which easily accommodates the PyTorch model and ensures fast inference without memory bottlenecks.

### Step 1: Create a New Space
1. Log in or create a free account at [huggingface.co](https://huggingface.co).
2. Click on your profile icon (top right) and select **New Space** (or visit [huggingface.co/new-space](https://huggingface.co/new-space)).
3. Fill in the details:
   - **Space name:** `agrovision-tomato-ai` (or your preferred name)
   - **License:** `mit` or `apache-2.0`
   - **Select the Space SDK:** Choose **Docker**
   - **Docker template:** Choose **Blank**
   - **Space hardware:** Free **CPU basic (2 vCPU · 16 GB RAM)**
   - **Visibility:** Public
4. Click **Create Space**.

### Step 2: Upload Your Project Code

#### Method A: Push via Git (Fastest for Complete Projects)
Run these commands in your project folder (`Agrovisionnpart2`):

```bash
# 1. Initialize git if not already tracked inside the folder
git init

# 2. Add Hugging Face repository as a remote
git remote add hf https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME

# 3. Track model weights with Git LFS (built into Hugging Face)
git lfs install
git lfs track "*.pth"
git add .gitattributes

# 4. Commit all files
git add .
git commit -m "Deploy AgroVision AI to Hugging Face Spaces"

# 5. Push to Hugging Face (Use your HF Access Token as password)
git push -u hf main
```

> **Tip:** If prompted for credentials, use your Hugging Face username and create an Access Token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) with `write` permission.

#### Method B: Direct Upload via Hugging Face Web UI
1. In your newly created Space, navigate to the **Files** tab.
2. Click **Add file** -> **Upload files**.
3. Upload all project files and directories (`app.py`, `config.py`, `database.py`, `disease_info.py`, `predictor.py`, `requirements.txt`, `Dockerfile`, `.dockerignore`, `model_assets/`, `sample_images/`, `static/`, `templates/`).
4. Commit changes directly to `main`.

### Step 3: Automated Build & Launch
* Hugging Face will detect the `Dockerfile` and `README.md` metadata (`sdk: docker`, `app_port: 7860`).
* It will build the container, install CPU PyTorch, and launch Gunicorn on port `7860`.
* Once the build completes (usually 2–3 minutes), your app will be live at `https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space`!

---

## ⚡ Option 2: Deploy to Render (Web Service)

Render provides automated deployment from your GitHub repository.

### Model Weights Handling
The new Tomato PyTorch model file (`model_assets/tomato_disease_model.pth`) is ultra-optimized at only **~3.7 MB**, making Git commits and Docker builds fast and seamless without exceeding GitHub's 100 MB ceiling.

#### Step 1: Install Git LFS & Push to GitHub
1. Install Git LFS if you haven't already:
   - **Windows:** Download from [git-lfs.github.com](https://git-lfs.github.com/) or run `winget install GitHub.GitLFS`.
   - **macOS:** `brew install git-lfs`
   - **Linux:** `sudo apt-get install git-lfs`
2. In your local project directory:
   ```bash
   git lfs install
   git lfs track "*.pth"
   git add .gitattributes
   git add .
   git commit -m "Configure Git LFS and prepare for Render deployment"
   git branch -M main
   git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

### Step 2: Create Web Service on Render
1. Log in to [dashboard.render.com](https://dashboard.render.com).
2. Click **New +** -> **Web Service**.
3. Connect your GitHub repository.
4. Configure the service settings:
   - **Name:** `agrovision-tomato-ai`
   - **Region:** Any close to you (e.g., Oregon, Frankfurt, Singapore)
   - **Branch:** `main`
   - **Runtime:** **Docker** (Render will use your `Dockerfile`)
   - **Instance Type:** Free (or Starter for higher RAM)
5. Under **Environment Variables**, optionally set:
   - `SECRET_KEY`: `<generate-a-random-string>`
   - `HOST`: `0.0.0.0`
6. Click **Create Web Service**.

> **Note on Render Free Tier Memory (512 MB RAM):**  
> Our production `Dockerfile` runs Gunicorn with `--workers 1 --threads 4` and installs lightweight CPU-only PyTorch wheels. This keeps total RAM consumption under ~250–320 MB, safely within the 512 MB free tier ceiling.

---

## 🐳 Option 3: Local Docker Testing

You can build and test the production container on your local machine using Docker Desktop before deploying to the cloud.

### 1. Build the Docker Image
```bash
docker build -t agrovision-ai .
```

### 2. Run the Container
```bash
docker run -d -p 7860:7860 -e PORT=7860 --name agrovision-app agrovision-ai
```

### 3. Access in Browser
Open: **[http://localhost:7860](http://localhost:7860)**

### 4. Inspect Logs & Stop Container
```bash
# View real-time logs
docker logs -f agrovision-app

# Stop and remove container
docker stop agrovision-app
docker rm agrovision-app
```

---

## 🛠️ Architecture & Optimization Details

1. **CPU-Only PyTorch Optimization:**  
   Standard PyTorch wheels bundled with CUDA binaries exceed 2.5 GB. The Dockerfile uses `--index-url https://download.pytorch.org/whl/cpu`, reducing the PyTorch download to under 180 MB and cutting build time by 75%.

2. **Memory Footprint Optimization:**  
   In deep learning web services, running multiple Gunicorn pre-fork workers copies model weights into each worker's memory space. By configuring Gunicorn with `--workers 1 --threads 4`, a single PyTorch model instance is shared across threaded requests, maintaining a low ~250 MB RAM profile.

3. **Dynamic Port Binding:**  
   The entrypoint `exec gunicorn --bind "0.0.0.0:${PORT}"` dynamically binds to whatever port the hosting platform assigns (`7860` for Hugging Face Spaces, `$PORT` for Render, or custom local ports).

4. **Non-Root User Security:**  
   The image creates and switches to user `user` (UID `1000`) with appropriate read/write permissions for SQLite logging and uploads, satisfying Hugging Face security protocols.
