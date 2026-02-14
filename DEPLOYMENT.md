# 🚀 Hyperspace Backend - Render Deployment Guide

## ✅ Pre-Deployment Checklist

- [x] Code updated with production authentication
- [x] `render.yaml` created
- [x] `.gitignore` updated for security
- [ ] Service account created
- [ ] Service account key converted to Base64
- [ ] GitHub repository pushed
- [ ] Render account created

---

## 📋 Step-by-Step Deployment

### **Step 1: Create Google Earth Engine Service Account** (10 minutes)

1. **Go to Google Cloud Console**:
   - URL: https://console.cloud.google.com/
   - Select project: `quiz-craft-483912`

2. **Create Service Account**:
   - Navigate: **IAM & Admin** → **Service Accounts**
   - Click **Create Service Account**
   - Fill in:
     - **Name**: `hyperspace-prod`
     - **Description**: `Production service account for Hyperspace backend`
     - Click **Create and Continue**

3. **Grant Permissions**:
   - **Role**: Select `Earth Engine Resource Viewer`
   - Click **Continue** → **Done**

4. **Create JSON Key**:
   - Click on the new service account email
   - Go to **Keys** tab
   - Click **Add Key** → **Create new key**
   - Select **JSON** format → **Create**
   - File downloads: `quiz-craft-483912-xxxxx.json`
   - **⚠️ KEEP THIS FILE SECURE - DO NOT COMMIT TO GIT!**

---

### **Step 2: Convert Service Account Key to Base64** (2 minutes)

**On Windows (PowerShell)**:
```powershell
# Navigate to downloads folder
cd ~/Downloads

# Convert to Base64 (single line)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("quiz-craft-483912-xxxxx.json")) | Out-File -Encoding ASCII service-account-base64.txt

# View the result
Get-Content service-account-base64.txt
```

**On Linux/Mac (Terminal)**:
```bash
# Navigate to downloads folder
cd ~/Downloads

# Convert to Base64 (single line)
base64 -w 0 quiz-craft-483912-xxxxx.json > service-account-base64.txt

# View the result
cat service-account-base64.txt
```

**Copy the entire Base64 string** - you'll need it in Step 4!

---

### **Step 3: Push to GitHub** (3 minutes)

```bash
# Navigate to backend directory
cd hyperspace-backend

# Check git status (make sure no sensitive files are staged)
git status

# Add all files
git add .

# Commit with deployment message
git commit -m "feat: Add production deployment configuration for Render

- Add service account authentication support
- Create render.yaml deployment config
- Update .gitignore for security
- Support both development and production environments"

# Push to GitHub
git push origin main
```

**⚠️ Verify**:
- Go to GitHub repository
- Confirm NO `.json` files or keys are visible
- Check that `render.yaml`, `Procfile`, updated `main.py` are present

---

### **Step 4: Deploy to Render** (10 minutes)

#### **A. Create Render Account**
1. Go to: https://render.com/
2. Click **Sign Up**
3. Sign up with GitHub (recommended)

#### **B. Create New Web Service**
1. Click **New +** → **Web Service**
2. Connect your GitHub repository: `orbital-minds/hyperspace-backend`
3. Configure:
   - **Name**: `hyperspace-backend`
   - **Region**: `Oregon` (or closest to your users)
   - **Branch**: `main`
   - **Root Directory**: `hyperspace-backend` (if in monorepo)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: `Free` (or `Starter` for $7/month - better performance)

#### **C. Add Environment Variables** ⚠️ CRITICAL
Click **Advanced** → **Add Environment Variable** for each:

| Key | Value | Where to Get It |
|-----|-------|----------------|
| `PYTHON_VERSION` | `3.11` | Fixed value |
| `GEE_PROJECT_ID` | `quiz-craft-483912` | Your GEE project |
| `GEE_SERVICE_ACCOUNT` | `hyperspace-prod@quiz-craft-483912.iam.gserviceaccount.com` | From Step 1 (service account email) |
| `GEE_PRIVATE_KEY_BASE64` | `eyJ0eXBlIjoic2VydmljZV9hY2...` | From Step 2 (entire base64 string) |
| `ENVIRONMENT` | `production` | Fixed value |
| `DEBUG` | `False` | Fixed value |
| `HOST` | `0.0.0.0` | Fixed value |
| `ALLOWED_ORIGINS` | `https://v0-hyperspace-frontend-5atyfkw64-zuhairarifs-projects.vercel.app,http://localhost:5173` | Your Vercel frontend URL + localhost for testing |

**⚠️ Double-check**:
- `GEE_PRIVATE_KEY_BASE64` is the FULL base64 string (very long!)
- `ALLOWED_ORIGINS` includes your EXACT Vercel URL
- No extra spaces or quotes

#### **D. Deploy**
1. Click **Create Web Service**
2. Render will:
   - Clone your repository
   - Install dependencies
   - Start the server
   - Run health check

**Wait 3-5 minutes for deployment...**

---

### **Step 5: Verify Deployment** (5 minutes)

#### **A. Check Build Logs**
Look for these messages in Render logs:
```
✅ Earth Engine initialized with service account: hyperspace-prod@quiz-craft-483912.iam.gserviceaccount.com
🚀 Hyperspace Backend v1.0.0
📡 GEE Project: quiz-craft-483912
🌐 Server: http://0.0.0.0:8000
```

#### **B. Test API Endpoints**

Your backend URL will be: `https://hyperspace-backend-xxxx.onrender.com`

**1. Test Health Endpoint**:
```bash
curl https://hyperspace-backend-xxxx.onrender.com/health
```
Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-02-07T12:00:00Z",
  "version": "1.0.0"
}
```

**2. Test Root Endpoint**:
```bash
curl https://hyperspace-backend-xxxx.onrender.com/
```
Expected response:
```json
{
  "name": "Hyperspace Backend",
  "version": "1.0.0",
  "status": "operational",
  "docs": "/docs",
  "health": "/health"
}
```

**3. Test Satellite Sources**:
```bash
curl https://hyperspace-backend-xxxx.onrender.com/api/satellite/sources
```
Expected: List of 3 satellite sources

**4. View API Documentation**:
```
https://hyperspace-backend-xxxx.onrender.com/docs
```

---

### **Step 6: Update Frontend Environment** (2 minutes)

Update your frontend `.env` file:

```bash
# hyperspace-frontend/.env
VITE_API_URL=https://hyperspace-backend-xxxx.onrender.com
```

**Then redeploy your Vercel frontend**:
```bash
cd hyperspace-frontend
git add .env
git commit -m "Update API URL to production backend"
git push origin main
```

Vercel will auto-deploy.

---

## 🎉 Deployment Complete!

Your backend is now live at: `https://hyperspace-backend-xxxx.onrender.com`

### **Test End-to-End**:
1. Go to your Vercel frontend
2. Click a point on the map
3. Select satellite sources
4. Run land cover analysis
5. Should see colorful progress bars with results! 🌈

---

## 🔧 Troubleshooting

### **Issue: "Earth Engine initialization failed"**
**Solution**:
- Check `GEE_PRIVATE_KEY_BASE64` is complete (should be very long)
- Verify `GEE_SERVICE_ACCOUNT` email is correct
- Ensure service account has Earth Engine Resource Viewer role

### **Issue: "CORS error" in browser**
**Solution**:
- Verify `ALLOWED_ORIGINS` includes your exact Vercel URL
- No trailing slash in URL
- Restart Render service after changing env vars

### **Issue: "No satellite images found"**
**Solution**:
- This is normal if the selected location/date has no data
- Try different location or broader date range
- Check Render logs for actual errors

### **Issue: "504 Gateway Timeout"**
**Solution**:
- Free tier has occasional cold starts (first request slow)
- Upgrade to Starter plan ($7/month) for always-on service
- Increase date range gradually to avoid heavy queries

### **Issue: "Module not found" error**
**Solution**:
- Check `requirements.txt` includes all dependencies
- Manually trigger redeploy in Render dashboard

---

## 📊 Monitoring & Maintenance

### **View Logs**:
- Render Dashboard → Your Service → **Logs** tab
- Shows all print statements and errors

### **Check Metrics**:
- Render Dashboard → **Metrics** tab
- CPU, Memory, Request count

### **Auto-Deploy**:
- Every `git push` to `main` triggers auto-deploy
- Takes 2-3 minutes per deployment

### **Manual Redeploy**:
- Render Dashboard → **Manual Deploy** → **Deploy latest commit**

### **Restart Service**:
- If service is stuck: **Settings** → **Restart**

---

## 🔐 Security Best Practices

✅ **DO**:
- Rotate service account keys every 90 days
- Use separate keys for staging/production
- Monitor Render logs for suspicious activity
- Keep dependencies updated

❌ **DON'T**:
- Commit `.json` key files to Git
- Share Base64 keys in public channels
- Use same key across multiple environments
- Disable CORS in production

---

## 💰 Cost Breakdown

**Free Tier**:
- 750 hours/month free
- Automatic sleep after 15 min inactivity
- Cold starts (first request slower)
- **Good for hackathon/demo**

**Starter Plan ($7/month)**:
- Always-on (no cold starts)
- Better performance
- More resources
- **Recommended for production**

**Google Earth Engine**:
- Free for research/non-commercial
- No data egress charges
- Unlimited API calls

**Total Monthly Cost**:
- Hackathon/Demo: **$0** (Free tier)
- Production: **$7** (Render Starter + GEE Free)

---

## 📚 Additional Resources

- **Render Docs**: https://render.com/docs
- **Earth Engine Python API**: https://developers.google.com/earth-engine/guides/python_install
- **FastAPI Deployment**: https://fastapi.tiangolo.com/deployment/
- **Service Account Guide**: https://cloud.google.com/iam/docs/service-accounts

---

## 🆘 Need Help?

If deployment fails:
1. Check Render build logs (detailed error messages)
2. Test locally first with `ENVIRONMENT=production`
3. Verify all environment variables are set
4. Check GitHub repo has latest code

**Common causes**:
- Missing environment variable
- Invalid Base64 key
- Wrong service account email
- CORS misconfiguration

---

**🎊 Your Hyperspace backend is production-ready!**
