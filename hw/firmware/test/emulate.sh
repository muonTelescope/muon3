#!/bin/bash
# test/emulate.sh <rp2040js checkout> <image.uf2> [basic|scan|guard]    Needs node and esbuild (ESBUILD=path to use another one).
set -e; o=$(mktemp -d); trap 'rm -rf $o' EXIT
${ESBUILD:-npx --yes esbuild} "$(dirname "$0")/emulate.mts" --bundle --platform=node --format=esm --log-level=error --alias:rp2040js="$1" --outfile=$o/emulate.mjs \
  --tsconfig-raw='{"compilerOptions":{"useDefineForClassFields":false,"target":"es2022"}}'
node $o/emulate.mjs "${@:2}"
