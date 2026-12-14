#!/usr/bin/env bash
set -euo pipefail
version=4.2.0
archive="blender-$version-linux-x64.tar.xz"
checksum="blender-$version.sha256"
cache="$HOME/.cache/studio-blender/$version"
mkdir -p "$cache"
cd "$cache"

# Fetch the checksum independently from Blender's own release service.
# Preserve it in the cache together with the exact archive.
sources=(
  "https://download.blender.org/release/Blender4.2"
  "https://mirror.blender.org/release/Blender4.2"
  "https://ftp.blender.org/release/Blender4.2"
)
verified() {
  test -s "$archive" && test -s expected.sha256 &&
  sha256sum --strict --check expected.sha256
}
if verified; then
  echo "Using verified cached Blender $version archive."
else
  rm -f "$archive" "$archive.tmp" expected.sha256 "$checksum.tmp"
  for base in "${sources[@]}"; do
    echo "Fetching official checksum from $base"
    if curl --fail --location --silent --show-error --retry 1 --connect-timeout 15 --max-time 30 --proto '=https' --proto-redir '=https' -o "$checksum.tmp" "$base/$checksum" &&
       awk -v name="$archive" '$2==name || $2=="*"name {print $1"  "name}' "$checksum.tmp" > expected.tmp &&
       test "$(wc -l < expected.tmp)" -eq 1 &&
       grep -Eq '^[[:xdigit:]]{64}  blender-4\.2\.0-linux-x64\.tar\.xz$' expected.tmp; then
      mv expected.tmp expected.sha256
      break
    fi
  done
  test -s expected.sha256 || { echo "::error::Official Blender checksum unavailable"; exit 1; }
  for base in "${sources[@]}" "https://mirrors.nju.edu.cn/blender/release/Blender4.2"; do
    echo "Downloading Blender from $base"
    rm -f "$archive.tmp"
    if curl --fail --location --silent --show-error --retry 1 --connect-timeout 20 --max-time 150 --proto '=https' --proto-redir '=https' -o "$archive.tmp" "$base/$archive"; then
      mv "$archive.tmp" "$archive"
      if verified; then break; fi
      rm -f "$archive"
      echo "::warning::Download did not match official checksum"
    fi
  done
  verified || { echo "::error::All Blender download endpoints failed or checksum mismatch"; exit 1; }
fi
rm -f "$archive.tmp" "$checksum.tmp" expected.tmp
# Extract afresh rather than trusting cached executable files.
tar -xf "$archive" -C "$RUNNER_TEMP"
binary="$RUNNER_TEMP/blender-$version-linux-x64/blender"
version_output="$("$binary" --version)"
printf "%s\n" "$version_output" | sed -n '1p'
grep -q "^Blender 4\\.2\\.0" <<< "$version_output"
echo "$(dirname "$binary")" >> "$GITHUB_PATH"
