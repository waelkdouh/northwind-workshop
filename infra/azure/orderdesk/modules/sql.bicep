// R21 SQL logical server, R22 database NorthwindOrders, R25 private endpoint (source: ADR-002, ADR-010, NFR-05, NFR-06, NFR-08,
// ES-25, US-AZ-028, US-AZ-044, US-AZ-046, US-AZ-053, US-AZ-058, LLD sections 8.2, 8.3, 14).
// Entra-only authentication: there is no SQL administrator login or password anywhere in this template.
// Contained database users for the managed identities are created by a T-SQL step (LLD section 11), not here.
// AVM: br/public:avm/res/sql/server 0.23.2 (compiled and pinned 2026-12-01).

param serverName string
param databaseName string
param location string
param tags object
param tenantId string = tenant().tenantId
@description('Entra administrator group display name (DA-23).')
param adminGroupName string
@description('Entra administrator group object id (placeholder until DA-23 is confirmed).')
param adminGroupObjectId string
param sizing object
param workspaceId string
param peName string
param peSubnetId string
param dnsZoneId string

var gb = 1073741824

module server 'br/public:avm/res/sql/server:0.23.2' = {
  name: 'server'
  params: {
    name: serverName
    location: location
    tags: tags
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Disabled'
    // Entra-only: no administratorLogin and no administratorLoginPassword are passed.
    administrators: {
      administratorType: 'ActiveDirectory'
      principalType: 'Group'
      login: adminGroupName
      sid: adminGroupObjectId
      tenantId: tenantId
      azureADOnlyAuthentication: true
    }
    // Server auditing goes to the workspace through the master database diagnostic setting.
    auditSettings: {
      state: 'Enabled'
      isAzureMonitorTargetEnabled: true
    }
    masterDatabaseDiagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        logCategoriesAndGroups: [
          { category: 'SQLSecurityAuditEvents' }
        ]
      }
    ]
    databases: [
      {
        name: databaseName
        tags: tags
        sku: sizing.sqlServerless
          ? {
              name: 'GP_S_Gen5'
              tier: 'GeneralPurpose'
              family: 'Gen5'
              capacity: sizing.sqlMaxVCores
            }
          : {
              name: 'GP_Gen5'
              tier: 'GeneralPurpose'
              family: 'Gen5'
              capacity: sizing.sqlMaxVCores
            }
        availabilityZone: -1 // no zone preference (the platform places the replicas when zone-redundant)
        collation: 'French_CI_AS'
        maxSizeBytes: sizing.sqlMaxSizeGb * gb
        zoneRedundant: sizing.sqlZoneRedundant
        requestedBackupStorageRedundancy: sizing.sqlBackupRedundancy
        licenseType: 'LicenseIncluded' // Azure Hybrid Benefit is OPEN (DO-25).
        minCapacity: sizing.sqlServerless ? sizing.sqlMinVCores : null
        autoPauseDelay: sizing.sqlServerless ? sizing.sqlAutoPauseMinutes : null
        backupShortTermRetentionPolicy: {
          retentionDays: sizing.sqlPitrDays
          diffBackupIntervalInHours: 12
        }
        backupLongTermRetentionPolicy: sizing.sqlLongTermRetention
          ? {
              weeklyRetention: 'PT0S'
              monthlyRetention: 'P12M'
              yearlyRetention: 'P7Y'
              weekOfYear: 1
            }
          : null
        diagnosticSettings: [
          {
            workspaceResourceId: workspaceId
            logCategoriesAndGroups: [
              { category: 'Errors' }
              { category: 'Timeouts' }
              { category: 'Blocks' }
              { category: 'Deadlocks' }
              { category: 'SQLInsights' }
            ]
            metricCategories: [
              { category: 'Basic' }
              { category: 'InstanceAndAppAdvanced' }
              { category: 'WorkloadManagement' }
            ]
          }
        ]
      }
    ]
    privateEndpoints: [
      {
        name: peName
        service: 'sqlServer'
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
    server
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

output serverId string = server.outputs.resourceId
output databaseId string = resourceId('Microsoft.Sql/servers/databases', serverName, databaseName)
output serverFqdn string = server.outputs.fullyQualifiedDomainName
