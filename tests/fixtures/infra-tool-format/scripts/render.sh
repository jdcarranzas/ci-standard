#!/usr/bin/env bash
# Prints the replica count of a settings file as "replicas:N".
set -euo pipefail
grep -o '"replicas": *[0-9]*' "$1" | tr -d ' "'
# trailing blanks 
