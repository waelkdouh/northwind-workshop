// Shared types for the Order Desk stack (source: ES-20, ES-22, NFR-03, US-AZ-002, LLD sections 8 and 15).
// The EU-only region guard lives here, once: every `location` parameter uses `euLocation`.

@export()
@description('Allowed environments (ES-23).')
type environmentName = 'tst' | 'prd'

@export()
@description('European Union regions only (ES-20, NFR-03). Norway, Switzerland and the UK are not EU member states and are excluded.')
type euLocation =
  | 'francecentral'
  | 'francesouth'
  | 'germanywestcentral'
  | 'germanynorth'
  | 'northeurope'
  | 'westeurope'
  | 'swedencentral'
  | 'polandcentral'
  | 'italynorth'
  | 'spaincentral'

@export()
@description('Network settings. Ranges are placeholders (ASM-509, OPN-507, DO-01, DO-06).')
type networkSettings = {
  @description('Virtual network /16, for example 10.250.0.0/16. Subnets are derived with cidrSubnet (LLD section 4).')
  addressPrefix: string
  @description('Lyon on-premises prefixes (OPN-507).')
  lyonPrefixes: string[]
  @description('Antwerp prefixes (OPN-507, DO-06).')
  antwerpPrefixes: string[]
  @description('Public IP of the Lyon VPN device (placeholder).')
  lyonGatewayIp: string
  @description('Public IP of the Antwerp VPN device (placeholder).')
  antwerpGatewayIp: string
  @description('Antwerp SFTP host IP address, used by NSG rule 120 and Exchange__SftpHost (DO-01).')
  antwerpSftpHostIp: string
  @description('Lyon migration hosts as /32 prefixes. Non-empty only during copy windows (ADR-014).')
  migrationHostPrefixes: string[]
}

@export()
@description('Per-environment sizing (LLD section 8.2, section 15).')
type sizingSettings = {
  webPlanSkuName: 'B1' | 'P1v3'
  webPlanSkuTier: 'Basic' | 'PremiumV3'
  sqlServerless: bool
  @description('Provisioned vCores, or serverless maximum vCores.')
  sqlMaxVCores: int
  @description('Serverless minimum vCores as text (for example 0.5); ignored when not serverless.')
  sqlMinVCores: string
  @description('Serverless auto-pause delay in minutes; -1 disables.')
  sqlAutoPauseMinutes: int
  sqlMaxSizeGb: int
  sqlZoneRedundant: bool
  sqlBackupRedundancy: 'Local' | 'Zone' | 'Geo' | 'GeoZone'
  sqlPitrDays: int
  @description('Long-term retention: monthly 12 months, yearly 7 years (LLD section 14).')
  sqlLongTermRetention: bool
  storageSku: 'Standard_LRS' | 'Standard_ZRS'
  keyVaultSoftDeleteDays: int
  keyVaultPurgeProtection: bool
  @description('Log Analytics daily cap in GB as text (for example 0.5).')
  workspaceDailyCapGb: string
  workspaceRetentionDays: int
  availabilityLocationIds: string[]
  @description('Failed locations that raise the availability alert (LLD section 12).')
  availabilityFailedLocationCount: int
  @description('true = all alerts of LLD section 12; false = availability and exchange only (LLD section 15).')
  fullAlertSet: bool
}

@export()
@description('Sign-in and runtime settings for the web app (ASM-501, OPN-12, ADR-007). No client secret exists.')
type signInSettings = {
  tenantId: string
  @description('Client (application) id of the app registration, a placeholder until a tenant administrator creates it (ASM-517).')
  clientId: string
  webRuntime: 'netframework-4.8' | 'net10.0'
  @description('Optional public host name (OPN-501). Empty uses the default azurewebsites.net name.')
  hostName: string
}

@export()
@description('Exchange function settings (LLD sections 7 and 10). None of these is a secret.')
type exchangeSettings = {
  enabled: bool
  exportSchedule: string
  importSchedule: string
  exportFileNamePattern: string
  auditMode: 'fixed' | 'legacy'
  encoding: string
  quoteMode: string
  sftpPort: string
  sftpUser: string
  sftpOutDir: string
  sftpInDir: string
  sftpHostKeyFingerprint: string
}

@export()
@description('Entra groups and principals for role assignments (LLD section 11). Object ids are placeholders (DA-23, DO-07).')
type principalSettings = {
  sqlAdminGroupName: string
  sqlAdminGroupObjectId: string
  operatorsGroupObjectId: string
  breakGlassGroupObjectId: string
  @description('Finance writer principal for container invoices (OPEN DO-07). Empty skips the assignment.')
  financeWriterObjectId: string
}

@export()
@description('Federated credential of the deployment identity (ADR-015, DO-15).')
type deployIdentitySettings = {
  issuer: string
  subject: string
}

@export()
@description('VPN switches (ADR-003, ADR-016).')
type vpnSettings = {
  @description('Create the gateway, public IP and local network gateways (tst: false by default, DA-10).')
  deployGateway: bool
  @description('Resource id of the Key Vault that holds the pre-shared keys. Empty = no connection is deployed. The keys are read with getSecret at deployment time.')
  keyVaultResourceId: string
  deployLyonConnection: bool
}

@export()
@description('Alerting and budget settings (OPEN DO-18, DO-16).')
type monitoringSettings = {
  alertEmail: string
  @description('Monthly budget amount, a placeholder until the cost model D5 sets it (DO-16).')
  budgetAmount: int
  @description('First day of the budget month, yyyy-MM-01.')
  budgetStartDate: string
}
