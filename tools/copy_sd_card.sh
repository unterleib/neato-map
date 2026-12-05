#!/bin/bash
# Copy a prepared DFPlayer SD folder onto a microSD card (macOS).
#
# Usage (Mac Terminal):  bash copy_sd_card.sh <source_folder> <card_name>
#   <source_folder>  folder with 01/ 02/ ADVERT/ ... (DFPlayer layout)
#   <card_name>      the card's name under /Volumes, e.g. NEATO
#
# Format the card first in Disk Utility: View > Show All Devices, select the
# card (the device, not the volume), Erase: Format "MS-DOS (FAT)",
# Scheme "Master Boot Record". FAT32, MBR, one partition.
#
# What it does: checks the card is FAT32 and removable, deletes everything on
# THAT card (asks first), turns Spotlight off for it, copies the folders in
# sorted order without macOS extra files, removes ._* / .DS_Store /
# .fseventsd / .Spotlight-V100, compares file counts, ejects.
set -euo pipefail
SRC="${1:?source folder}"; NAME="${2:?card name under /Volumes}"
V="/Volumes/$NAME"
[ -d "$SRC" ] || { echo "No folder $SRC"; exit 1; }
[ -d "$V" ] || { echo "Card $V not mounted (ls /Volumes)"; exit 1; }
INFO="$(diskutil info "$V")"
echo "$INFO" | grep -q "FAT32" || { echo "$V is not FAT32. Erase it as MS-DOS (FAT) + Master Boot Record first."; exit 1; }
echo "$INFO" | grep -Eq "Removable Media: +(Removable|Yes)|Protocol: +(USB|Secure Digital)" \
  || { echo "$V does not look like a removable card. Stopping."; exit 1; }
SIZE="$(echo "$INFO" | awk -F: '/Disk Size|Volume Total Space/ {print $2; exit}')"
echo "Card: $V ($SIZE)"
read -r -p "Delete EVERYTHING on $V and copy $SRC? Type yes: " ok
[ "$ok" = "yes" ] || { echo "Stopped."; exit 1; }

mdutil -i off "$V" >/dev/null 2>&1 || true
find "$V" -mindepth 1 -maxdepth 1 ! -name ".Spotlight-V100" -exec rm -rf {} + 2>/dev/null || true
touch "$V/.metadata_never_index"

# copy folder by folder, file by file, in sorted order (DFPlayer reads the
# FAT order for some commands; sorted copy keeps it equal to the names)
for d in $(cd "$SRC" && ls -d */ | tr -d / | sort); do
  mkdir "$V/$d"
  for f in $(cd "$SRC/$d" && ls | grep -Ei '\.(mp3|wav)$' | sort); do
    cp -X "$SRC/$d/$f" "$V/$d/$f"
  done
done
sync
dot_clean -m "$V" || true
find "$V" -name "._*" -delete 2>/dev/null || true
find "$V" -name ".DS_Store" -delete 2>/dev/null || true
rm -rf "$V/.fseventsd" "$V/.Spotlight-V100" "$V/.Trashes" 2>/dev/null || true

echo "Folder    source  card"
bad=0
for d in $(cd "$SRC" && ls -d */ | tr -d / | sort); do
  a=$(ls "$SRC/$d" | grep -Eci '\.(mp3|wav)$' || true); b=$(ls "$V/$d" | grep -Eci '\.(mp3|wav)$' || true)
  printf "%-8s  %6s  %4s\n" "$d" "$a" "$b"; [ "$a" = "$b" ] || bad=1
done
hidden=$(find "$V" -name "._*" | wc -l | tr -d ' ')
echo "Hidden ._ files left: $hidden"
[ $bad = 0 ] && [ "$hidden" = 0 ] || { echo "MISMATCH - do not use the card yet."; exit 1; }
diskutil eject "$V" && echo "Done. Card ejected, put it in the DFPlayer."
