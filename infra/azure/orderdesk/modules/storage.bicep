// R23 invoice and exchange storage, R24 function host storage, R26/R27 private endpoints
// (source: ADR-006, ADR-004, NFR-05, NFR-08, ES-25, US-AZ-035, US-AZ-041, LLD sections 8.2, 8.3, 11, 14).
// One module for both accounts; the caller passes containers, lifecycle and role assignments.
// Shared-key access is disabled and public network access is off: identities and private endpoints only.
// AVM: br/public:avm/res/storage/storage-account 0.33.3 (compiled and pinned 2026-12-01).

import { roleIds } from 'roles.bicep'

param name string
param location string
param tags object
param skuName string
param workspaceId string
param peName string
param peSubnetId string
param dnsZoneId string
@description('Container names to create.')
param containers array = []
@description('Lifecycle on container `exchange`: Cool after 90 days, delete after 7 years (DA-25).')
param exchangeLifecycle bool = false
@description('Role assignments at container scope: { container, identityName, principalId, principalType, roleKey }.')
param containerRoles array = []
@description('Role assignments at account scope: { identityName, principalId, principalType, roleKey }.')
param accountRoles array = []

var exchangeRules = exchangeLifecycle
  ? [
      {
        name: 'exchange-cool-then-delete'
        enabled: true
        type: 'Lifecycle'
        definition: {
          filters: {
            blobTypes: [
              'blockBlob'
            ]
            prefixMatch: [
              'exchange/'
            ]
          }
          actions: {
            baseBlob: {
              tierToCool: {
                daysAfterModificationGreaterThan: 90
              }
              delete: {
                daysAfterModificationGreaterThan: 2557
              }
            }
          }
        }
      }
    ]
  : []

module account 'br/public:avm/res/storage/storage-account:0.33.3' = {
  name: 'account'
  params: {
    name: name
    location: location
    tags: tags
    kind: 'StorageV2'
    skuName: skuName
    accessTier: 'Hot'
    allowSharedKeyAccess: false
    allowBlobPublicAccess: false
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    publicNetworkAccess: 'Disabled'
    defaultToOAuthAuthentication: true
    networkAcls: {
      defaultAction: 'Deny'
      bypass: 'None'
    }
    blobServices: {
      deleteRetentionPolicyEnabled: true
      deleteRetentionPolicyDays: 14
      containerDeleteRetentionPolicyEnabled: true
      containerDeleteRetentionPolicyDays: 14
      // Container-scope assignments (R16 reader on invoices, R17 contributor on exchange, finance writer on invoices).
      containers: [
        for c in containers: {
          name: c
          publicAccess: 'None'
          roleAssignments: map(filter(containerRoles, r => r.container == c), r => {
            principalId: r.principalId
            roleDefinitionIdOrName: roleIds[r.roleKey]
            principalType: r.?principalType
          })
        }
      ]
      diagnosticSettings: [
        {
          workspaceResourceId: workspaceId
          logCategoriesAndGroups: [
            { category: 'StorageRead' }
            { category: 'StorageWrite' }
            { category: 'StorageDelete' }
          ]
          metricCategories: [
            { category: 'AllMetrics' }
          ]
        }
      ]
    }
    managementPolicyRules: exchangeRules
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        metricCategories: [
          { category: 'Transaction' }
        ]
      }
    ]
    // Account-scope assignments (R17 owner on the function host account).
    roleAssignments: map(accountRoles, r => {
      principalId: r.principalId
      roleDefinitionIdOrName: roleIds[r.roleKey]
      principalType: r.?principalType
    })
    privateEndpoints: [
      {
        name: peName
        service: 'blob'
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
    account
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

output accountId string = account.outputs.resourceId
output blobEndpoint string = 'https://${name}.blob.${environment().suffixes.storage}'
