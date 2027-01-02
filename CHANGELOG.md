# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- [Document opt-in Consumer configuration viewing through `configView.memberOnly.consumer.envs` (empty by default), denied-read HTTP 403 responses, and Namespace list filtering. Configuring only `configView.memberOnly.envs` preserves existing Consumer reads after upgrade; existing release and instance permissions still apply](https://github.com/apolloconfig/apollo-openapi/pull/44).
- Document Consumer result filtering for `findAppNamespaceUsage` and that User Token scopes always apply to public Namespace instance queries. Document branch item authorization and retryable HTTP 503 during cursor pagination ([#46](https://github.com/apolloconfig/apollo-openapi/pull/46)).

### Fixed

- Keep `ExceptionResponse.timestamp` as a string matching Portal's local timestamp without a timezone offset, so generated clients can decode authorization failures.

## [0.3.14] - 2026-11-16

### Added

- Add `getConsumerRoles` and `revokeConsumerRoles` for Portal super administrators to view and revoke a consumer's App and Namespace role bindings by consumer ID. Revocation affects only the selected consumer's binding and matches the requested namespace and environment. ([#42](https://github.com/apolloconfig/apollo-openapi/pull/42))

## [0.3.13] - 2026-11-07

### Added

- Add `checkAppNamespaceDeletion` (`GET /openapi/v1/apps/{appId}/appnamespaces/{namespaceName}/deletion-check`), which reports whether the app namespace exists in the Portal and its status in every environment (`REMAINING`, `ABSENT`, `UNREACHABLE`, or `SKIPPED` when the health check marks the environment down) without changing anything.
- Add the `recovery` query parameter of `deleteAppNamespace`. With `recovery=true` the request only cleans up what remains in the environments of an app namespace that is no longer in the Portal, and it is rejected when the Portal has the app namespace, for example after it was recreated under the same name.

### Changed

- Document the `400` and `500` responses of `deleteAppNamespace` (`DELETE /openapi/v1/apps/{appId}/appnamespaces/{namespaceName}`). A `500` reports a deletion or cleanup that did not complete in every environment, after which some changes may already have taken effect, and names the environments where it was deleted, failed or skipped.

## [0.3.12] - 2026-09-20

### Fixed

- Make `operator` optional for encoded-key item deletion so user tokens can use the token owner, matching ordinary-key deletion. Consumer tokens still require an explicit operator.

## [0.3.11] - 2026-08-28

### Added

- Add `batchCreateItems` (`POST .../items/batch-create`), `batchUpdateItems` (`PUT .../items/batch-update`), and `batchDeleteItems` (`POST .../items/batch-delete`) APIs for submitting a list of namespace items to create, update, or delete in one call.

## [0.3.9] - 2026-06-10

### Added

- Add User Token OpenAPI contracts for current token capability lookup and scoped app/config operations.
- Add Consumer Token support notes to user management contracts, including `ManageUsers`-guarded user lookup and mutation operations.
- Add a generation workflow test to ensure generated source trees remain untracked.

### Changed

- Rename Portal user management contracts from `Portal User Management` to `User Management`.
- Refocus the repository on the OpenAPI spec contract and stop tracking generated Java, Python, TypeScript, Rust, and Spring Boot source trees.
- Change `generate.sh` to produce temporary Apollo Portal Spring interface smoke output under `build/generated/portal` for local and CI verification.

### Fixed

- Revert Portal Management consumer endpoint schemas to object-based Portal UI contracts.

## [0.3.5] - 2026-05-31

### Added

- Add optional audit display-name fields to BaseDTO-compatible OpenAPI schemas.

## [0.3.4] - 2026-05-24

### Added

- Add Portal user-session OpenAPI contracts for user management and remaining Portal UI management APIs.

## [0.3.3] - 2026-05-24

### Added

- Add optional `operator` query parameters to AccessKey activation and deactivation APIs.

## [0.3.2] - 2026-05-24

### Fixed

- Mark `GET /openapi/v1/envs/{env}/releases/{releaseId}` `releaseId` as `int64` to match Apollo release identifiers.

## [0.3.1] - 2026-05-24

### Added

- Add the optional `toReleaseId` query parameter to the release rollback API for rollback-to-release support.
- Make branch delete and branch rule update `operator` query parameters optional for Portal user-session compatibility.
- Preserve Java client and Spring server compatibility overloads from versions before 0.3.1.

## [0.3.0] - 2026-05-16

### Changed

- Align `POST /openapi/v1/apps` success response with the legacy Java client's void `createApp` contract.
- Bump generated package metadata and OpenAPI document version from `0.2.0` to `0.3.0`.

## [0.2.0] - 2026-05-10

### Added

- Add AccessKey management APIs for listing, creating, deleting, enabling, and disabling AccessKeys.
- Add permission management APIs for app, namespace, environment namespace, cluster namespace, root permission, AppMaster, and create-application roles.
- Add AppNamespace management grouping and usage lookup APIs.
- Add Namespace Lock management grouping.
- Add missing environment and missing namespace discovery/creation APIs.
- Add namespace creation, deletion, usage, and associated public namespace lookup APIs.
- Add instance lookup APIs by namespace, by release, and by namespace excluding releases.
- Add item text batch update, diff, revocation, synchronization, and validation APIs.
- Add release comparison API.
- Add generated Java, Python, TypeScript, Rust, and Spring Boot 2 artifacts for the expanded OpenAPI spec.

### Changed

- Bump package generation metadata from `0.0.1` to `0.2.0`.
- Change the OpenAPI document version from `1.0.0` to `0.2.0`.
- Remove generated OpenAPI document version comments to reduce churn on future version-only releases.
- Use a Python generator template override to fix an upstream generated-code typo at the source.
- Move AppNamespace operations from `Namespace Management` to `AppNamespace Management`.
- Move namespace lock lookup from `Namespace Management` to `Namespace Lock Management`.
- Move branch merge grouping from `Release Management` to `Namespace Branch Management`.
- Rename several operation IDs to match the generated API groups, including `createNamespace` to `createAppNamespace`, `loadNamespace` to `findNamespace`, and `getBranchItems` to `findBranchItems`.
- Make several `operator` query parameters optional and add optional `operator` parameters to additional mutation APIs.
- Add optional `extendInfo` query parameters to namespace and app namespace lookup APIs.
- Add fields to existing schemas, including `OpenAppDTO.ownerDisplayName`, `OpenItemDTO.extendInfo`, `OpenNamespaceDTO.extendInfo`, and `OpenNamespaceLockDTO.isEmergencyPublishAllowed`.
- Expand `ExceptionResponse` into a structured error model with `status`, `message`, `timestamp`, and `exception`.

### Removed

- Remove old generic wrapper schemas: `MultiResponseEntity`, `RichResponseEntity`, and `SuccessEmptyResponse`.
- Remove or replace generated model names including `KVEntity`, `OpenReleaseBO`, `OpenItemDiffs`, `OpenItemChangeSets`, `OpenNamespaceSyncModel`, `OpenPageDTOOpenInstanceDTO`, and `OpenPageDTOOpenItemDTO`.
- Remove unused `OpenCreateItemDTO` schema from the generated SDK surface.

### Breaking Changes

- Rename `/openapi/v1/apps/{appId}/miss_envs` to `/openapi/v1/apps/{appId}/miss-envs`.
- Replace `/openapi/v1/apps/{appId}/envs/{env}/clusters/{clusterName}/namespaces/integrity-check` with missing namespace lookup and creation APIs.
- Replace namespace public association and link endpoints with the current associated public namespace and namespace usage APIs.
- Replace `PATCH /openapi/v1/envs/{env}/apps/{appId}/clusters/{clusterName}/namespaces/{namespaceName}/branches/{branchName}` with `POST` on the same path for branch merge.
- Rename item helper endpoints from `batchUpdate`, `compare`, `revert`, `sync`, and `validate` to the current `items`, `diff`, `revocation`, `synchronize`, and `validation` paths.
- Replace release instance lookup endpoints with `/openapi/v1/envs/{env}/instances/by-release` and `/openapi/v1/envs/{env}/instances/by-namespace-and-releases-not-in`.
