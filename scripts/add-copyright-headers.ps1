# Add Copyright Headers to Source Files (Windows PowerShell)
# Usage: .\scripts\add-copyright-headers.ps1

$ErrorActionPreference = "Continue"

$CopyrightHeaderTS = @"
// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg

"@

$CopyrightHeaderPY = @"
# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg

"@

$filesUpdated = 0

function Test-HasCopyright {
    param([string]$FilePath)
    try {
        $content = Get-Content $FilePath -Raw -ErrorAction Stop
        return $content -match "Copyright.*Phillip-Juan van der Berg"
    } catch {
        Write-Host "[WARNING] Could not read $FilePath" -ForegroundColor Yellow
        return $true  # Skip files we can't read
    }
}

function Add-TSHeader {
    param([string]$FilePath)
    try {
        if (!(Test-HasCopyright $FilePath)) {
            $content = Get-Content $FilePath -Raw -ErrorAction Stop
            Set-Content $FilePath -Value ($CopyrightHeaderTS + $content) -NoNewline -ErrorAction Stop
            Write-Host "[ADDED] $FilePath" -ForegroundColor Green
            $script:filesUpdated++
        } else {
            Write-Host "[SKIP] $FilePath" -ForegroundColor Gray
        }
    } catch {
        Write-Host "[ERROR] $FilePath : $($_.Exception.Message)" -ForegroundColor Red
    }
}

function Add-PYHeader {
    param([string]$FilePath)
    try {
        if (!(Test-HasCopyright $FilePath)) {
            $content = Get-Content $FilePath -Raw -ErrorAction Stop
            $firstLine = (Get-Content $FilePath -TotalCount 1 -ErrorAction Stop)

            if ($firstLine -match "^#!") {
                # Insert after shebang
                $lines = Get-Content $FilePath -ErrorAction Stop
                $newContent = $lines[0] + "`n" + $CopyrightHeaderPY + ($lines[1..($lines.Length-1)] -join "`n")
                Set-Content $FilePath -Value $newContent -NoNewline -ErrorAction Stop
            } else {
                Set-Content $FilePath -Value ($CopyrightHeaderPY + $content) -NoNewline -ErrorAction Stop
            }
            Write-Host "[ADDED] $FilePath" -ForegroundColor Green
            $script:filesUpdated++
        } else {
            Write-Host "[SKIP] $FilePath" -ForegroundColor Gray
        }
    } catch {
        Write-Host "[ERROR] $FilePath : $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "ARIA Copyright Header Injection" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# TypeScript/JavaScript files (frontend)
Write-Host "Processing TypeScript/JavaScript files..." -ForegroundColor Yellow
if (Test-Path "frontend\src") {
    Get-ChildItem -Path "frontend\src" -Include *.ts,*.tsx,*.js,*.jsx -Recurse -File | Where-Object {
        $_.FullName -notmatch "node_modules"
    } | ForEach-Object {
        Add-TSHeader $_.FullName
    }
} else {
    Write-Host "[SKIP] frontend/src directory not found" -ForegroundColor Yellow
}

# TypeScript files (backend)
Write-Host ""
Write-Host "Processing Backend TypeScript files..." -ForegroundColor Yellow
if (Test-Path "backend\src") {
    Get-ChildItem -Path "backend\src" -Include *.ts,*.js -Recurse -File | Where-Object {
        $_.FullName -notmatch "node_modules"
    } | ForEach-Object {
        Add-TSHeader $_.FullName
    }
} else {
    Write-Host "[SKIP] backend/src directory not found" -ForegroundColor Yellow
}

# Python files (agent)
Write-Host ""
Write-Host "Processing Python files..." -ForegroundColor Yellow
if (Test-Path "agent") {
    Get-ChildItem -Path "agent" -Include *.py -Recurse -File | Where-Object {
        $_.FullName -notmatch "__pycache__" -and $_.FullName -notmatch "venv"
    } | ForEach-Object {
        Add-PYHeader $_.FullName
    }
} else {
    Write-Host "[SKIP] agent directory not found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Summary: $filesUpdated files updated" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Review changes: git diff"
Write-Host "2. Test build: docker-compose build"
Write-Host "3. Commit: git add . && git commit -m 'chore: add copyright headers to source files'"
