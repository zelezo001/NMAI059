#!/usr/bin/bash

set -euo pipefail

if ! [ -d 'raw' ]; then
  mkdir "raw"
  mkdir "raw/chd"
  mkdir "raw/se"
fi

#python download-chamber-of-deputies.py raw/chd
#python download-senate.py raw/se

# write headers
echo "session,person,length" > "sessions-chd.csv"
echo "term,session,person,length" > "sessions-se.csv"

for file in raw/chd/*.zip; do
    python process-session-chamber-of-deputies.py "$file" >> 'sessions-chd.csv'
done
for file in raw/se/*.html; do
    python process-session-senate.py "$file" >> 'sessions-se.csv'
done
