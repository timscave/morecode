#!/usr/bin/env bash
# Builds the PostgreSQL that SQL problems run on (docs/architecture/judge.md, "The bundled Postgres"):
# the server, libpq and a ready-made database, in one archive that runtime.lock pins.
# A development step: it needs Docker and the network, and is run only to move to a new version.
set -euo pipefail

version=19.0
source_sha=a89fd70efbad6a08c7dbed8d4872e3af30170d9e5ca9dc7906523be95b4e692d
build=1 # raise it when the archive changes and the version does not

root="$(cd "$(dirname "$0")/.." && pwd)"
arch="$(uname -m)" # the server and its database are made on the architecture they are for
out="${1:-$root/.cache/archives}"
name="postgres-$version-$build-$arch"

# What the compiler made, kept so that a change to the rest does not compile it again.
compiled="$root/.cache/postgres-$version-$arch"
mkdir -p "$out" "$compiled"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/in" "$work/out"
if [ ! -f "$compiled/done" ]; then
  curl --proto '=https' --proto-redir '=https' -sSfL --retry 3 -o "$work/in/source.tar.bz2" \
    "https://ftp.postgresql.org/pub/source/v$version/postgresql-$version.tar.bz2"
  echo "$source_sha  $work/in/source.tar.bz2" | sha256sum --check --quiet
fi

cat >"$work/in/postgresql.conf" <<'CONF'
# One run, one user, one core, and nothing worth keeping.
listen_addresses = ''
max_connections = 10
shared_buffers = 16MB
dynamic_shared_memory_type = mmap
io_method = sync
fsync = off
synchronous_commit = off
full_page_writes = off
wal_level = minimal
max_wal_senders = 0
min_wal_size = 2MB
max_wal_size = 16MB
autovacuum = off
max_worker_processes = 0
max_parallel_workers = 0
max_logical_replication_workers = 0
jit = off
logging_collector = off
TimeZone = 'UTC'
CONF

cat >"$work/in/build.sh" <<'BUILD'
set -euo pipefail
trap 'chown -R "$owner" /out /build' EXIT # also when it fails, so that the caller can clean up
owner="$1"
if [ ! -f /build/done ]; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends gcc make libc6-dev bison flex perl bzip2 >/dev/null
  mkdir /src && tar -xjf /in/source.tar.bz2 -C /src --strip-components=1
  cd /src
  # Only libc is needed at run time. The prefix has no "postgres" in it, so files go in
  # lib/postgresql and share/postgresql, which the server finds from where it is.
  ./configure --prefix=/build --without-icu --without-readline --without-zlib --disable-nls >/dev/null
  make -s -j"$(nproc)" >/dev/null 2>&1
  make -s install-strip >/dev/null
  cp COPYRIGHT /build/
  touch /build/done
fi

to=/out/postgres
mkdir -p "$to/bin" "$to/lib/postgresql" "$to/share"
cp /build/bin/postgres "$to/bin/"
cp -L /build/lib/libpq.so.5 "$to/lib/"
cp /build/lib/postgresql/{plpgsql,dict_snowball}.so "$to/lib/postgresql/"
cp -r /build/share/postgresql "$to/share/"
cp /build/COPYRIGHT "$to/"

# The ready-made database: `practice`, owned by `student`, who is no administrator. pg_hba.conf lets
# nobody else in, and the databases a server normally has are gone, which halves what a run unpacks.
useradd --create-home builder
chmod 755 /build
su -s /bin/bash builder -c '
  set -euo pipefail
  cd ~
  export PATH=/build/bin:$PATH
  initdb -D data -U postgres -A trust -E UTF8 --locale-provider=builtin --locale=C.UTF-8 \
    --wal-segsize=1 --no-sync >/dev/null
  cat /in/postgresql.conf >>data/postgresql.conf
  single() { postgres --single -j -D data "$1" >>log 2>&1; }
  printf "%s;\n\n" "create role student login" "create database practice owner student" \
    "update pg_database set datistemplate = false" "drop database template0" \
    "drop database postgres" | single template1
  printf "%s;\n\n" "drop database template1" "vacuum freeze" | single practice
  if grep -E "ERROR|FATAL|PANIC" log; then exit 1; fi
  echo "local practice student trust" >data/pg_hba.conf
  pg_resetwal -D data >/dev/null
  tar -cf database.tar --owner=0 --group=0 --sort=name -C data .
'
cp /home/builder/database.tar "$to/"
BUILD

docker run --rm -v "$work/in:/in:ro" -v "$work/out:/out" -v "$compiled:/build" ubuntu:22.04 \
  bash /in/build.sh "$(id -u):$(id -g)"

tar -C "$work/out" --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 -cf - postgres |
  gzip -9n >"$out/$name.tar.gz"
sha256sum "$out/$name.tar.gz"
du -h "$out/$name.tar.gz"
