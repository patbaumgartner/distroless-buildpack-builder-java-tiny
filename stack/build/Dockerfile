# Build image for the CNB lifecycle.
# Ubuntu 24.04 provides the full toolchain needed to compile Java apps
# with the Paketo Java and Java Native Image buildpacks.
#
# The Ubuntu major version is a HARD COMPATIBILITY CONSTRAINT, not a
# free-floating dependency. GraalVM links Native Image binaries against this
# image's glibc, but they execute in the run image (Google Distroless, Debian
# 13, glibc 2.41). Building on a newer glibc than the runtime provides emits
# symbol references the runtime cannot resolve, and the binary dies at startup
# with "version `GLIBC_2.xx' not found".
#
#   ubuntu:24.04 -> glibc 2.39  <= 2.41  OK
#   ubuntu:26.04 -> glibc 2.43   > 2.41  BREAKS Native Image at runtime
#
# Do not raise this past the run image's glibc. See .github/dependabot.yml,
# which restricts this image to patch/digest updates for the same reason.

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09

ARG CNB_USER_ID=1000
ARG CNB_GROUP_ID=1000
ARG CNB_STACK_ID="io.buildpacks.stacks.noble"

LABEL io.buildpacks.stack.id="${CNB_STACK_ID}"
LABEL io.buildpacks.base.distro.name="ubuntu"
LABEL io.buildpacks.base.distro.version="24.04"
LABEL maintainer="patbaumgartner"
LABEL org.opencontainers.image.source="https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny"
LABEL org.opencontainers.image.description="Build image for the Distroless Buildpack Builder Java Tiny (Ubuntu 24.04 Noble)"

# Install build-time dependencies for Java (JVM and Native Image).
ARG APT_OPTIONS="-o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30"
# hadolint ignore=DL3008
RUN DEBIAN_FRONTEND=noninteractive apt-get ${APT_OPTIONS} update \
    && DEBIAN_FRONTEND=noninteractive apt-get ${APT_OPTIONS} install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    curl \
    fontconfig \
    git \
    libssl-dev \
    netbase \
    openssl \
    tzdata \
    unzip \
    xz-utils \
    zip \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Create the CNB user/group (remove default 'ubuntu' user if present).
RUN if getent passwd ubuntu >/dev/null 2>&1; then userdel --remove ubuntu; fi \
    && if getent group ubuntu >/dev/null 2>&1; then groupdel ubuntu; fi \
    && groupadd --gid "${CNB_GROUP_ID}" cnb \
    && useradd \
    --uid  "${CNB_USER_ID}" \
    --gid  cnb \
    --shell /bin/bash \
    --create-home \
    cnb

# Create CNB working directories.
RUN mkdir -p /workspace /cnb/buildpacks /platform /layers \
    && chown -R cnb:cnb /workspace /cnb /platform /layers

# Older buildpacks still read the stack ID and user settings from the build image.
ENV CNB_STACK_ID="${CNB_STACK_ID}"
ENV CNB_USER_ID="${CNB_USER_ID}"
ENV CNB_GROUP_ID="${CNB_GROUP_ID}"

USER cnb
