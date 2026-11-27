#!/usr/bin/env bash
set -e

echo "Running pre-commit privacy & secret scan..."

if grep -rnE -i \
  --exclude-dir={.git,.github,__pycache__,venv,.venv} \
  --exclude=privacy_audit.sh \
  "(password|passwd|secret|token|api_key|apikey|private_key|192\.168\.|10\.[0-9]{1,3}\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|/home/[a-zA-Z0-9_-]+|[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})" .; then
  echo "❌ Potential sensitive data found! Please review before pushing."
  exit 1
else
  echo "✅ Clean: No hardcoded secrets, local IPs, or personal paths detected."
fi
