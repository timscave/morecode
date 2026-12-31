#!/usr/bin/env bash
# Pulls a clean Ubuntu 24.04 for the package tests, and prints the name of the image it got.
#
#   desktop/scripts/pull-ubuntu.sh        CONTAINER_ENGINE=podman to use podman
#                                         MORECODE_SMOKE_IMAGE=<image> for that image and no other
#                                         MORECODE_SMOKE_WAITS="15 45" for the seconds between tries
#
# Docker's official image, from whichever registry gives it: each refuses GitHub's shared runners for
# a while, Docker Hub (#380) and Amazon's mirror ("Data limit exceeded") alike, but not all at once.
set -euo pipefail

engine="${CONTAINER_ENGINE:-docker}"
images=(
  public.ecr.aws/docker/library/ubuntu:24.04
  mirror.gcr.io/library/ubuntu:24.04
  docker.io/library/ubuntu:24.04
)
[ -z "${MORECODE_SMOKE_IMAGE:-}" ] || images=("$MORECODE_SMOKE_IMAGE")

for wait in ${MORECODE_SMOKE_WAITS-15 45 90 180} -; do
  for image in "${images[@]}"; do
    if "$engine" pull -q "$image" >/dev/null; then
      echo "$image"
      exit
    fi
    echo "pulling $image failed" >&2
  done
  [ "$wait" = - ] || { echo "again in $wait s" >&2; sleep "$wait"; }
done
echo "could not pull ${images[*]}" >&2
exit 1
