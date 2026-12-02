// R05 public IP, R06 VPN gateway, R07/R08 local network gateways (source: ADR-003, C-03, US-AZ-008, US-AZ-009, US-AZ-047, LLD 8.2, 8.3).
// AVM: network/virtual-network-gateway 0.12.0 (creates R05 itself, named by primaryPublicIPName) and
// network/local-network-gateway 0.4.0 (compiled and pinned 2026-12-01).
// The gateway is route-based, VpnGw1AZ, Generation1, active-passive, BGP off (static routes).
// Deployed only when the caller sets deployGateway (tst: on demand, DA-10). Connections are a separate module.

param location string
param tags object
param workspaceId string
param pipName string
param vgwName string
param lgwLyonName string
param lgwAntwerpName string
@description('Virtual network that holds GatewaySubnet.')
param vnetId string
param lyonGatewayIp string
param lyonPrefixes array
param antwerpGatewayIp string
param antwerpPrefixes array

var allLogsAndMetrics = [
  {
    workspaceResourceId: workspaceId
    logCategoriesAndGroups: [
      { categoryGroup: 'allLogs' }
    ]
    metricCategories: [
      { category: 'AllMetrics' }
    ]
  }
]

module vgw 'br/public:avm/res/network/virtual-network-gateway:0.12.0' = {
  name: 'vgw'
  params: {
    name: vgwName
    location: location
    tags: tags
    gatewayType: 'Vpn'
    vpnType: 'RouteBased'
    vpnGatewayGeneration: 'Generation1'
    skuName: 'VpnGw1AZ'
    clusterSettings: {
      clusterMode: 'activePassiveNoBgp'
    }
    virtualNetworkResourceId: vnetId
    primaryPublicIPName: pipName
    publicIpAvailabilityZones: [
      1
      2
      3
    ]
    // R06 categories listed in LLD 8.3; R05 sends all logs and metrics.
    diagnosticSettings: [
      {
        workspaceResourceId: workspaceId
        logCategoriesAndGroups: [
          { category: 'GatewayDiagnosticLog' }
          { category: 'TunnelDiagnosticLog' }
          { category: 'RouteDiagnosticLog' }
          { category: 'IKEDiagnosticLog' }
        ]
        metricCategories: [
          { category: 'AllMetrics' }
        ]
      }
    ]
    publicIpDiagnosticSettings: allLogsAndMetrics
  }
}

module lgwLyon 'br/public:avm/res/network/local-network-gateway:0.4.0' = {
  name: 'lgw-lyon'
  params: {
    name: lgwLyonName
    location: location
    tags: tags
    localGatewayPublicIpAddress: lyonGatewayIp
    localNetworkAddressSpace: {
      addressPrefixes: lyonPrefixes
    }
  }
}

module lgwAntwerp 'br/public:avm/res/network/local-network-gateway:0.4.0' = {
  name: 'lgw-antwerp'
  params: {
    name: lgwAntwerpName
    location: location
    tags: tags
    localGatewayPublicIpAddress: antwerpGatewayIp
    localNetworkAddressSpace: {
      addressPrefixes: antwerpPrefixes
    }
  }
}

output gatewayId string = vgw.outputs.resourceId
output lgwLyonId string = lgwLyon.outputs.resourceId
output lgwAntwerpId string = lgwAntwerp.outputs.resourceId
