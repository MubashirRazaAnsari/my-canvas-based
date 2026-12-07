# Deployment Strategy: Sealed Operation-First Pipeline

This project is a high-performance PDF manipulation studio consisting of a React frontend and a Python-based worker. Because the worker requires specialized system dependencies (Tesseract OCR, Poppler), a split-deployment strategy is recommended.

## 🚀 Recommended Architecture

| Component | Technology | Recommended Host | Why? |
| :--- | :--- | :--- | :--- |
| **Frontend UI** | Next.js (React) | **Vercel** | Fastest global CDN, automatic deployments, seamless Next.js support. |
| **PDF Worker** | FastAPI (Python) | **Railway / Render** | Native support for Docker, allowing installation of Tesseract and Poppler binaries. |

---

## 🛠️ Step 1: Deploying the Backend (Worker)

We have provided a `Dockerfile` in the `/workers` directory that automatically installs all required system and Python dependencies.

1.  Connect your GitHub repository to **Railway** or **Render**.
2.  Set the "Root Directory" to `/workers`.
3.  The platform will detect the `Dockerfile` and build the image.
4.  **Important**: Copy the generated public URL (e.g., `https://pdf-worker-production.up.railway.app`).

## 🛠️ Step 2: Deploying the Frontend (UI)

1.  Connect your GitHub repository to **Vercel**.
2.  Set the "Root Directory" to `/frontend`.
3.  Add the following **Environment Variable** in the Vercel dashboard:
    *   `NEXT_PUBLIC_COMPILER_URL`: Paste the URL from Step 1.
4.  Vercel will build and deploy your studio.

---

## 🧪 Local Full-Stack Testing

If you have Docker installed, you can test the entire production pipeline locally with a single command:

```bash
docker-compose up --build
```

*   **UI**: [http://localhost:3000](http://localhost:3000)
*   **Worker**: [http://localhost:8000](http://localhost:8000)
*   **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## ⚠️ Common Deployment Gotchas

*   **FastAPI CORS**: The worker uses `CORSMiddleware` which is set to `allow_origins=["*"]`. This is fine for development, but for production, you may want to restrict this to your Vercel URL in `workers/main.py`.
*   **Build-time Variables**: Remember that variables prefixed with `NEXT_PUBLIC_` are baked into the client bundle at **build time**. If you change your backend URL, you must redeploy the frontend.
*   **Memory Usage**: PDF processing can be memory-intensive. Ensure your backend host has at least **512MB to 1GB** of RAM allocated to the worker container.
