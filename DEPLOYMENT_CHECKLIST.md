# ✅ Deployment Checklist - Complete This Before Going Live!

## 📦 Files Modified/Created

### ✅ Code Changes (Already Done)
- [x] `app/config.py` - Added production environment variables
- [x] `app/main.py` - Added service account authentication
- [x] `.gitignore` - Enhanced security (prevents committing secrets)
- [x] `render.yaml` - Render deployment configuration
- [x] `Procfile` - Backup start command
- [x] `DEPLOYMENT.md` - Complete deployment guide
- [x] `.env.production.example` - Environment variables reference

### ⏳ What You Need to Do

## 1️⃣ **Create Service Account** (10 min)
- [ ] Go to https://console.cloud.google.com/
- [ ] Select project: `quiz-craft-483912`
- [ ] Navigate: IAM & Admin → Service Accounts
- [ ] Create service account named `hyperspace-prod`
- [ ] Grant role: `Earth Engine Resource Viewer`
- [ ] Create JSON key → Downloads `quiz-craft-483912-xxxxx.json`
- [ ] **SAVE THIS FILE SECURELY**

## 2️⃣ **Convert Key to Base64** (2 min)

**Windows PowerShell**:
```powershell
cd ~/Downloads
[Convert]::ToBase64String([IO.File]::ReadAllBytes("quiz-craft-483912-xxxxx.json")) | Out-File -Encoding ASCII key-base64.txt
Get-Content key-base64.txt | Set-Clipboard
```

**Linux/Mac**:
```bash
cd ~/Downloads
base64 -w 0 quiz-craft-483912-xxxxx.json > key-base64.txt
cat key-base64.txt | pbcopy  # or xclip -selection clipboard
```

- [ ] Key converted to Base64
- [ ] Base64 string copied to clipboard

## 3️⃣ **Push to GitHub** (3 min)
```bash
cd hyperspace-backend
git status  # Verify no .json files
git add .
git commit -m "feat: Production deployment ready for Render"
git push origin main
```

- [ ] Code pushed to GitHub
- [ ] Verified NO sensitive files committed

## 4️⃣ **Deploy to Render** (10 min)

### Create Account
- [ ] Go to https://render.com/
- [ ] Sign up with GitHub

### Create Web Service
- [ ] Click **New +** → **Web Service**
- [ ] Select repository: `orbital-minds` or your repo name
- [ ] Root Directory: `hyperspace-backend` (if monorepo)
- [ ] Runtime: **Python 3**
- [ ] Build Command: `pip install -r requirements.txt`
- [ ] Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Set Environment Variables
Copy these values to Render:

```bash
PYTHON_VERSION=3.11
GEE_PROJECT_ID=quiz-craft-483912
GEE_SERVICE_ACCOUNT=hyperspace-prod@quiz-craft-483912.iam.gserviceaccount.com
GEE_PRIVATE_KEY_BASE64=<PASTE_YOUR_BASE64_STRING_HERE>
ENVIRONMENT=production
DEBUG=False
HOST=0.0.0.0
ALLOWED_ORIGINS=https://v0-hyperspace-frontend-5atyfkw64-zuhairarifs-projects.vercel.app,http://localhost:5173
```

- [ ] All environment variables added to Render
- [ ] `GEE_PRIVATE_KEY_BASE64` is complete (very long!)
- [ ] `ALLOWED_ORIGINS` has your correct Vercel URL

### Deploy
- [ ] Click **Create Web Service**
- [ ] Wait 3-5 minutes for build

## 5️⃣ **Verify Deployment** (5 min)

Your backend URL: `https://hyperspace-backend-xxxx.onrender.com`

### Check Logs
Look for:
```
✅ Earth Engine initialized with service account
🚀 Hyperspace Backend v1.0.0
```

### Test Endpoints
```bash
# Health check
curl https://hyperspace-backend-xxxx.onrender.com/health

# Root
curl https://hyperspace-backend-xxxx.onrender.com/

# Satellite sources
curl https://hyperspace-backend-xxxx.onrender.com/api/satellite/sources

# API Docs (open in browser)
https://hyperspace-backend-xxxx.onrender.com/docs
```

- [ ] Health endpoint returns `{"status": "healthy"}`
- [ ] Root endpoint returns app info
- [ ] Satellite sources returns 3 sources
- [ ] API docs page loads

## 6️⃣ **Update Frontend** (2 min)

Edit `hyperspace-frontend/.env`:
```bash
VITE_API_URL=https://hyperspace-backend-xxxx.onrender.com
ALLOWED_ORIGINS=http://localhost:5173,https://v0-hyperspace-frontend-5atyfkw64-zuhairarifs-projects.vercel.app
```

Then push:
```bash
cd hyperspace-frontend
git add .env
git commit -m "Update API URL to production backend"
git push origin main
```

- [ ] Frontend `.env` updated with backend URL
- [ ] Frontend redeployed on Vercel

## 7️⃣ **End-to-End Test** (5 min)

- [ ] Open your Vercel frontend
- [ ] Click a point on the map (see blue circle buffer)
- [ ] Select satellite sources (Sentinel-2, Landsat-8, ISRO)
- [ ] Choose date range
- [ ] Select "Land Cover Classification"
- [ ] Click "Run Analysis"
- [ ] See colorful progress bars with results! 🎉

## 🎉 Deployment Complete!

### Your URLs:
- **Backend**: `https://hyperspace-backend-xxxx.onrender.com`
- **Frontend**: `https://v0-hyperspace-frontend-5atyfkw64-zuhairarifs-projects.vercel.app`
- **API Docs**: `https://hyperspace-backend-xxxx.onrender.com/docs`

---

## 🚨 Common Issues & Quick Fixes

### Issue: "Earth Engine initialization failed"
**Fix**:
- Check `GEE_PRIVATE_KEY_BASE64` is COMPLETE
- Verify service account email
- Restart Render service

### Issue: CORS Error
**Fix**:
- Update `ALLOWED_ORIGINS` with exact Vercel URL
- No trailing slash
- Restart Render service after env var change

### Issue: "No images found"
**Fix**:
- Normal if location/date has no data
- Try different location or broader date range

### Issue: 504 Timeout
**Fix**:
- Free tier has cold starts (first request slow)
- Upgrade to Starter ($7/mo) for always-on
- Reduce date range for faster queries

---

## 📞 Support

If stuck:
1. Read `DEPLOYMENT.md` for detailed guide
2. Check Render build logs for errors
3. Test locally with `ENVIRONMENT=production` in `.env`
4. Verify all env vars are set correctly

---

**🎊 Ready to demo at your hackathon!**

Backend: ✅ Production-ready
Frontend: ✅ Vercel deployed
Features: ✅ Real satellite data
ISRO: ✅ Seamlessly blended
Security: ✅ Service account auth
Performance: ✅ Cloud-optimized
