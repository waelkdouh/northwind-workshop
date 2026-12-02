// R09 Lyon and R10 Antwerp connections (source: ADR-003 item 3, ADR-016 item 4, C-03, NFR-05, US-AZ-008, US-AZ-009, US-AZ-048, US-AZ-066).
// AVM: network/connection 0.1.7 (compiled and pinned 2026-12-01).
// The pre-shared keys are @secure() parameters. The caller reads them from Key Vault with getSecret at deployment time;
// there is no default and no value in any file. IPsec, IKEv2, static routes (BGP off).

param location string
param tags object
param workspaceId string
param gatewayId string
param lgwLyonId string
param lgwAntwerpId string
param vcnLyonName string
param vcnAntwerpName string
@description('Remove after cut-over (US-AZ-066).')
param deployLyonConnection bool

@secure()
param lyonSharedKey string

@secure()
param antwerpSharedKey string

module lyon 'br/public:avm/res/network/connection:0.1.7' = if (deployLyonConnection) {
  name: 'vcn-lyon'
  params: {
    name: vcnLyonName
    location: location
    tags: tags
    connectionType: 'IPsec'
    connectionProtocol: 'IKEv2'
    enableBgp: false
    vpnSharedKey: lyonSharedKey
    virtualNetworkGateway1: {
      id: gatewayId
    }
    peerResourceId: lgwLyonId
  }
}

// Dedicated tunnel straight to Antwerp, not through Lyon (US-AZ-009).
module antwerp 'br/public:avm/res/network/connection:0.1.7' = {
  name: 'vcn-antwerp'
  params: {
    name: vcnAntwerpName
    location: location
    tags: tags
    connectionType: 'IPsec'
    connectionProtocol: 'IKEv2'
    enableBgp: false
    vpnSharedKey: antwerpSharedKey
    virtualNetworkGateway1: {
      id: gatewayId
    }
    peerResourceId: lgwAntwerpId
  }
}

// The module has no diagnostic settings parameter, so the metrics setting (LLD 8.3) is declared here.
resource lyonConnection 'Microsoft.Network/connections@2024-01-01' existing = if (deployLyonConnection) {
  name: vcnLyonName
}

resource antwerpConnection 'Microsoft.Network/connections@2024-01-01' existing = {
  name: vcnAntwerpName
}

resource lyonDiag 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = if (deployLyonConnection) {
  name: 'send-to-workspace'
  scope: lyonConnection
  dependsOn: [
    lyon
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

resource antwerpDiag 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'send-to-workspace'
  scope: antwerpConnection
  dependsOn: [
    antwerp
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
