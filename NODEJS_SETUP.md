# Node.js Setup Guide for SIM Analytics Platform

## 📥 Installing Node.js

### Option 1: Official Node.js Installer (Recommended)
1. **Download Node.js:**
   - Visit: https://nodejs.org/
   - Download the **LTS version** (Long Term Support)
   - Choose the Windows installer (.msi file)

2. **Install Node.js:**
   - Run the downloaded installer
   - Follow the installation wizard
   - **Important:** Make sure "Add to PATH" is checked
   - This will install both Node.js and npm

3. **Verify Installation:**
   ```powershell
   node --version
   npm --version
   ```

### Option 2: Using Chocolatey (If you have Chocolatey)
```powershell
# Install Chocolatey first if you don't have it:
# https://chocolatey.org/install

choco install nodejs
```

### Option 3: Using Winget (Windows Package Manager)
```powershell
winget install OpenJS.NodeJS
```

## 🚀 Quick Start After Node.js Installation

### 1. Verify Node.js Installation
```powershell
# Check versions
node --version    # Should show v18.x.x or v20.x.x
npm --version     # Should show 9.x.x or 10.x.x

# Check PATH
where node
where npm
```

### 2. Install Project Dependencies
```powershell
# Navigate to project directory
cd "c:\Users\ryadya\OneDrive - ASSA ABLOY Group\Documents\VScode Projects\Sim-Analysis-Dashboard"

# Install all dependencies
npm install
```

### 3. Set Up Environment Variables
```powershell
# Copy the example environment file
copy .env.example .env.development

# Edit the file with your backend URL
notepad .env.development
```

**Edit `.env.development` to match your backend:**
```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_API_TIMEOUT=10000

# Authentication
VITE_TOKEN_REFRESH_THRESHOLD=300000
VITE_AUTH_REDIRECT_DELAY=2000

# Feature Flags
VITE_ENABLE_DEV_TOOLS=true
VITE_ENABLE_DEBUG_LOGGING=true
VITE_ENABLE_PROVIDER_THEMES=true

# Dashboard Settings
VITE_DASHBOARD_AUTO_REFRESH=true
VITE_DASHBOARD_REFRESH_INTERVAL=30000
VITE_DASHBOARD_CHART_ANIMATION=true

# Provider Themes
VITE_DEFAULT_PROVIDER=mtn
VITE_MTN_PRIMARY_COLOR=#FFCC00
VITE_VODACOM_PRIMARY_COLOR=#E60000
VITE_CELLC_PRIMARY_COLOR=#004B87
```

### 4. Start Development Server
```powershell
# Start the frontend development server
npm run dev
```

The application should now be running at `http://localhost:5173`

### 5. Build for Production
```powershell
# Create production build
npm run build

# Preview production build
npm run preview
```

## 🔧 Troubleshooting

### Common Issues:

#### 1. "npm is not recognized"
- **Solution:** Node.js wasn't added to PATH
- **Fix:** Reinstall Node.js and ensure "Add to PATH" is checked
- **Alternative:** Manually add Node.js to PATH:
  1. Open System Properties → Environment Variables
  2. Add `C:\Program Files\nodejs` to PATH
  3. Restart PowerShell

#### 2. Permission Errors
```powershell
# Run PowerShell as Administrator or use:
npm install --no-optional
```

#### 3. Firewall/Antivirus Blocking
- Add exceptions for Node.js and npm
- Temporarily disable antivirus during installation

#### 4. Network/Proxy Issues
```powershell
# Configure npm proxy if needed
npm config set proxy http://proxy-server:port
npm config set https-proxy http://proxy-server:port
```

### 5. PowerShell Execution Policy
```powershell
# Check execution policy
Get-ExecutionPolicy

# If restricted, set to RemoteSigned
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## 📋 Development Workflow

### Daily Development:
```powershell
# 1. Start backend (in separate terminal)
cd backend
python -m uvicorn app.main:app --reload

# 2. Start frontend
cd frontend  # or root directory
npm run dev
```

### Code Quality:
```powershell
# Run linting
npm run lint

# Fix linting issues
npm run lint:fix

# Type checking
npm run type-check
```

### Building:
```powershell
# Development build
npm run build

# Production build with optimizations
npm run build:prod
```

## 🔗 Useful Commands

### Package Management:
```powershell
# Install new package
npm install package-name

# Install dev dependency
npm install -D package-name

# Update all packages
npm update

# Check for outdated packages
npm outdated
```

### Development:
```powershell
# Start with specific port
npm run dev -- --port 3000

# Start with host binding (for network access)
npm run dev -- --host

# Clear npm cache
npm cache clean --force
```

## 🎯 Next Steps After Setup

1. **Verify Frontend Starts:**
   - Open http://localhost:5173
   - Check browser console for errors

2. **Test API Connection:**
   - Try logging in with test credentials
   - Check network tab for API calls

3. **Explore Features:**
   - File upload functionality
   - Dashboard real-time updates
   - Provider theme switching

4. **Backend Integration:**
   - Ensure FastAPI backend is running
   - Test all API endpoints
   - Verify file upload processing

## 📞 Support

If you encounter issues:
1. Check the browser console for errors
2. Check the network tab for failed API calls
3. Verify environment variables are correct
4. Ensure backend is running and accessible

The application is fully prepared for development once Node.js is installed!
