#!/usr/bin/env sh
# Neue Arbeitsversion einspielen: ./update.sh [zip]
cd "$(dirname "$0")" && python3 tools/es.py update "$@"
