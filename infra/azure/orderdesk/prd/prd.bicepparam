using 'main.bicep'

// Order Desk prd parameters - BUILD-VALIDATED PREVIEW in azure-r1 (plan conflict 1). NON-SECRET values and clearly named
// placeholders only (NFR-05, ES-17). PLACEHOLDER = replace before any deployment (azure-r3).

param environment = 'prd'
param location = 'francecentral'

// OPN-502: owner and costCenter values are unknown (owners Ahmed Benali and Marc Dubois).
param owner = 'TBD-owner'
param costCenter = 'TBD-costCenter'

// ASM-509 address range; the other ranges are documentation addresses (RFC 5737) until OPN-507 / DO-01 / DO-06 are answered.
param network = {
  addressPrefix: '10.251.0.0/16'
  lyonPrefixes: ['192.0.2.0/24'] // PLACEHOLDER (OPN-507)
  antwerpPrefixes: ['203.0.113.0/24'] // PLACEHOLDER (OPN-507, DO-06)
  lyonGatewayIp: '198.51.100.10' // PLACEHOLDER
  antwerpGatewayIp: '198.51.100.20' // PLACEHOLDER
  antwerpSftpHostIp: '' // OPEN DO-01: empty = NSG rule 120 not generated and Exchange__SftpHost empty (F-27); set the real /32 host before the exchange is enabled
  migrationHostPrefixes: [] // none by default; add the /32 hosts only for a copy window (ADR-014)
}

// LLD section 8.2 / 14 / 15, column prd.
param sizing = {
  webPlanSkuName: 'P1v3'
  webPlanSkuTier: 'PremiumV3'
  sqlServerless: false
  sqlMaxVCores: 2
  sqlMinVCores: '0.5' // ignored when not serverless
  sqlAutoPauseMinutes: -1 // ignored when not serverless
  sqlMaxSizeGb: 100
  sqlZoneRedundant: true
  sqlBackupRedundancy: 'GeoZone' // fallback Geo if GeoZone is not offered (DA-06)
  sqlPitrDays: 35
  sqlLongTermRetention: true
  storageSku: 'Standard_ZRS'
  keyVaultSoftDeleteDays: 90
  keyVaultPurgeProtection: true
  workspaceDailyCapGb: '2'
  workspaceRetentionDays: 30
  availabilityLocationIds: ['emea-fr-pra-edge', 'emea-nl-ams-azr', 'emea-gb-db3-azr'] // France Central, West Europe, North Europe
  availabilityFailedLocationCount: 2
  fullAlertSet: true
}

// No client secret: the app registration trusts the web identity as a federated credential (ADR-007).
param signIn = {
  tenantId: '00000000-0000-0000-0000-000000000000' // PLACEHOLDER (OPN-12, DO-11)
  clientId: '00000000-0000-0000-0000-000000000000' // PLACEHOLDER (ASM-517)
  webRuntime: 'netframework-4.8' // ASM-501 / OPN-02 stand-in
  hostName: '' // OPEN OPN-501: empty = default azurewebsites.net name
}

// Cut-over parity mode; enabled by a parameter change at 11:30 on cut-over Sunday (LLD section 7, ADR-014).
param exchange = {
  enabled: false
  exportSchedule: '0 0 2 * * *'
  importSchedule: '0 30 2 * * *'
  exportFileNamePattern: 'orders_{yyyyMMdd}.csv'
  auditMode: 'fixed'
  encoding: 'TBD-RO-03'
  quoteMode: 'TBD-RO-03'
  sftpPort: '22'
  sftpUser: 'TBD-DO-01'
  sftpOutDir: 'TBD-DO-01'
  sftpInDir: 'TBD-DO-01'
  sftpHostKeyFingerprint: 'TBD-DO-01'
}

// Object ids are PLACEHOLDERS (DA-23); financeWriterObjectId is empty because the principal is OPEN (DO-07).
param principals = {
  sqlAdminGroupName: 'sg-nw-orderdesk-sql-admins'
  sqlAdminGroupObjectId: '00000000-0000-0000-0000-000000000000'
  operatorsGroupObjectId: '00000000-0000-0000-0000-000000000000'
  breakGlassGroupObjectId: '00000000-0000-0000-0000-000000000000'
  financeWriterObjectId: ''
}

// Stand-in for GitHub Actions (ADR-015, DO-15).
param deployIdentity = {
  issuer: 'https://token.actions.githubusercontent.com'
  subject: 'repo:TBD-org/TBD-repo:environment:prd'
}

// Gateway always on in prd (BUD-01). Connections stay off until the pre-shared keys are in Key Vault:
// set keyVaultResourceId to that vault's resource id, never a key value (ADR-016).
param vpn = {
  deployGateway: true
  keyVaultResourceId: ''
  deployLyonConnection: true
}

param monitoring = {
  alertEmail: 'tbd-team-alerts@example.invalid' // PLACEHOLDER (OPEN DO-18)
  budgetAmount: 1200 // PLACEHOLDER until the cost model sets it (DO-16)
  budgetStartDate: '2026-12-01'
}
