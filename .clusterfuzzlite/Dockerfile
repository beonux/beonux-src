# OSS-Fuzz Rust builder, pinned by digest (tag `latest` on 2026-12-18).
FROM gcr.io/oss-fuzz-base/base-builder-rust@sha256:6dcc9747714999670c3e4d03fdbd598f39161f6a3dc7424d694e1ea8c097d8f2
COPY . $SRC/beonux-core
# ClusterFuzzLite runs $SRC/build.sh; it is not found inside the repo copy.
COPY .clusterfuzzlite/build.sh $SRC/
WORKDIR $SRC/beonux-core
