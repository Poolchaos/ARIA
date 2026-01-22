#!/bin/bash
# Script to add copyright headers to source files
# Usage: ./scripts/add-copyright-headers.sh

set -e

COPYRIGHT_HEADER_TS="// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"

COPYRIGHT_HEADER_PY="# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"

# Counter
files_updated=0

# Function to check if file already has copyright header
has_copyright() {
    local file="$1"
    grep -q "Copyright.*Phillip-Juan van der Berg" "$file" 2>/dev/null
}

# Function to add TypeScript/JavaScript header
add_ts_header() {
    local file="$1"
    if ! has_copyright "$file"; then
        echo "$COPYRIGHT_HEADER_TS" | cat - "$file" > temp && mv temp "$file"
        echo "✓ Added header to: $file"
        ((files_updated++))
    else
        echo "○ Skipped (has header): $file"
    fi
}

# Function to add Python header
add_py_header() {
    local file="$1"
    if ! has_copyright "$file"; then
        # Check if file starts with shebang
        if head -n 1 "$file" | grep -q "^#!"; then
            # Insert after shebang
            (head -n 1 "$file"; echo "$COPYRIGHT_HEADER_PY"; tail -n +2 "$file") > temp && mv temp "$file"
        else
            echo "$COPYRIGHT_HEADER_PY" | cat - "$file" > temp && mv temp "$file"
        fi
        echo "✓ Added header to: $file"
        ((files_updated++))
    else
        echo "○ Skipped (has header): $file"
    fi
}

echo "================================"
echo "ARIA Copyright Header Injection"
echo "================================"
echo ""

# TypeScript/JavaScript files (frontend)
echo "Processing TypeScript/JavaScript files..."
find frontend/src -type f \( -name "*.ts" -o -name "*.tsx" -o -name "*.js" -o -name "*.jsx" \) -not -path "*/node_modules/*" | while read file; do
    add_ts_header "$file"
done

# TypeScript files (backend)
echo ""
echo "Processing Backend TypeScript files..."
find backend/src -type f \( -name "*.ts" -o -name "*.js" \) -not -path "*/node_modules/*" | while read file; do
    add_ts_header "$file"
done

# Python files (agent)
echo ""
echo "Processing Python files..."
find agent -type f -name "*.py" -not -path "*/__pycache__/*" -not -path "*/venv/*" | while read file; do
    add_py_header "$file"
done

echo ""
echo "================================"
echo "Summary: $files_updated files updated"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Review changes: git diff"
echo "2. Test build: docker-compose build"
echo "3. Commit: git add . && git commit -m 'chore: add copyright headers to source files'"
