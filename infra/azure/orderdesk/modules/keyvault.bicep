// R19 Key Vault, R20 private endpoint, vault role assignments (source: ADR-016, NFR-05, ES-25, US-AZ-013, US-AZ-014, US-AZ-052).
// AVM: br/public:avm/res/key-vault/vault 0.15.0 (compiled and pinned 2026-12-01). Private endpoint, diagnostics and
// role assignments are declared through the module; the endpoint keeps its LLD name (R20).

import { roleIds } from 'roles.bicep'

param name string
param location string
param tags object
param softDeleteDays int
param purgeProtection bool
param workspaceId string
param peName string
param peSubnetId string
param dnsZoneId string
@description('Web identity (R16): Key Vault Secrets User.')
param webPrincipalId string
@description('Exchange identity (R17): Key Vault Secrets User.')
param xchgPrincipalId string
@description('Break-glass group object id: Key Vault Secrets Officer (ADR-016).')
param breakGlassGroupObjectId string

module vault 'br/public:avm/res/key-vault/vault:0.15.0' = {
  name: 'vault'
  params: {
    name: name
    location: location
    tags: tags
    sku: 'standard'
    enableRbacAuthorization: true
    enableSoftDelete: true
    softDeleteRetentionInDays: softDeleteDays
    // Purge protection can be switched on, never off again; AVM omits the property when false.
    enablePurgeProtection: purgeProtection
    // DA-29: lets a deployment read vpn-psk-* with getSecret while all other access stays private.
    enableVaultForTemplateDeployment: true
    publicNetworkAccess: 'Disabled'
    networkAcls: {
      defaultAction: 'Deny'
      bypass: 'AzureServices'
    }
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        logCategoriesAndGroups: [
          { category: 'AuditEvent' }
          { category: 'AzurePolicyEvaluationDetails' }
        ]
        metricCategories: [
          { category: 'AllMetrics' }
        ]
      }
    ]
    roleAssignments: [
      {
        principalId: webPrincipalId
        roleDefinitionIdOrName: roleIds.keyVaultSecretsUser
        principalType: 'ServicePrincipal'
      }
      {
        principalId: xchgPrincipalId
        roleDefinitionIdOrName: roleIds.keyVaultSecretsUser
        principalType: 'ServicePrincipal'
      }
      {
        principalId: breakGlassGroupObjectId
        roleDefinitionIdOrName: roleIds.keyVaultSecretsOfficer
        principalType: 'Group'
      }
    ]
    privateEndpoints: [
      {
        name: peName
        service: 'vault'
        subnetResourceId: peSubnetId
        tags: tags
        privateDnsZoneGroup: {
          privateDnsZoneGroupConfigs: [
            { privateDnsZoneResourceId: dnsZoneId }
          ]
        }
      }
    ]
  }
}

// ES-26: the private endpoint also sends its metrics to the workspace (the module does not expose this).
resource pe 'Microsoft.Network/privateEndpoints@2024-01-01' existing = {
  name: peName
}

resource peDiag 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'send-to-workspace'
  scope: pe
  dependsOn: [
    vault
  ]
  properties: {
    workspaceId: workspaceId
    metrics: [
      {
        category: 'AllMetrics'
        enabled: true
      }
    ]
  }
}

output vaultId string = vault.outputs.resourceId
