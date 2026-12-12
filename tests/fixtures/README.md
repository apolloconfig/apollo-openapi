`consumer-read-403.json` contains the body produced by Apollo's
`GlobalDefaultExceptionHandler.accessDeny(null, new AccessDeniedException(...))`,
serialized with Gson on November 23, 2026. This is an exception-handler capture,
without an HTTP server or a production deployment. The timestamp is the actual
`LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)` output,
including fractional seconds and no timezone offset.

The handler was compiled from the local Apollo checkout and its response-building
code was checked against companion PR #5717 at commit
`0dae22cb197f784d6e94e746ad3801f65c90ca00`:
`apollo-common/src/main/java/com/ctrip/framework/apollo/common/controller/GlobalDefaultExceptionHandler.java`.

The Java regression tests deserialize this body into the `ExceptionResponse`
generated from this repository's specification. Run them after generation:

```sh
./generate.sh --verify
mvn -B -f tests/java/pom.xml test
```

The test build compiles only the generated error model and writes its artifacts
under the ignored `build/generated/` directory.
