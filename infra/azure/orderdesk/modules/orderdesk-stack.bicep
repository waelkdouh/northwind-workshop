// Order Desk stack: everything inside the environment resource group (source: ES-20 to ES-26, ADR-001..016, LLD section 8).
// Called by infra/azure/orderdesk/<env>/main.bicep. Resource-group scope (ADR-012 item 2).

import { buildNames, buildTags, regionCodes, privateDnsZones, secretNames } from 'naming.bicep'
import {
  environmentName
  euLocation
  networkSettings
  sizingSettings
  signInSettings
  exchangeSettings
  principalSettings
  deployIdentitySettings
  vpnSettings
  monitoringSettings
} from 'types.bicep'

param environment environmentName
param location euLocation
param owner string
param costCenter string
param network networkSettings
param sizing sizingSettings
param signIn signInSettings
param exchange exchangeSettings
param principals principalSettings
param deployIdentity deployIdentitySettings
param vpn vpnSettings
param monitoring monitoringSettings

var names = buildNames(environment, regionCodes[location])
var tags = buildTags(environment, owner, costCenter)

// ---- Monitoring first: every other resource sends diagnostics to this workspace (ES-26)
module monitoringStack 'monitoring.bicep' = {
  name: 'monitoring'
  params: {
    location: location
    tags: tags
    workspaceName: names.law
    appInsightsName: names.appi
    dailyCapGb: sizing.workspaceDailyCapGb
    retentionDays: sizing.workspaceRetentionDays
  }
}

module identities 'identities.bicep' = {
  name: 'identities'
  params: {
    location: location
    tags: tags
    webName: names.idWeb
    xchgName: names.idXchg
    deployName: names.idDeploy
    deployIssuer: deployIdentity.issuer
    deploySubject: deployIdentity.subject
  }
}

module networkStack 'network.bicep' = {
  name: 'network'
  params: {
    location: location
    tags: tags
    workspaceId: monitoringStack.outputs.workspaceId
    vnetName: names.vnet
    nsgWebName: names.nsgWeb
    nsgPeName: names.nsgPe
    snetWebName: names.snetWeb
    snetPeName: names.snetPe
    addressPrefix: network.addressPrefix
    antwerpSftpHostIp: network.antwerpSftpHostIp
    migrationHostPrefixes: network.migrationHostPrefixes
    dnsZoneNames: privateDnsZones
  }
}

module keyVault 'keyvault.bicep' = {
  name: 'keyvault'
  params: {
    name: names.kv
    location: location
    tags: tags
    softDeleteDays: sizing.keyVaultSoftDeleteDays
    purgeProtection: sizing.keyVaultPurgeProtection
    workspaceId: monitoringStack.outputs.workspaceId
    peName: names.pepKv
    peSubnetId: networkStack.outputs.peSubnetId
    dnsZoneId: networkStack.outputs.dnsZoneIds.vault
    webPrincipalId: identities.outputs.webPrincipalId
    xchgPrincipalId: identities.outputs.xchgPrincipalId
    breakGlassGroupObjectId: principals.breakGlassGroupObjectId
  }
}

module sql 'sql.bicep' = {
  name: 'sql'
  params: {
    serverName: names.sql
    databaseName: names.sqlDb
    location: location
    tags: tags
    adminGroupName: principals.sqlAdminGroupName
    adminGroupObjectId: principals.sqlAdminGroupObjectId
    sizing: sizing
    workspaceId: monitoringStack.outputs.workspaceId
    peName: names.pepSql
    peSubnetId: networkStack.outputs.peSubnetId
    dnsZoneId: networkStack.outputs.dnsZoneIds.sql
  }
}

var financeRoles = empty(principals.financeWriterObjectId)
  ? []
  : [
      {
        container: 'invoices'
        identityName: 'finance-writer'
        principalId: principals.financeWriterObjectId
        roleKey: 'storageBlobDataContributor'
      }
    ]

module storageApp 'storage.bicep' = {
  name: 'storage-app'
  params: {
    name: names.stApp
    location: location
    tags: tags
    skuName: sizing.storageSku
    workspaceId: monitoringStack.outputs.workspaceId
    peName: names.pepBlob
    peSubnetId: networkStack.outputs.peSubnetId
    dnsZoneId: networkStack.outputs.dnsZoneIds.blob
    containers: [
      'invoices'
      'exchange'
    ]
    exchangeLifecycle: true
    containerRoles: concat(
      [
        {
          container: 'invoices'
          identityName: names.idWeb
          principalId: identities.outputs.webPrincipalId
          principalType: 'ServicePrincipal'
          roleKey: 'storageBlobDataReader'
        }
        {
          container: 'exchange'
          identityName: names.idXchg
          principalId: identities.outputs.xchgPrincipalId
          principalType: 'ServicePrincipal'
          roleKey: 'storageBlobDataContributor'
        }
      ],
      financeRoles
    )
  }
}

module storageFn 'storage.bicep' = {
  name: 'storage-fnhost'
  params: {
    name: names.stFn
    location: location
    tags: tags
    skuName: 'Standard_LRS'
    workspaceId: monitoringStack.outputs.workspaceId
    peName: names.pepFnHost
    peSubnetId: networkStack.outputs.peSubnetId
    dnsZoneId: networkStack.outputs.dnsZoneIds.blob
    accountRoles: [
      {
        identityName: names.idXchg
        principalId: identities.outputs.xchgPrincipalId
        principalType: 'ServicePrincipal'
        roleKey: 'storageBlobDataOwner'
      }
    ]
  }
}

// ---- VPN: gateway is conditional; connections need a Key Vault that already holds the pre-shared keys
module vpnGateway 'vpn-gateway.bicep' = if (vpn.deployGateway) {
  name: 'vpn-gateway'
  params: {
    location: location
    tags: tags
    workspaceId: monitoringStack.outputs.workspaceId
    pipName: names.pipVgw
    vgwName: names.vgw
    lgwLyonName: names.lgwLyon
    lgwAntwerpName: names.lgwAntwerp
    vnetId: networkStack.outputs.vnetId
    lyonGatewayIp: network.lyonGatewayIp
    lyonPrefixes: network.lyonPrefixes
    antwerpGatewayIp: network.antwerpGatewayIp
    antwerpPrefixes: network.antwerpPrefixes
  }
}

var deployConnections = vpn.deployGateway && !empty(vpn.keyVaultResourceId)
var vaultIdParts = split(vpn.keyVaultResourceId, '/')

resource vpnVault 'Microsoft.KeyVault/vaults@2023-07-01' existing = if (deployConnections) {
  name: last(vaultIdParts)
  scope: resourceGroup(
    length(vaultIdParts) > 4 ? vaultIdParts[2] : subscription().subscriptionId,
    length(vaultIdParts) > 4 ? vaultIdParts[4] : resourceGroup().name
  )
}

module vpnConnections 'vpn-connections.bicep' = if (deployConnections) {
  name: 'vpn-connections'
  params: {
    location: location
    tags: tags
    workspaceId: monitoringStack.outputs.workspaceId
    gatewayId: vpn.deployGateway ? vpnGateway!.outputs.gatewayId : ''
    lgwLyonId: vpn.deployGateway ? vpnGateway!.outputs.lgwLyonId : ''
    lgwAntwerpId: vpn.deployGateway ? vpnGateway!.outputs.lgwAntwerpId : ''
    vcnLyonName: names.vcnLyon
    vcnAntwerpName: names.vcnAntwerp
    deployLyonConnection: vpn.deployLyonConnection
    lyonSharedKey: vpnVault!.getSecret(secretNames.vpnPskLyon)
    antwerpSharedKey: vpnVault!.getSecret(secretNames.vpnPskAntwerp)
  }
}

// ---- Hosting
module web 'web.bicep' = {
  name: 'web'
  params: {
    location: location
    tags: tags
    workspaceId: monitoringStack.outputs.workspaceId
    planName: names.asp
    planSkuName: sizing.webPlanSkuName
    webAppName: names.app
    funcAppName: names.func
    webSubnetId: networkStack.outputs.webSubnetId
    webIdentityResourceId: identities.outputs.webResourceId
    webIdentityClientId: identities.outputs.webClientId
    xchgIdentityResourceId: identities.outputs.xchgResourceId
    xchgIdentityClientId: identities.outputs.xchgClientId
    webRuntime: signIn.webRuntime
    appInsightsConnectionString: monitoringStack.outputs.appInsightsConnectionString
    sqlServerFqdn: sql.outputs.serverFqdn
    databaseName: names.sqlDb
    keyVaultName: names.kv
    appBlobEndpoint: storageApp.outputs.blobEndpoint
    fnHostStorageName: names.stFn
    tenantId: signIn.tenantId
    signInClientId: signIn.clientId
    sftpPrivateKeySecretName: secretNames.sftpPrivateKey
    antwerpSftpHostIp: network.antwerpSftpHostIp
    exchange: exchange
  }
  dependsOn: [
    storageFn
    keyVault
  ]
}

module alerts 'alerts.bicep' = {
  name: 'alerts'
  params: {
    location: location
    tags: tags
    names: names
    workspaceId: monitoringStack.outputs.workspaceId
    workspaceName: monitoringStack.outputs.workspaceName
    appInsightsId: monitoringStack.outputs.appInsightsId
    webAppName: names.app
    planName: names.asp
    sqlServerName: names.sql
    databaseName: names.sqlDb
    keyVaultName: names.kv
    funcAppName: names.func
    availabilityHost: empty(signIn.hostName) ? web.outputs.webDefaultHostName : signIn.hostName
    availabilityLocationIds: sizing.availabilityLocationIds
    availabilityFailedLocationCount: sizing.availabilityFailedLocationCount
    fullAlertSet: sizing.fullAlertSet
    exchangeEnabled: exchange.enabled
    deployVpnGateway: vpn.deployGateway
    dailyCapGb: sizing.workspaceDailyCapGb
    alertEmail: monitoring.alertEmail
    environmentName: environment
  }
}

module budget 'budget.bicep' = {
  name: 'budget'
  params: {
    name: names.bud
    amount: monitoring.budgetAmount
    startDate: monitoring.budgetStartDate
    contactEmail: monitoring.alertEmail
  }
}

module rbac 'rbac-rg.bicep' = {
  name: 'rbac-rg'
  params: {
    deployIdentityName: names.idDeploy
    deployPrincipalId: identities.outputs.deployPrincipalId
    operatorsGroupObjectId: principals.operatorsGroupObjectId
  }
}

output resourceGroupName string = resourceGroup().name
output names object = names
output tags object = tags
