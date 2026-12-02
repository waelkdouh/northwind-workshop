// R31 availability test, R32 action group, R33 alerts, R34 business-hours processing rule
// (source: NFR-01, NFR-02, ES-26, US-AZ-020, US-AZ-039, US-AZ-056, US-AZ-057, ASM-505, LLD sections 8.2 and 12).
// AVM (compiled and pinned 2026-12-01): insights/action-group 0.8.0, insights/webtest 0.3.2, insights/metric-alert 0.4.1,
// insights/scheduled-query-rule 0.6.1, alerts-management/action-rule 0.2.4.
// Thresholds are stand-ins (DA-31). Event names used by the exchange queries are ASSUMPTIONS to confirm with the .NET track.

param location string
param tags object
param names object
param workspaceId string
param workspaceName string
param appInsightsId string
param webAppName string
param planName string
param sqlServerName string
param databaseName string
param keyVaultName string
param funcAppName string
@description('Host used by the availability test: the custom host name (OPN-501) or the default azurewebsites.net name.')
param availabilityHost string
param availabilityLocationIds array
param availabilityFailedLocationCount int
@description('true = all alerts of LLD section 12; false = availability and exchange only (LLD section 15).')
param fullAlertSet bool
@description('Exchange timers are disabled in tst until a rehearsal; the exchange alerts follow that switch.')
param exchangeEnabled bool
param deployVpnGateway bool
param dailyCapGb string
param alertEmail string
param environmentName string

resource web 'Microsoft.Web/sites@2023-12-01' existing = {
  name: webAppName
}

resource plan 'Microsoft.Web/serverfarms@2023-12-01' existing = {
  name: planName
}

resource sqlServer 'Microsoft.Sql/servers@2023-08-01' existing = {
  name: sqlServerName
}

resource database 'Microsoft.Sql/servers/databases@2023-08-01' existing = {
  parent: sqlServer
  name: databaseName
}

resource vault 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: keyVaultName
}

module actionGroup 'br/public:avm/res/insights/action-group:0.8.0' = {
  name: 'ag'
  params: {
    name: names.ag
    location: 'global'
    tags: tags
    groupShortName: 'nwod-${environmentName}'
    enabled: true
    emailReceivers: [
      {
        name: 'team'
        emailAddress: alertEmail // OPEN DO-18: placeholder
        useCommonAlertSchema: true
      }
    ]
  }
}

var actionGroupId = actionGroup.outputs.resourceId

module availabilityTest 'br/public:avm/res/insights/webtest:0.3.2' = {
  name: 'webtest'
  params: {
    name: names.avail
    webTestName: names.avail
    syntheticMonitorId: names.avail
    location: location
    tags: tags
    appInsightResourceId: appInsightsId
    kind: 'standard'
    enabled: true
    frequency: 300
    timeout: 30
    retryEnabled: true
    locations: [for id in availabilityLocationIds: { Id: id }]
    request: {
      RequestUrl: 'https://${availabilityHost}/health'
      HttpVerb: 'GET'
      ParseDependentRequests: false
    }
    validationRules: {
      ExpectedHttpStatusCode: 200
      SSLCheck: true
      SSLCertRemainingLifetimeCheck: 7
    }
  }
}

module availabilityAlert 'br/public:avm/res/insights/metric-alert:0.4.1' = {
  name: 'alert-availability'
  params: {
    name: names.alertAvailability
    location: 'global'
    tags: union(tags, { 'hidden-link:${appInsightsId}': 'Resource' }, { 'hidden-link:${availabilityTest.outputs.resourceId}': 'Resource' })
    alertDescription: 'Availability test failed from the configured number of locations (NFR-01).'
    severity: 1
    enabled: true
    scopes: [
      availabilityTest.outputs.resourceId
      appInsightsId
    ]
    evaluationFrequency: 'PT1M'
    windowSize: 'PT5M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.WebtestLocationAvailabilityCriteria'
      webTestResourceId: availabilityTest.outputs.resourceId
      componentResourceId: appInsightsId
      failedLocationCount: availabilityFailedLocationCount
    }
    actions: [
      {
        actionGroupId: actionGroupId
      }
    ]
  }
}

// Metric alerts (LLD section 12). `suppress` marks the rules covered by the business-hours processing rule (R34).
var metricAlertDefs = filter(
  [
    {
      name: names.alertHttp5xx
      scope: web.id
      namespace: 'Microsoft.Web/sites'
      metric: 'Http5xx'
      aggregation: 'Total'
      threshold: 10
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 2
      suppress: true
      description: 'HTTP 5xx above 10 in 15 minutes (NFR-01).'
    }
    {
      name: names.alertResponseTime
      scope: web.id
      namespace: 'Microsoft.Web/sites'
      metric: 'HttpResponseTime'
      aggregation: 'Average'
      threshold: 2
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 3
      suppress: true
      description: 'Average response time above 2 seconds (NFR-02).'
    }
    {
      name: names.alertPlanCpu
      scope: plan.id
      namespace: 'Microsoft.Web/serverfarms'
      metric: 'CpuPercentage'
      aggregation: 'Average'
      threshold: 80
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 2
      suppress: true
      description: 'Plan CPU above 80 percent; the plan is shared with the exchange (ADR-004).'
    }
    {
      name: names.alertPlanMemory
      scope: plan.id
      namespace: 'Microsoft.Web/serverfarms'
      metric: 'MemoryPercentage'
      aggregation: 'Average'
      threshold: 85
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 2
      suppress: true
      description: 'Plan memory above 85 percent (ADR-001).'
    }
    {
      name: names.alertSqlCpu
      scope: database.id
      namespace: 'Microsoft.Sql/servers/databases'
      metric: 'cpu_percent'
      aggregation: 'Average'
      threshold: 80
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 2
      suppress: true
      description: 'Database CPU above 80 percent (NFR-02).'
    }
    {
      name: names.alertSqlStorage
      scope: database.id
      namespace: 'Microsoft.Sql/servers/databases'
      metric: 'storage_percent'
      aggregation: 'Maximum'
      threshold: 80
      window: 'PT30M'
      frequency: 'PT5M'
      severity: 3
      suppress: false
      description: 'Used space above 80 percent of the maximum size (RA-14).'
    }
    {
      name: names.alertSqlFailedConnections
      scope: database.id
      namespace: 'Microsoft.Sql/servers/databases'
      metric: 'connection_failed'
      aggregation: 'Total'
      threshold: 5
      window: 'PT15M'
      frequency: 'PT5M'
      severity: 2
      suppress: true
      description: 'More than 5 failed connections in 15 minutes (NFR-01).'
    }
  ],
  a => fullAlertSet
)

module metricAlerts 'br/public:avm/res/insights/metric-alert:0.4.1' = [
  for a in metricAlertDefs: {
    name: 'alert-${a.name}'
    params: {
      name: a.name
      location: 'global'
      tags: tags
      alertDescription: a.description
      severity: a.severity
      enabled: true
      scopes: [
        a.scope
      ]
      evaluationFrequency: a.frequency
      windowSize: a.window
      criteria: {
        'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
        allof: [
          {
            name: 'condition'
            metricNamespace: a.namespace
            metricName: a.metric
            operator: 'GreaterThan'
            threshold: a.threshold
            timeAggregation: a.aggregation
            criterionType: 'StaticThresholdCriterion'
          }
        ]
      }
      actions: [
        {
          actionGroupId: actionGroupId
        }
      ]
    }
  }
]

// Log alerts. Each query returns rows only when the condition is breached; the rule fires when the row count is above 0.
var kvId = vault.id

var logAlertDefs = filter(
  [
    {
      name: names.alertVpnTunnel
      scope: workspaceId
      severity: 1
      enabled: deployVpnGateway
      frequency: 'PT5M'
      window: 'PT5M'
      description: 'A VPN tunnel is down (C-03, US-AZ-048). Column names to confirm on the first gateway (DA-31).'
      query: 'AzureDiagnostics | where Category == "TunnelDiagnosticLog" | where status_s =~ "Disconnected"'
      always: false
    }
    {
      name: names.alertExchangeFailed
      scope: appInsightsId
      severity: 1
      enabled: exchangeEnabled
      frequency: 'PT5M'
      window: 'PT15M'
      description: 'A run of ExportOrders or ImportShipments failed (US-AZ-039).'
      query: 'requests | where cloud_RoleName =~ "${funcAppName}" | where operation_Name in ("ExportOrders", "ImportShipments") | where success == false'
      always: true
    }
    {
      name: names.alertExchangeHeartbeat
      scope: appInsightsId
      severity: 1
      enabled: exchangeEnabled
      frequency: 'PT15M'
      window: 'PT1H'
      description: 'No ExchangeExportSucceeded or ExchangeImportSucceeded event in 60 minutes (ASM-505, BR-04).'
      query: 'let exports = toscalar(customEvents | where name == "ExchangeExportSucceeded" | count); let imports = toscalar(customEvents | where name == "ExchangeImportSucceeded" | count); print exports, imports | where exports == 0 or imports == 0'
      always: true
    }
    {
      name: names.alertExchangeRejected
      scope: appInsightsId
      severity: 2
      enabled: exchangeEnabled
      frequency: 'PT5M'
      window: 'PT15M'
      description: 'An import file was rejected (BLK-21). Event name is an assumption.'
      query: 'customEvents | where name == "ExchangeFileRejected"'
      always: true
    }
    {
      name: names.alertKvFailures
      scope: workspaceId
      severity: 2
      enabled: true
      frequency: 'PT5M'
      window: 'PT15M'
      description: 'More than 5 failed Key Vault requests in 15 minutes (NFR-05).'
      query: 'AzureDiagnostics | where _ResourceId =~ "${kvId}" | where Category == "AuditEvent" | where httpStatusCode_d >= 400 | summarize failures = count() | where failures > 5'
      always: false
    }
    {
      name: names.alertLawCap
      scope: workspaceId
      severity: 3
      enabled: true
      frequency: 'PT1H'
      window: 'P1D'
      description: 'Workspace ingestion reached 80 percent of the daily cap (C-04).'
      query: 'Usage | where TimeGenerated > startofday(now()) | where IsBillable == true | summarize GB = sum(Quantity) / 1024.0 | where GB >= todouble(${dailyCapGb}) * 0.8'
      always: false
    }
  ],
  a => fullAlertSet || a.always
)

module logAlerts 'br/public:avm/res/insights/scheduled-query-rule:0.6.1' = [
  for a in logAlertDefs: {
    name: 'alert-${a.name}'
    params: {
      name: a.name
      location: location
      tags: tags
      kind: 'LogAlert'
      alertDisplayName: a.name
      alertDescription: a.description
      severity: a.severity
      enabled: a.enabled
      scopes: [
        a.scope
      ]
      evaluationFrequency: a.frequency
      windowSize: a.window
      autoMitigate: false
      criterias: {
        allOf: [
          {
            query: a.query
            timeAggregation: 'Count'
            operator: 'GreaterThan'
            threshold: 0
            failingPeriods: {
              numberOfEvaluationPeriods: 1
              minFailingPeriodsToAlert: 1
            }
          }
        ]
      }
      actions: {
        actionGroupResourceIds: [
          actionGroupId
        ]
      }
    }
  }
]

// R34: suppress the rules marked `suppress` outside Mon-Sat 06:00-20:00 (every day 20:00-06:00, all day Sunday).
var suppressedNames = concat(
  [names.alertAvailability],
  map(filter(metricAlertDefs, a => a.suppress), a => a.name)
)

module businessHours 'br/public:avm/res/alerts-management/action-rule:0.2.4' = {
  name: 'apr'
  params: {
    name: names.apr
    location: 'global'
    tags: tags
    scopes: [
      resourceGroup().id
    ]
    conditions: [
      {
        field: 'AlertRuleId'
        operator: 'Equals'
        values: map(suppressedNames, n => resourceId('Microsoft.Insights/metricAlerts', n))
      }
    ]
    schedule: {
      timeZone: 'Romance Standard Time'
      recurrences: [
        {
          recurrenceType: 'Daily'
          startTime: '20:00:00'
          endTime: '06:00:00'
        }
        {
          recurrenceType: 'Weekly'
          daysOfWeek: [
            'Sunday'
          ]
          startTime: '00:00:00'
          endTime: '23:59:59'
        }
      ]
    }
    actions: [
      {
        actionType: 'RemoveAllActionGroups'
      }
    ]
    enabled: true
    aprDescription: 'Suppress notifications outside Mon-Sat 06:00-20:00 CET (LLD section 12).'
  }
  dependsOn: [
    availabilityAlert
    metricAlerts
  ]
}

output actionGroupId string = actionGroupId
output workspaceNameOut string = workspaceName
