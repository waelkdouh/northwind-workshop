// R28 plan, R29 web app (+ authsettingsV2), R30 exchange function app (source: ADR-001, ADR-004, ADR-007, ADR-011, ADR-016,
// NFR-04, NFR-05, ES-21, ES-25, US-AZ-010, US-AZ-011, US-AZ-016, US-AZ-017, US-AZ-035 to US-AZ-039, LLD 8.2, 8.3, 10).
// AVM: web/serverfarm 0.7.1 and web/site 0.24.1 (compiled and pinned 2026-12-01).
// No secret is stored: connection strings use a managed identity and a client id; the SFTP key is a Key Vault reference.

param location string
param tags object
param workspaceId string
param planName string
param planSkuName string
param webAppName string
param funcAppName string
param webSubnetId string
param webIdentityResourceId string
param webIdentityClientId string
param xchgIdentityResourceId string
param xchgIdentityClientId string
param webRuntime string
param appInsightsConnectionString string
param sqlServerFqdn string
param databaseName string
param keyVaultName string
param appBlobEndpoint string
param fnHostStorageName string
param tenantId string
@description('Client id of the app registration (placeholder until a tenant administrator creates it, ASM-517).')
param signInClientId string
param sftpPrivateKeySecretName string
param antwerpSftpHostIp string
param exchange object

var sqlConnection = 'Server=tcp:${sqlServerFqdn},1433;Initial Catalog=${databaseName};Authentication=Active Directory Managed Identity;User Id=@@CLIENTID@@;Encrypt=True'
var timeZone = 'Romance Standard Time' // ADR-011

var publishingPolicies = [
  { name: 'ftp', allow: false }
  { name: 'scm', allow: false }
]

module plan 'br/public:avm/res/web/serverfarm:0.7.1' = {
  name: 'plan'
  params: {
    name: planName
    location: location
    tags: tags
    kind: 'app'
    skuName: planSkuName
    skuCapacity: 1
    reserved: false // Windows plan: the web app is ASP.NET MVC 5 (BLK-02)
    zoneRedundant: false // needs 2 instances; ADR-009
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        metricCategories: [
          { category: 'AllMetrics' }
        ]
      }
    ]
  }
}

module web 'br/public:avm/res/web/site:0.24.1' = {
  name: 'web'
  params: {
    kind: 'app'
    name: webAppName
    location: location
    tags: tags
    serverFarmResourceId: plan.outputs.resourceId
    httpsOnly: true
    clientAffinityEnabled: true
    virtualNetworkSubnetResourceId: webSubnetId
    keyVaultAccessIdentityResourceId: webIdentityResourceId
    managedIdentities: {
      userAssignedResourceIds: [
        webIdentityResourceId
      ]
    }
    siteConfig: {
      netFrameworkVersion: webRuntime == 'net10.0' ? 'v10.0' : 'v4.8'
      alwaysOn: true
      http20Enabled: true
      minTlsVersion: '1.2'
      scmMinTlsVersion: '1.2'
      ftpsState: 'Disabled'
      healthCheckPath: '/health'
      vnetRouteAllEnabled: false // private traffic only is routed through the VNet (LLD R29, DO-06)
    }
    configs: [
      {
        name: 'appsettings'
        properties: {
          AZURE_CLIENT_ID: webIdentityClientId
          OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID: webIdentityClientId
          WEBSITE_TIME_ZONE: timeZone
          APPLICATIONINSIGHTS_CONNECTION_STRING: appInsightsConnectionString
          Invoices__BlobEndpoint: appBlobEndpoint
          Invoices__Container: 'invoices'
          OrderHistoryMonths: '24'
          WEBSITE_RUN_FROM_PACKAGE: '1' // package orderdesk-web.zip is a stand-in (OPN-506)
        }
      }
      {
        name: 'connectionstrings'
        properties: {
          OrderDesk: {
            type: 'SQLAzure'
            value: replace(sqlConnection, '@@CLIENTID@@', webIdentityClientId)
          }
        }
      }
      {
        name: 'authsettingsV2'
        properties: {
          platform: {
            enabled: true
            runtimeVersion: '~1'
          }
          globalValidation: {
            requireAuthentication: true
            unauthenticatedClientAction: 'RedirectToLoginPage'
            redirectToProvider: 'azureactivedirectory'
            excludedPaths: [
              '/health'
            ]
          }
          identityProviders: {
            azureActiveDirectory: {
              enabled: true
              registration: {
                openIdIssuer: '${environment().authentication.loginEndpoint}${tenantId}/v2.0'
                clientId: signInClientId
                // Name of the app setting that holds the managed identity client id (federated credential, ADR-007).
                clientSecretSettingName: 'OVERRIDE_USE_MI_FIC_ASSERTION_CLIENTID'
              }
              validation: {
                allowedAudiences: [
                  'api://${signInClientId}'
                ]
              }
            }
          }
          login: {
            tokenStore: {
              enabled: true
            }
          }
        }
      }
    ]
    basicPublishingCredentialsPolicies: publishingPolicies
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        logCategoriesAndGroups: [
          { category: 'AppServiceHTTPLogs' }
          { category: 'AppServiceConsoleLogs' }
          { category: 'AppServiceAppLogs' }
          { category: 'AppServiceAuditLogs' }
          { category: 'AppServicePlatformLogs' }
          { category: 'AppServiceAuthenticationLogs' }
        ]
        metricCategories: [
          { category: 'AllMetrics' }
        ]
      }
    ]
  }
}

module func 'br/public:avm/res/web/site:0.24.1' = {
  name: 'func'
  params: {
    kind: 'functionapp'
    name: funcAppName
    location: location
    tags: tags
    serverFarmResourceId: plan.outputs.resourceId
    httpsOnly: true
    virtualNetworkSubnetResourceId: webSubnetId
    keyVaultAccessIdentityResourceId: xchgIdentityResourceId
    managedIdentities: {
      userAssignedResourceIds: [
        xchgIdentityResourceId
      ]
    }
    siteConfig: {
      netFrameworkVersion: 'v10.0' // isolated worker net10.0 (DA-30)
      alwaysOn: true
      minTlsVersion: '1.2'
      scmMinTlsVersion: '1.2'
      ftpsState: 'Disabled'
      vnetRouteAllEnabled: false
      // No inbound exposure of the main site: default deny, no allow rule (LLD R30).
      ipSecurityRestrictionsDefaultAction: 'Deny'
      scmIpSecurityRestrictionsUseMain: false
      scmIpSecurityRestrictionsDefaultAction: 'Allow'
    }
    configs: [
      {
        name: 'appsettings'
        properties: {
          FUNCTIONS_WORKER_RUNTIME: 'dotnet-isolated'
          FUNCTIONS_EXTENSION_VERSION: '~4'
          AzureWebJobsStorage__accountName: fnHostStorageName
          AzureWebJobsStorage__credential: 'managedidentity'
          AzureWebJobsStorage__clientId: xchgIdentityClientId
          AZURE_CLIENT_ID: xchgIdentityClientId
          WEBSITE_TIME_ZONE: timeZone
          APPLICATIONINSIGHTS_CONNECTION_STRING: appInsightsConnectionString
          Exchange__Enabled: string(exchange.enabled)
          Exchange__ExportSchedule: exchange.exportSchedule
          Exchange__ImportSchedule: exchange.importSchedule
          Exchange__ExportFileNamePattern: exchange.exportFileNamePattern
          Exchange__AuditMode: exchange.auditMode
          Exchange__Encoding: exchange.encoding
          Exchange__QuoteMode: exchange.quoteMode
          Exchange__SftpHost: antwerpSftpHostIp
          Exchange__SftpPort: exchange.sftpPort
          Exchange__SftpUser: exchange.sftpUser
          Exchange__SftpOutDir: exchange.sftpOutDir
          Exchange__SftpInDir: exchange.sftpInDir
          Exchange__SftpHostKeyFingerprint: exchange.sftpHostKeyFingerprint
          // A reference only; the value is read from Key Vault with the exchange identity (ADR-016).
          Exchange__SftpPrivateKey: '@Microsoft.KeyVault(VaultName=${keyVaultName};SecretName=${sftpPrivateKeySecretName})'
          Exchange__StagingBlobEndpoint: appBlobEndpoint
          Exchange__StagingContainer: 'exchange'
        }
      }
      {
        name: 'connectionstrings'
        properties: {
          OrderDesk: {
            type: 'SQLAzure'
            value: replace(sqlConnection, '@@CLIENTID@@', xchgIdentityClientId)
          }
        }
      }
    ]
    basicPublishingCredentialsPolicies: publishingPolicies
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        logCategoriesAndGroups: [
          { category: 'FunctionAppLogs' }
        ]
        metricCategories: [
          { category: 'AllMetrics' }
        ]
      }
    ]
  }
}

output planId string = plan.outputs.resourceId
output webAppId string = web.outputs.resourceId
output webDefaultHostName string = web.outputs.defaultHostname
output funcAppId string = func.outputs.resourceId
