#!/bin/bash

set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

SOURCE="$BASE_DIR/source"
BACKUP="$BASE_DIR/backup"
LOG="$BASE_DIR/backup.log"

MODE="${1:-backup}"

mkdir -p "$SOURCE" "$BACKUP"

case "$MODE" in

    backup)
        echo "Starting incremental backup..."

        rsync -av --itemize-changes \
            "$SOURCE/" "$BACKUP/" | tee -a "$LOG"

        echo "Backup completed!"
        ;;

    restore)
        echo "Restoring files..."

        rsync -av --itemize-changes \
            "$BACKUP/" "$SOURCE/" | tee -a "$LOG"

        echo "Restore completed!"
        ;;

    *)
        echo "Usage: ./backup.sh [backup|restore]"
        exit 1
        ;;

esac
