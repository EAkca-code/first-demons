#! /usr/bin/env bash

set -euo pipefail

clear_temp_dir() {
  rm -rf $temp_dir
}

trap clear_temp_dir EXIT

temp_dir=$(mktemp -d)
pushd $temp_dir
  git clone --depth 25 --branch main git@ssh.nova.teachx.ai:teachxai/swe-arena.git
  zip -r swe-arena.zip swe-arena/
popd

rm -rf swe-arena.zip
mv $temp_dir/swe-arena.zip ./
