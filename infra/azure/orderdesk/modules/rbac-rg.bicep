// RG-level role assignments (source: ADR-015, ADR-007, ES-26, LLD section 11, rows R18 and operators group).
// Deployed at resource-group scope. The deployment identity gets Contributor plus Role Based Access Control Administrator,
// restricted by a condition to the roles this template assigns (ADR-015 item 2). No subscription-level role.

import { roleIds } from 'roles.bicep'

param deployIdentityName string
param deployPrincipalId string
param operatorsGroupObjectId string

// Roles that the Bicep itself assigns (the deploy identity may assign only these).
var assignableRoles = [
  roleIds.storageBlobDataReader
  roleIds.storageBlobDataContributor
  roleIds.storageBlobDataOwner
  roleIds.keyVaultSecretsUser
  roleIds.keyVaultSecretsOfficer
  roleIds.reader
  roleIds.monitoringReader
  roleIds.logAnalyticsReader
]
var roleList = join(assignableRoles, ', ')
var rbacCondition = '((!(ActionMatches{\'Microsoft.Authorization/roleAssignments/write\'})) OR (@Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${roleList}})) AND ((!(ActionMatches{\'Microsoft.Authorization/roleAssignments/delete\'})) OR (@Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${roleList}}))'

// Keep Contributor on the resource group (F-05 decision): a custom role cannot deny only the dangerous Key Vault property, because
// the pipeline must still be able to PUT the vault. The route "Contributor sets enableRbacAuthorization=false and adds access policies"
// is closed by the Key Vault RBAC policy assigned in <env>/resource-group.bicep (policy-guardrails.bicep, effect Deny); Contributor
// cannot write policy assignments, so the pipeline cannot remove it. Residual risk and a recommended deny assignment: change record, OPEN item.
resource deployContributor 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(resourceGroup().id, deployIdentityName, roleIds.contributor)
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleIds.contributor)
    principalId: deployPrincipalId
    principalType: 'ServicePrincipal'
  }
}

resource deployRbacAdmin 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(resourceGroup().id, deployIdentityName, roleIds.rbacAdministrator)
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleIds.rbacAdministrator)
    principalId: deployPrincipalId
    principalType: 'ServicePrincipal'
    condition: rbacCondition
    conditionVersion: '2.0'
  }
}

resource operatorRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for role in [roleIds.reader, roleIds.monitoringReader, roleIds.logAnalyticsReader]: {
    name: guid(resourceGroup().id, operatorsGroupObjectId, role)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', role)
      principalId: operatorsGroupObjectId
      principalType: 'Group'
    }
  }
]
