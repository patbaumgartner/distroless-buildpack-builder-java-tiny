# distroless-buildpack-builder-java-tiny

[![Build and Push](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/build-and-push.yml/badge.svg)](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/build-and-push.yml)
[![Integration Tests](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/test.yml/badge.svg)](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/test.yml)
[![Quality Gates](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/quality-gates.yml/badge.svg)](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/quality-gates.yml)
[![Security Scan](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/security-scan.yml/badge.svg)](https://github.com/patbaumgartner/distroless-buildpack-builder-java-tiny/actions/workflows/security-scan.yml)

Build Java application images with [Cloud Native Buildpacks](https://buildpacks.io). [Paketo
Buildpacks](https://paketo.io) compile the application on Ubuntu, and the resulting JVM or GraalVM
Native Image application runs on a trimmed [Google
Distroless](https://github.com/GoogleContainerTools/distroless) image.

| Component | Base image | Purpose |
|-----------|------------|---------|
| **Build stack** | `ubuntu:24.04` | Compiles the application |
| **Run stack** | Trimmed `gcr.io/distroless/cc-debian13:nonroot` | Runs the application as UID 1002 |
| **Builder** | CNB lifecycle + Paketo Java buildpacks | Detects and packages the application |

For other application runtimes, see the [general builder](https://github.com/patbaumgartner/distroless-buildpack-builder).

## Included Buildpacks

| Application | Buildpack |
|----------|-----------|
| Java / Spring Boot | `paketo-buildpacks/java` |
| Java Native Image (GraalVM) | `paketo-buildpacks/java-native-image` |

## Quick Start

Install [Docker](https://docs.docker.com/get-docker/) and the [pack CLI](https://buildpacks.io/docs/tools/pack/).

```bash
pack build my-app \
  --builder ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest \
  --path ./my-app
```

### Set as default builder

```bash
pack config default-builder ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest
pack build my-app
```

### Spring Boot with Maven

Set the builder in `pom.xml`.

```xml
<plugin>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-maven-plugin</artifactId>
  <configuration>
    <image>
      <builder>ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest</builder>
      <pullPolicy>IF_NOT_PRESENT</pullPolicy>
    </image>
  </configuration>
</plugin>
```

For a smaller JVM image, set `BP_JVM_JLINK_ENABLED` to `true` under `<image><env>` in the plugin configuration.

Build the image with Maven.

```bash
mvn spring-boot:build-image

# or override the builder without changing pom.xml:
mvn spring-boot:build-image \
  -Dspring-boot.build-image.builder=ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest
```

## Images

Pushes to `main` and the daily build publish `:latest` on GHCR. A version tag such as `v1.2.3`
publishes the builder and both stacks under that tag, then creates a GitHub Release. Pull requests
build and test locally on GitHub runners. Both stack images publish for Linux amd64 and arm64. The
builder publishes for both architectures. Application integration tests use Linux amd64.

| Image | GHCR path |
|-------|-----------|
| Builder | `ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny` |
| Build stack | `ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny/build` |
| Run stack | `ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny/run` |

CI attests both stack images and attaches their Syft SBOMs to the workflow run. See [SECURITY.md](SECURITY.md) for scan coverage and reporting.

## Building Locally

Install Docker with Buildx, pack, GNU Make, Python 3.11 or newer, and curl. Local stack images use the Docker host’s architecture.

```bash
make build    # Build both stacks and assemble the builder in local Docker
make test     # Run validator unit tests, image smoke tests, and sample builds
```

Use the same `REGISTRY` and `TAG` on both commands to try a separate set of images.

```bash
make build REGISTRY=java-tiny-dev TAG=local
make test REGISTRY=java-tiny-dev TAG=local
```

Run `make test-unit` for the validator tests without Docker.

Pack needs several gigabytes of temporary space to assemble the builder. If `/tmp` is small, set `TMPDIR` to a writable directory on a larger filesystem.

Maintainers can publish the multi-platform stacks with `make PUSH=1 build-stack` and the builder with `make push-builder`. Both commands need registry credentials. `PLATFORMS` defaults to `linux/amd64,linux/arm64` when pushing stacks.

## Sample Applications

All samples in `samples/` expose `/` and `/health` on port `8080`.

| Sample | Language |
|--------|----------|
| [`samples/java`](samples/java/README.md) | Java 25 / Spring Boot |
| [`samples/java-native-image`](samples/java-native-image/README.md) | Java 25 / GraalVM Native Image |

Build the JVM sample with the published builder.

```bash
pack build my-app \
  --path ./samples/java \
  --builder ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest
```

## CI

| Check | What it runs |
|-------|--------------|
| [Build and Push](.github/workflows/build-and-push.yml) | Builds both stacks for amd64 and arm64, then validates and publishes the builder for pushes and scheduled runs |
| [Integration Tests](.github/workflows/test.yml) | Checks stack images and builds both samples with pack. Also builds the Spring Boot sample with Maven |
| [Quality Gates](.github/workflows/quality-gates.yml) | Lints shell scripts, workflows, and Markdown. Runs language checks on the samples |
| [Security Scan](.github/workflows/security-scan.yml) | Reports Trivy and Hadolint findings in the GitHub Security tab |
| [OpenRewrite](.github/workflows/openrewrite.yml) | Checks the Java samples with the shared cleanup recipe and can open a pull request with the changes |
| [Benchmark](.github/workflows/benchmark.yml) | Checks build time, startup time, memory use, and run image size against [the budgets](benchmarks/budgets.json). Uploads JSON metrics for each run |

## Runtime Compatibility

The run image includes glibc, `libstdc++` and `libgcc_s`. It removes OpenSSL, the system CA bundle and `libgomp`, and retains only UTC from the system timezone database.
Code using Java's TLS stack can use the JDK trust store. Choose a different run image if your application loads system OpenSSL, needs the system CA bundle or relies on other removed libraries.

Use application logs for debugging. The run image has no shell for `docker exec`.

The run image now identifies itself as Debian 13 in its Buildpacks metadata. If
`pack rebase` reports a distribution mismatch for an older application image,
rebuild the application with the current builder.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for local checks and pull requests, [SUPPORT.md](SUPPORT.md) for help, and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community guidelines.

## License

[Apache 2.0](LICENSE).
