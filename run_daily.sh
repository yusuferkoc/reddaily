#!/bin/bash
# Reddit Daily Digest — Günlük çalıştırma script'i
# macOS launchd veya crontab ile çalıştırılabilir.

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/logs"
mkdir -p "${LOG_DIR}"

DATE=$(date +%Y-%m-%d)
LOG_FILE="${LOG_DIR}/${DATE}.log"

echo "[$(date)] Reddit Daily Digest başlatılıyor..." >> "${LOG_FILE}"

# Venv Python3 ile ana script'i çalıştır (unbuffered log)
PYTHONUNBUFFERED=1 "${SCRIPT_DIR}/.venv/bin/python3" "${SCRIPT_DIR}/run_digest.py" >> "${LOG_FILE}" 2>&1

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "[$(date)] ✅ Başarıyla tamamlandı." >> "${LOG_FILE}"
    # macOS bildirimi gönder (opsiyonel)
    osascript -e "display notification \"Günlük Reddit özeti hazır! digests/${DATE}.md\" with title \"📰 Reddit Digest\"" 2>/dev/null || true
else
    echo "[$(date)] ❌ Hata ile sonlandı (exit code: $EXIT_CODE)" >> "${LOG_FILE}"
    osascript -e "display notification \"Reddit özeti oluşturulurken hata oluştu!\" with title \"⚠️ Reddit Digest Hatası\"" 2>/dev/null || true
fi

exit $EXIT_CODE
