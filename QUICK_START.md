# Quick Start — Run locally

Open two PowerShell terminals.

Terminal A — Backend

```powershell
cd P:\AI_Data_Analyst\backend
# (first time only)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend_requirements.txt

# start backend (FastAPI)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal B — Frontend

```powershell
cd P:\AI_Data_Analyst\frontend
# (first time only)
npm install

# start Next.js on port 3001
npm run dev -- -p 3001
```

Open the app: http://localhost:3001  
API docs: http://localhost:8000/docs
# ⚡ QUICK START - COPY & PASTE COMMANDS

## 🟢 START EVERYTHING FROM SCRATCH

### **Step 1: First-Time Setup Only (Do this once)**

```powershell
# Create virtual environment
cd p:\AI_Data_Analyst\backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install --upgrade pip
pip install -r backend_requirements.txt

# Setup frontend
cd p:\AI_Data_Analyst\frontend
npm install

# Done! Don't need to do this again
```

---

## 🟡 START SERVERS (Do this every time)

### **Terminal 1 - Backend**
Copy and paste this entire command:

```powershell
cd p:\AI_Data_Analyst\backend; .\\.venv\\Scripts\\Activate.ps1; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Look for:** `INFO:     Application startup complete.`

---

### **Terminal 2 - Frontend**
Copy and paste this entire command:

```powershell
cd p:\AI_Data_Analyst\frontend; npm run dev
```

**Look for:** `✓ Ready in X.Xs` and `- Local: http://localhost:3001`

---

## 🟠 LOGIN & TEST

### **In a PowerShell Terminal (Terminal 3)**

```powershell
# Test 1: Check if backend is running
Invoke-RestMethod http://localhost:8000/health

# Expected: {"status": "ok", "message": "Backend is running"}

# Test 2: Login
$credentials = @{username = "analyst"; password = "pass123"} | ConvertTo-Json
Invoke-RestMethod http://localhost:8000/login -Method POST -ContentType "application/json" -Body $credentials

# Expected: {"access_token": "...", "token_type": "bearer", "role": "analyst"}
```

---

## 🟢 OPEN IN BROWSER

```
http://localhost:3001
```

**Login with:**
- Username: `analyst` (or `admin`)
- Password: `pass123`

---

## 📊 UPLOAD & TEST DATA

1. Click "Upload CSV"
2. Name: `Sales Data`
3. Description: `Sample sales data`
4. File: `p:\AI_Data_Analyst\sample_data\sales_sample.csv`
5. Click **Upload**

---

## ❓ ASK A QUESTION

After upload, in the Query box type:

```
Show revenue by region
```

Click **Analyze** and wait for results!

---

## 🛑 STOP SERVERS

In each terminal where server is running:
- Press `CTRL + C`

---

## 🔄 RESTART EVERYTHING

Just repeat "START SERVERS" section. No setup needed after first time.

---

## ✅ CHECKLIST

- [ ] Backend terminal shows "Application startup complete"
- [ ] Frontend terminal shows "Ready in X.Xs"
- [ ] Browser opens to http://localhost:3001
- [ ] Can login with analyst/pass123
- [ ] Can upload CSV file
- [ ] Can ask question and get results

---

## 📞 IF SOMETHING BREAKS

### "Backend not responding"
```powershell
# Kill any existing backend
Get-Process python | Stop-Process -Force

# Restart it
cd p:\AI_Data_Analyst\backend; .\\.venv\\Scripts\\Activate.ps1; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### "Port already in use"
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill it (replace PID with the number shown)
Stop-Process -Id <PID> -Force
```

### "Failed to fetch error"
1. Check backend is running: `Invoke-RestMethod http://localhost:8000/health`
2. Check frontend .env.local has: `NEXT_PUBLIC_API_URL=http://localhost:8000`
3. Restart both servers

### "CSV upload fails"
1. Make sure file exists: `ls p:\AI_Data_Analyst\sample_data\sales_sample.csv`
2. Make sure file is valid CSV (open in notepad, check format)
3. Check backend `data/` folder has write permissions

---

**That's it! You're good to go! 🚀**
