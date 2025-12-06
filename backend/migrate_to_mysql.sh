#!/bin/bash

# ============================================================================
# SmartShare - Huawei TaurusDB data seed (Linux/Mac)
# Seeds data to the remote database defined in smartshare_backend/db_manager.py
# Does NOT change Django DATABASES settings.
# ============================================================================

set -e

info() { echo "[INFO] $1"; }
success() { echo "[OK]   $1"; }
warn() { echo "[WARN] $1"; }
error() { echo "[ERR]  $1"; }

info "Starting SmartShare data seed (Huawei TaurusDB)"

# Guard: must run inside backend
if [ ! -f "manage.py" ]; then
  error "manage.py not found. Run this script inside the backend directory."
  exit 1
fi
success "Working directory is backend"

# Step 1: Check Python
if ! command -v python3 >/dev/null 2>&1; then
  error "python3 is not available."
  exit 1
fi
success "python3 detected"

# Step 2: Ensure PyMySQL (used by db_manager)
if ! python3 -c "import pymysql" 2>/dev/null; then
  warn "PyMySQL not found. Installing..."
  if ! pip3 install PyMySQL -q; then
    error "Failed to install PyMySQL"
    exit 1
  fi
fi
success "PyMySQL ready"

# Step 3: Seed data to Huawei TaurusDB
if ! python3 init_mysql_data.py; then
  error "Data seed failed. Check smartshare_backend/db_manager.py and network connectivity."
  exit 1
fi
success "Data seed completed (target: Huawei TaurusDB)"

info "Done."
