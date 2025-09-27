run 
```
cd backend; .venv\Scripts\activate; python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

and
```
cd frontend; .venv\Scripts\activate; python -m http.server 5173   
```

and
```
sqlite3 dev.db
```


# Backend
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Frontend
cd frontend
python -m http.server 3000



## 🚀 **Correct Instructions to Run Both Servers**

### **Step 1: Start Backend Server**
Open a new terminal/PowerShell window and run these commands:

```powershell
# Navigate to the project root
cd "C:\Users\durve\OneDrive\Desktop\SEM 5\2TH3. DATABASE MANAGEMENT SYSTEMS\SCE"

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Navigate to backend directory
cd backend

# Start backend server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8004
```

### **Step 2: Start Frontend Server**
Open another terminal/PowerShell window and run:

```powershell
# Navigate to the project root
cd "C:\Users\durve\OneDrive\Desktop\SEM 5\2TH3. DATABASE MANAGEMENT SYSTEMS\SCE"

# Navigate to frontend directory
cd frontend

# Start frontend server
python -m http.server 3000
```

