#!/bin/bash

date=$(date +%Y-%m-%d)
branch=$(git branch --show-current)

cat > handoff.md <<EOF
# Dev Handoff
**Date: $date**<br>
**Branch: $branch**<br>
**Issue:**<br>
**Milestone:**<br>

## Current Objective:
<br>
<br>

## Implementation
[ ] First step
<br>

## Next Steps
<br>

## Relative Files:
<br>

## Notes:
EOF

<-!-- -->
