# Run image for CNB-built Java applications.
#
# Two-stage build: an Ubuntu helper copies distroless/cc into /rootfs, strips
# libraries Java never uses, and adds the CNB user. The final image is assembled
# FROM scratch using only that trimmed rootfs.
# Architecture-agnostic: usr/lib/*/ globs cover both amd64 and arm64.

# Stage 1: Trim distroless/cc
# The distroless/cc image bundles OpenSSL (libssl3 + libcrypto, ~4 MB), a full CA
# certificate bundle, and libgomp, which a JVM-only workload never dlopens.
# Because distroless has no shell we cannot run rm inside it directly;
# instead we copy its entire filesystem into /rootfs inside an Ubuntu helper layer,
# delete the dead-weight files, and hand /rootfs to the scratch stage below.
FROM gcr.io/distroless/cc-debian13:nonroot@sha256:147226966a55b5d45e282d5c504872f2b0abcc2ef2a3a7eba44f8e175f872bdd AS distroless-src
# hadolint ignore=DL3006
FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd AS cc-trimmer

ARG CNB_USER_ID=1002
ARG CNB_GROUP_ID=1000

COPY --from=distroless-src / /rootfs/
COPY --chmod=0755 trim-rootfs.sh /usr/local/bin/trim-rootfs
RUN /usr/local/bin/trim-rootfs

# Stage 2: Final minimal runtime — scratch + trimmed cc
FROM scratch

ARG CNB_USER_ID=1002
ARG CNB_GROUP_ID=1000
ARG CNB_STACK_ID="io.buildpacks.stacks.noble"

# Trimmed distroless/cc: glibc + libstdc++ + libgcc_s, no SSL, no CA bundle
COPY --from=cc-trimmer /rootfs/ /

LABEL io.buildpacks.stack.id="${CNB_STACK_ID}"
LABEL io.buildpacks.base.distro.name="debian"
LABEL io.buildpacks.base.distro.version="13"
LABEL maintainer="patbaumgartner"
LABEL org.opencontainers.image.source="https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny"
LABEL org.opencontainers.image.description="Run image for the Distroless Buildpack Builder Java Tiny (trimmed Google Distroless cc on Debian 13)"

USER ${CNB_USER_ID}:${CNB_GROUP_ID}
