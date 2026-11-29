#!/bin/bash
# rend une liste d'identifiants (e01 s01 ...) l'un après l'autre
cd /home/claude/comptines
for id in "$@"; do
  python3 -m quiz.build quiz.month $id render 2>&1 | grep -v OOV | tail -2
done
echo BATCH_DONE
