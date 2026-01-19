#!/bin/bash
# MailU Database Backup Script
# 
# This script creates backups of SQLite database and ChromaDB vector database.
# Supports automated scheduling via cron.

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
BACKUP_DIR="${PROJECT_ROOT}/data/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RETENTION_DAYS=7

# Database paths
DB_PATH="${PROJECT_ROOT}/data/mailu.db"
CHROMA_PATH="${PROJECT_ROOT}/data/chroma_data"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Backup SQLite database
backup_sqlite() {
    log_info "Starting SQLite database backup..."
    
    if [ ! -f "$DB_PATH" ]; then
        log_warn "Database file not found: $DB_PATH"
        return 1
    fi
    
    BACKUP_FILE="${BACKUP_DIR}/mailu_db_${TIMESTAMP}.db"
    
    # Copy database file
    cp "$DB_PATH" "$BACKUP_FILE"
    
    # Compress backup
    gzip "$BACKUP_FILE"
    
    log_info "SQLite backup created: ${BACKUP_FILE}.gz"
    echo "${BACKUP_FILE}.gz"
}

# Backup ChromaDB
backup_chromadb() {
    log_info "Starting ChromaDB backup..."
    
    if [ ! -d "$CHROMA_PATH" ]; then
        log_warn "ChromaDB directory not found: $CHROMA_PATH"
        return 1
    fi
    
    BACKUP_FILE="${BACKUP_DIR}/chroma_data_${TIMESTAMP}.tar.gz"
    
    # Create tar archive with compression
    tar -czf "$BACKUP_FILE" -C "$(dirname "$CHROMA_PATH")" "$(basename "$CHROMA_PATH")"
    
    log_info "ChromaDB backup created: $BACKUP_FILE"
    echo "$BACKUP_FILE"
}

# Clean old backups
cleanup_old_backups() {
    log_info "Cleaning up backups older than ${RETENTION_DAYS} days..."
    
    find "$BACKUP_DIR" -type f -name "*.gz" -mtime +${RETENTION_DAYS} -delete
    
    BACKUP_COUNT=$(find "$BACKUP_DIR" -type f -name "*.gz" | wc -l)
    log_info "Retained ${BACKUP_COUNT} backup(s)"
}

# Verify backup integrity
verify_backup() {
    local backup_file=$1
    
    if [ -z "$backup_file" ] || [ ! -f "$backup_file" ]; then
        log_error "Backup file not found: $backup_file"
        return 1
    fi
    
    # Check if backup file is readable and not empty
    if [ ! -s "$backup_file" ]; then
        log_error "Backup file is empty: $backup_file"
        return 1
    fi
    
    log_info "Backup verified: $backup_file"
    return 0
}

# Main execution
main() {
    log_info "Starting MailU backup process..."
    
    # Create backup directory
    mkdir -p "$BACKUP_DIR"
    
    # Backup SQLite
    SQLITE_BACKUP=$(backup_sqlite || echo "")
    
    # Backup ChromaDB
    CHROMA_BACKUP=$(backup_chromadb || echo "")
    
    # Verify backups
    if [ -n "$SQLITE_BACKUP" ]; then
        verify_backup "$SQLITE_BACKUP" || log_error "SQLite backup verification failed"
    fi
    
    if [ -n "$CHROMA_BACKUP" ]; then
        verify_backup "$CHROMA_BACKUP" || log_error "ChromaDB backup verification failed"
    fi
    
    # Cleanup old backups
    cleanup_old_backups
    
    log_info "Backup process completed"
    
    # Summary
    echo ""
    log_info "Backup Summary:"
    [ -n "$SQLITE_BACKUP" ] && echo "  SQLite: $SQLITE_BACKUP"
    [ -n "$CHROMA_BACKUP" ] && echo "  ChromaDB: $CHROMA_BACKUP"
    echo ""
}

# Run main function
main "$@"
