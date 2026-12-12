# Sample: Java / GraalVM Native Image

A Spring Boot web app compiled with GraalVM Native Image.

## Endpoints

| Path | Description |
|------|-------------|
| `GET /` | Returns a greeting string |
| `GET /health` | Returns `OK` |

## Build with pack CLI

```bash
pack build my-native-app \
  --path . \
  --builder ghcr.io/patbaumgartner/distroless-buildpack-builder-java-tiny:latest
```

## Build with Maven

```bash
mvn -Pnative spring-boot:build-image -Dspring-boot.build-image.imageName=my-native-app
```

## Run

```bash
docker run --rm -p 8080:8080 my-native-app
curl http://localhost:8080/
```

## Build environment variables

Pack reads these settings from `project.toml`.

| Variable | Value | Purpose |
|----------|-------|---------|
| `BP_DIRECT_PROCESS` | `true` | Direct process launch (no shell) |
| `BP_NATIVE_IMAGE` | `true` | Compile a GraalVM Native Image binary |
| `BP_JVM_VERSION` | `25` | Target GraalVM version |
| `BP_MAVEN_BUILD_ARGUMENTS` | `-Pnative -Dmaven.test.skip=true package` | Maven args for native profile |

## Tests

```bash
mvn test
```

The MockMvc tests cover both endpoints.

Native compilation takes several minutes and needs several gigabytes of RAM. The pack build skips Maven tests, so run `mvn test` separately.

## Runtime Constraints

See [Runtime Compatibility](../../README.md#runtime-compatibility) for system TLS and native library requirements.
