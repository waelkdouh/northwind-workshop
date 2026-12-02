#!/usr/bin/env python3
"""Reproducible tag check for the Order Desk Bicep (ES-24, review finding F-23).

Usage (from infra/azure/orderdesk, needs `az bicep`; nothing is deployed):
    python3 tools/check-tags.py tst/main.bicep
    python3 tools/check-tags.py prd/main.bicep

It compiles the entry point to ARM JSON in memory (`az bicep build --stdout`), walks every resource including the
nested module templates, and reports four groups:
  tagged       the resource has a `tags` property
  no-tag-type  the resource type has no `tags` property in Azure (role assignments, diagnostic settings, child configs ...)
  conditional  the resource, or a nested deployment above it, has `condition` or `copy`; not evaluated here (for example
               optional children inside Azure Verified Modules that stay empty because their arrays are not set)
  VIOLATION    an unconditional resource of a taggable type without `tags` (exit code 1)
Resources that are `existing` references are ignored.
"""
import json
import subprocess
import sys
from collections import Counter

NO_TAG_TYPES = {
    "Microsoft.Authorization/roleAssignments",
    "Microsoft.Authorization/policyAssignments",
    "Microsoft.Consumption/budgets",
    "Microsoft.Insights/diagnosticSettings",
    "Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials",
    "Microsoft.Network/privateEndpoints/privateDnsZoneGroups",
    "Microsoft.Network/networkSecurityGroups/securityRules",
    "Microsoft.Sql/servers/auditingSettings",
    "Microsoft.Sql/servers/connectionPolicies",
    "Microsoft.Sql/servers/databases/backupShortTermRetentionPolicies",
    "Microsoft.Sql/servers/databases/backupLongTermRetentionPolicies",
    "Microsoft.Storage/storageAccounts/blobServices",
    "Microsoft.Storage/storageAccounts/blobServices/containers",
    "Microsoft.Storage/storageAccounts/managementPolicies",
    "Microsoft.Web/sites/config",
    "Microsoft.Web/sites/basicPublishingCredentialsPolicies",
    "Microsoft.Resources/deployments",
}


def entries(template, conditional=False):
    resources = template.get("resources", {})
    items = resources.values() if isinstance(resources, dict) else resources
    for r in items:
        if r.get("existing"):
            continue
        cond = conditional or "condition" in r or "copy" in r
        nested = r.get("properties", {}).get("template") if r["type"] == "Microsoft.Resources/deployments" else None
        if nested:
            yield from entries(nested, cond)
        else:
            yield r["type"], "tags" in r, cond


def main(path):
    out = subprocess.run(["az", "bicep", "build", "--file", path, "--stdout"], capture_output=True, text=True, check=True).stdout
    groups = {"tagged": Counter(), "no-tag-type": Counter(), "conditional": Counter(), "VIOLATION": Counter()}
    for rtype, tagged, cond in entries(json.loads(out)):
        if tagged:
            groups["tagged"][rtype] += 1
        elif rtype in NO_TAG_TYPES:
            groups["no-tag-type"][rtype] += 1
        elif cond:
            groups["conditional"][rtype] += 1
        else:
            groups["VIOLATION"][rtype] += 1
    total = sum(sum(c.values()) for c in groups.values())
    print(f"{path}: {total} resource entries in the expanded template")
    for name, counter in groups.items():
        print(f"  {name}: {sum(counter.values())}")
        for rtype, n in sorted(counter.items()):
            print(f"    {n:3d}  {rtype}")
    return 1 if groups["VIOLATION"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
