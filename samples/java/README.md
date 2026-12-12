# Sample: Java / Spring Boot (JVM)

A Spring Boot web app that runs on a JVM.

## Endpoints

| Path | Description |
|------|-------------|
| `GET /` | Returns a greeting string |
| `GET /health` | Returns `OK` |

## Build with pack CLI

```bash
pack build my-java-app \
  --path . \
  --builder ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest
```

## Build with Maven

```bash
mvn spring-boot:build-image -Dspring-boot.build-image.imageName=my-java-app
```

## Run

```bash
docker run --rm -p 8080:8080 my-java-app
curl http://localhost:8080/
```

## Build environment variables

Pack reads these settings from `project.toml`.

| Variable | Value | Purpose |
|----------|-------|---------|
| `BP_DIRECT_PROCESS` | `true` | Direct process launch (no shell) |
| `BP_JVM_VERSION` | `25` | Target JDK version |
| `BP_JVM_JLINK_ENABLED` | `true` | Generate a custom JRE with jlink |
| `BP_SPRING_CLOUD_BINDINGS_DISABLED` | `true` | Skip Spring Cloud Bindings for Spring Boot 4.2 |

## Tests

```bash
mvn test
```

The MockMvc tests cover both endpoints.

## Runtime Constraints

See [Runtime Compatibility](../../README.md#runtime-compatibility) for system TLS and native library requirements.
