// R14 Log Analytics workspace and R15 Application Insights (source: ES-26, US-AZ-018, US-AZ-019, LLD 8.2).
// AVM: operational-insights/workspace 0.16.2 and insights/component 0.8.0 (compiled and pinned 2026-12-01).

param location string
param tags object
param workspaceName string
param appInsightsName string
@description('Daily cap in GB as text, for example 0.5 (LLD R14).')
param dailyCapGb string
param retentionDays int

module lawModule 'br/public:avm/res/operational-insights/workspace:0.16.2' = {
  name: 'law'
  params: {
    name: workspaceName
    location: location
    tags: tags
    skuName: 'PerGB2018'
    dataRetention: retentionDays
    dailyQuotaGb: dailyCapGb
  }
}

resource law 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
  name: workspaceName
}

// The workspace sends its own audit logs and metrics to itself (ES-26).
resource lawDiag 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'send-to-${workspaceName}'
  scope: law
  properties: {
    workspaceId: lawModule.outputs.resourceId
    logs: [
      {
        categoryGroup: 'allLogs'
        enabled: true
      }
    ]
    metrics: [
      {
        category: 'AllMetrics'
        enabled: true
      }
    ]
  }
}

module appi 'br/public:avm/res/insights/component:0.8.0' = {
  name: 'appi'
  params: {
    name: appInsightsName
    location: location
    tags: tags
    kind: 'web'
    applicationType: 'web'
    flowType: 'Bluefield'
    ingestionMode: 'LogAnalytics'
    workspaceResourceId: lawModule.outputs.resourceId
  }
}

output workspaceId string = lawModule.outputs.resourceId
output workspaceName string = workspaceName
output appInsightsId string = appi.outputs.resourceId
@description('Application Insights connection string. It holds an instrumentation key, not a secret (DA-13).')
output appInsightsConnectionString string = appi.outputs.connectionString
