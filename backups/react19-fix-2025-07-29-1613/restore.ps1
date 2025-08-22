# React 19 Fix Backup Restore Script
# Created: July 29, 2025 16:13
# 
# This script restores files from the backup made before React 19 compatibility fixes
# Run this script from the root of the project directory

Write-Host "Restoring files from React 19 fix backup..." -ForegroundColor Yellow

$backupDir = "backups\react19-fix-2025-07-29-1613"
$rootDir = "..\.."

# Restore main config files
Copy-Item "$backupDir\package.json.backup" "$rootDir\package.json" -Force
Copy-Item "$backupDir\package-lock.json.backup" "$rootDir\package-lock.json" -Force
Copy-Item "$backupDir\tsconfig.json.backup" "$rootDir\tsconfig.json" -Force
Copy-Item "$backupDir\vite.config.ts.backup" "$rootDir\vite.config.ts" -Force

# Restore source files
Copy-Item "$backupDir\DashboardPage.tsx.backup" "$rootDir\src\pages\dashboard\DashboardPage.tsx" -Force
Copy-Item "$backupDir\MainLayout.tsx.backup" "$rootDir\src\components\layout\MainLayout.tsx" -Force
Copy-Item "$backupDir\Navigation.tsx.backup" "$rootDir\src\components\layout\Navigation.tsx" -Force

Write-Host "Files restored successfully!" -ForegroundColor Green
Write-Host "You may need to run 'npm install' to restore dependencies" -ForegroundColor Cyan
