// Naming and tags in one place (source: ES-23, ES-24, US-AZ-003, US-AZ-004, ADR-012, LLD section 2 and 8.1).
// Implemented as exported functions (not a deployed module) so that names are known at the start of a
// deployment and can be used in resource names such as role assignment guids.

@export()
@description('Region short codes. Every code is at most 3 characters so storage (24) and Key Vault (24) names fit.')
var regionCodes = {
  francecentral: 'frc'
  francesouth: 'frs'
  germanywestcentral: 'gwc'
  germanynorth: 'gn'
  northeurope: 'neu'
  westeurope: 'weu'
  swedencentral: 'sdc'
  polandcentral: 'plc'
  italynorth: 'itn'
  spaincentral: 'spc'
}

@export()
@description('Fixed private DNS zone names (LLD section 2).')
var privateDnsZones = {
  sql: 'privatelink${environment().suffixes.sqlServerHostname}'
  blob: 'privatelink.blob.${environment().suffixes.storage}'
  vault: 'privatelink.vaultcore.azure.net'
}

@export()
@description('Key Vault secret NAMES (not values, ADR-016).')
var secretNames = {
  sftpPrivateKey: 'sftp-antwerp-private-key'
  vpnPskLyon: 'vpn-psk-lyon'
  vpnPskAntwerp: 'vpn-psk-antwerp'
}

@export()
@description('Builds every resource name: <abbreviation>-nw-<workload>-<environment>-<region code> (ES-23).')
func buildNames(environment string, rc string) object => {
  rg: 'rg-nw-orderdesk-${environment}-${rc}'
  vnet: 'vnet-nw-orderdesk-${environment}-${rc}'
  nsgWeb: 'nsg-nw-orderdesk-web-${environment}-${rc}'
  nsgPe: 'nsg-nw-orderdesk-pe-${environment}-${rc}'
  snetWeb: 'snet-nw-orderdesk-web-${environment}-${rc}'
  snetPe: 'snet-nw-orderdesk-pe-${environment}-${rc}'
  snetGateway: 'GatewaySubnet'
  pipVgw: 'pip-nw-orderdesk-vgw-${environment}-${rc}'
  vgw: 'vgw-nw-orderdesk-${environment}-${rc}'
  lgwLyon: 'lgw-nw-orderdesk-lyon-${environment}-${rc}'
  lgwAntwerp: 'lgw-nw-orderdesk-antwerp-${environment}-${rc}'
  vcnLyon: 'vcn-nw-orderdesk-lyon-${environment}-${rc}'
  vcnAntwerp: 'vcn-nw-orderdesk-antwerp-${environment}-${rc}'
  law: 'log-nw-orderdesk-${environment}-${rc}'
  appi: 'appi-nw-orderdesk-${environment}-${rc}'
  idWeb: 'id-nw-orderdesk-web-${environment}-${rc}'
  idXchg: 'id-nw-orderdesk-xchg-${environment}-${rc}'
  idDeploy: 'id-nw-orderdesk-deploy-${environment}-${rc}'
  kv: 'kv-nw-orderdesk-${environment}-${rc}'
  pepKv: 'pep-nw-orderdesk-kv-${environment}-${rc}'
  sql: 'sql-nw-orderdesk-${environment}-${rc}'
  sqlDb: 'NorthwindOrders'
  stApp: 'stnworderdesk${environment}${rc}'
  stFn: 'stnwfnhost${environment}${rc}'
  pepSql: 'pep-nw-orderdesk-sql-${environment}-${rc}'
  pepBlob: 'pep-nw-orderdesk-blob-${environment}-${rc}'
  pepFnHost: 'pep-nw-orderdesk-fnhost-${environment}-${rc}'
  asp: 'asp-nw-orderdesk-${environment}-${rc}'
  app: 'app-nw-orderdesk-${environment}-${rc}'
  func: 'func-nw-orderdesk-xchg-${environment}-${rc}'
  avail: 'avail-nw-orderdesk-${environment}-${rc}'
  ag: 'ag-nw-orderdesk-${environment}-${rc}'
  apr: 'apr-nw-orderdesk-bizhours-${environment}-${rc}'
  bud: 'bud-nw-orderdesk-${environment}-${rc}'
  alertAvailability: 'alert-nw-orderdesk-availability-${environment}-${rc}'
  alertHttp5xx: 'alert-nw-orderdesk-http5xx-${environment}-${rc}'
  alertResponseTime: 'alert-nw-orderdesk-responsetime-${environment}-${rc}'
  alertPlanCpu: 'alert-nw-orderdesk-planCpu-${environment}-${rc}'
  alertPlanMemory: 'alert-nw-orderdesk-planMemory-${environment}-${rc}'
  alertSqlCpu: 'alert-nw-orderdesk-sqlCpu-${environment}-${rc}'
  alertSqlStorage: 'alert-nw-orderdesk-sqlStorage-${environment}-${rc}'
  alertSqlFailedConnections: 'alert-nw-orderdesk-sqlFailedConnections-${environment}-${rc}'
  alertVpnTunnel: 'alert-nw-orderdesk-vpnTunnel-${environment}-${rc}'
  alertExchangeFailed: 'alert-nw-orderdesk-exchangeFailed-${environment}-${rc}'
  alertExchangeHeartbeat: 'alert-nw-orderdesk-exchangeHeartbeat-${environment}-${rc}'
  alertExchangeRejected: 'alert-nw-orderdesk-exchangeRejected-${environment}-${rc}'
  alertKvFailures: 'alert-nw-orderdesk-kvFailures-${environment}-${rc}'
  alertLawCap: 'alert-nw-orderdesk-lawCap-${environment}-${rc}'
}

@export()
@description('The four mandatory tags (ES-24, US-AZ-004).')
func buildTags(environment string, owner string, costCenter string) object => {
  workload: 'orderdesk'
  environment: environment
  owner: owner
  costCenter: costCenter
}
