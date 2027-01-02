import unittest
from pathlib import Path

import yaml


CONSUMER_ENVS = "configView.memberOnly.consumer.envs"
PORTAL_ENVS = "configView.memberOnly.envs"
ERROR_SCHEMA = "#/components/schemas/ExceptionResponse"

SINGLE_READS = (
    "getItem", "getItemByEncodedKey", "findItemsByNamespace", "findBranchItems",
    "compareItems", "findNamespace", "findPublicNamespaceForAssociatedNamespace",
    "getNamespaceLock", "findNamespaceUsage", "findBranch", "getBranchGrayRules",
)
COLLECTION_READS = ("findNamespaces", "getPublicAppNamespaceInstances")
RELEASE_READS = (
    "loadLatestActiveRelease", "getReleaseById", "findActiveReleases", "compareRelease",
    "getInstanceCountByNamespace", "getByRelease", "getByNamespace", "getByReleasesAndNamespaceNotIn",
)


class ConsumerConfigViewContractTest(unittest.TestCase):

  @classmethod
  def setUpClass(cls):
    repo_root = Path(__file__).resolve().parents[1]
    cls.spec = yaml.safe_load((repo_root / "apollo-openapi.yaml").read_text(encoding="utf-8"))
    cls.operations = {
        operation["operationId"]: operation
        for path in cls.spec["paths"].values()
        for method, operation in path.items()
        if method in ("get", "post", "put", "delete")
    }

  def test_upgrade_policy_uses_independent_empty_by_default_consumer_setting(self):
    overview = self.spec["info"]["description"]
    for setting in (CONSUMER_ENVS, PORTAL_ENVS):
      self.assertIn(setting, overview)
    self.assertIn("默认为空", overview)
    self.assertIn("defaults to empty", overview)
    self.assertIn("preserves existing Consumer reads after upgrade", overview)
    self.assertNotIn("不提供独立兼容开关", overview)

    for operation_id in SINGLE_READS + COLLECTION_READS:
      with self.subTest(operation=operation_id):
        description = self.operations[operation_id]["description"]
        self.assertIn(CONSUMER_ENVS, description)
        self.assertIn("默认为空", description)
        self.assertIn("仅配置 " + PORTAL_ENVS + " 不会启用", description)

  def test_denied_single_reads_use_structured_403_while_collections_filter(self):
    for operation_id in SINGLE_READS:
      with self.subTest(operation=operation_id):
        operation = self.operations[operation_id]
        self.assertIn("HTTP 403", operation["description"])
        self.assertEqual(
            ERROR_SCHEMA,
            operation["responses"]["403"]["content"]["application/json"]["schema"]["$ref"],
        )
    for operation_id in COLLECTION_READS:
      with self.subTest(operation=operation_id):
        operation = self.operations[operation_id]
        self.assertIn("过滤", operation["description"])
        self.assertIn("公共 Namespace", operation["description"])
        self.assertNotIn("403", operation["responses"])

  def test_release_and_instance_permissions_apply_even_when_viewing_is_disabled(self):
    for operation_id in RELEASE_READS:
      with self.subTest(operation=operation_id):
        operation = self.operations[operation_id]
        description = operation["description"]
        self.assertIn("发布权限", description)
        self.assertIn("环境列表为空、环境未启用或 Namespace 为公共时仍适用", description)
        self.assertEqual(
            ERROR_SCHEMA,
            operation["responses"]["403"]["content"]["application/json"]["schema"]["$ref"],
        )

  def test_diff_checks_both_sides_and_usage_instances_paginate_readable_entries(self):
    self.assertIn("源 Namespace 和所有比较目标 Namespace", self.operations["compareItems"]["description"])
    self.assertIn("先过滤", self.operations["getPublicAppNamespaceInstances"]["description"])
    self.assertIn("可读结果分页", self.operations["getPublicAppNamespaceInstances"]["description"])
    self.assertIn("未受限制的 Consumer 请求直接使用所请求的页",
                  self.operations["getPublicAppNamespaceInstances"]["description"])
    for operation_id in ("findBranch", "findBranchItems"):
      with self.subTest(operation=operation_id):
        self.assertIn("父 Namespace", self.operations[operation_id]["description"])
        self.assertIn("父 Cluster", self.operations[operation_id]["description"])

  def test_app_namespace_usage_documents_consumer_result_filtering(self):
    description = self.operations["findAppNamespaceUsage"]["description"]
    self.assertIn(CONSUMER_ENVS, description)
    self.assertIn("Consumer Token", description)
    self.assertIn("过滤", description)
    self.assertIn("私有 Namespace", description)

  def test_public_namespace_instances_documents_user_token_scope(self):
    description = self.operations["getPublicAppNamespaceInstances"]["description"]
    self.assertIn("User Token", description)
    self.assertIn("scope", description)

  def test_retryable_503_response_has_no_body_contract(self):
    response = self.operations["getPublicAppNamespaceInstances"]["responses"]["503"]
    self.assertIn("重试", response["description"])
    self.assertNotIn("content", response)

  def test_branch_items_distinguish_missing_branch_from_parent_mismatch(self):
    responses = self.operations["findBranchItems"]["responses"]
    for status, meaning in (("400", "不匹配"), ("404", "不存在分支")):
      with self.subTest(status=status):
        response = responses[status]
        self.assertIn(meaning, response["description"])
        self.assertEqual(ERROR_SCHEMA, response["content"]["application/json"]["schema"]["$ref"])

  def test_active_releases_description_includes_get_path(self):
    path = "/openapi/v1/envs/{env}/apps/{appId}/clusters/{clusterName}/namespaces/{namespaceName}/releases/active"
    description = self.spec["paths"][path]["get"]["description"]
    self.assertIn(f"GET {path}", " ".join(description.split()))
    self.assertNotIn(">-", description)


if __name__ == "__main__":
  unittest.main()
