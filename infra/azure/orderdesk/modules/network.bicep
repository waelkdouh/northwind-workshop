// R02-R04 network, R11-R13 private DNS (source: ES-25, ADR-003, US-AZ-007, LLD sections 3 to 6).
// AVM: network-security-group 0.5.4, virtual-network 0.10.2, private-dns-zone 0.8.1 (compiled and pinned 2026-12-01).

param location string
param tags object
param workspaceId string
param vnetName string
param nsgWebName string
param nsgPeName string
param snetWebName string
param snetPeName string
@description('Virtual network /16 (ASM-509). Subnets are derived from it (LLD section 4).')
param addressPrefix string
@description('Antwerp SFTP host IP address (DO-01). Empty omits NSG rule 120.')
param antwerpSftpHostIp string
@description('Lyon migration host prefixes (/32). Empty omits NSG rules 120 and 130 on the private-endpoint subnet (ADR-014).')
param migrationHostPrefixes array
param dnsZoneNames object

var gatewayPrefix = cidrSubnet(addressPrefix, 27, 2040) // x.x.255.0/27
var webPrefix = cidrSubnet(addressPrefix, 26, 4) // x.x.1.0/26
var pePrefix = cidrSubnet(addressPrefix, 27, 16) // x.x.2.0/27

var webRules = concat(
  [
    {
      name: 'Allow-Sql-To-Pe'
      properties: {
        priority: 100
        direction: 'Outbound'
        access: 'Allow'
        protocol: 'Tcp'
        sourcePortRange: '*'
        destinationPortRange: '1433'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: pePrefix
      }
    }
    {
      name: 'Allow-Https-To-Pe'
      properties: {
        priority: 110
        direction: 'Outbound'
        access: 'Allow'
        protocol: 'Tcp'
        sourcePortRange: '*'
        destinationPortRange: '443'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: pePrefix
      }
    }
  ],
  empty(antwerpSftpHostIp)
    ? []
    : [
        {
          name: 'Allow-Sftp-To-Antwerp'
          properties: {
            priority: 120
            direction: 'Outbound'
            access: 'Allow'
            protocol: 'Tcp'
            sourcePortRange: '*'
            destinationPortRange: '22'
            sourceAddressPrefix: webPrefix
            destinationAddressPrefix: '${antwerpSftpHostIp}/32'
          }
        }
      ],
  [
    {
      name: 'Allow-Https-To-Internet'
      properties: {
        priority: 130
        direction: 'Outbound'
        access: 'Allow'
        protocol: 'Tcp'
        sourcePortRange: '*'
        destinationPortRange: '443'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: 'Internet'
      }
    }
    {
      name: 'Deny-Vnet-Other'
      properties: {
        priority: 4000
        direction: 'Outbound'
        access: 'Deny'
        protocol: '*'
        sourcePortRange: '*'
        destinationPortRange: '*'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: 'VirtualNetwork'
      }
    }
    {
      name: 'Deny-All-Inbound'
      properties: {
        priority: 4000
        direction: 'Inbound'
        access: 'Deny'
        protocol: '*'
        sourcePortRange: '*'
        destinationPortRange: '*'
        sourceAddressPrefix: '*'
        destinationAddressPrefix: '*'
      }
    }
  ]
)

var peRules = concat(
  [
    {
      name: 'Allow-Sql-From-Web'
      properties: {
        priority: 100
        direction: 'Inbound'
        access: 'Allow'
        protocol: 'Tcp'
        sourcePortRange: '*'
        destinationPortRange: '1433'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: pePrefix
      }
    }
    {
      name: 'Allow-Https-From-Web'
      properties: {
        priority: 110
        direction: 'Inbound'
        access: 'Allow'
        protocol: 'Tcp'
        sourcePortRange: '*'
        destinationPortRange: '443'
        sourceAddressPrefix: webPrefix
        destinationAddressPrefix: pePrefix
      }
    }
  ],
  empty(migrationHostPrefixes)
    ? []
    : [
        {
          name: 'Allow-Sql-From-Lyon-Migration'
          properties: {
            priority: 120
            direction: 'Inbound'
            access: 'Allow'
            protocol: 'Tcp'
            sourcePortRange: '*'
            destinationPortRange: '1433'
            sourceAddressPrefixes: migrationHostPrefixes
            destinationAddressPrefix: pePrefix
          }
        }
        {
          name: 'Allow-Https-From-Lyon-Copy'
          properties: {
            priority: 130
            direction: 'Inbound'
            access: 'Allow'
            protocol: 'Tcp'
            sourcePortRange: '*'
            destinationPortRange: '443'
            sourceAddressPrefixes: migrationHostPrefixes
            destinationAddressPrefix: pePrefix
          }
        }
      ],
  [
    {
      name: 'Deny-All-Inbound'
      properties: {
        priority: 4000
        direction: 'Inbound'
        access: 'Deny'
        protocol: '*'
        sourcePortRange: '*'
        destinationPortRange: '*'
        sourceAddressPrefix: '*'
        destinationAddressPrefix: '*'
      }
    }
  ]
)

var nsgDiagnostics = [
  {
    workspaceResourceId: workspaceId
    logCategoriesAndGroups: [
      { category: 'NetworkSecurityGroupEvent' }
      { category: 'NetworkSecurityGroupRuleCounter' }
    ]
  }
]

module nsgWeb 'br/public:avm/res/network/network-security-group:0.5.4' = {
  name: 'nsg-web'
  params: {
    name: nsgWebName
    location: location
    tags: tags
    securityRules: webRules
    diagnosticSettings: nsgDiagnostics
  }
}

module nsgPe 'br/public:avm/res/network/network-security-group:0.5.4' = {
  name: 'nsg-pe'
  params: {
    name: nsgPeName
    location: location
    tags: tags
    securityRules: peRules
    diagnosticSettings: nsgDiagnostics
  }
}

module vnet 'br/public:avm/res/network/virtual-network:0.10.2' = {
  name: 'vnet'
  params: {
    name: vnetName
    location: location
    tags: tags
    addressPrefixes: [
      addressPrefix
    ]
    subnets: [
      {
        // No NSG is allowed on the gateway subnet (LLD section 4).
        name: 'GatewaySubnet'
        addressPrefix: gatewayPrefix
      }
      {
        name: snetWebName
        addressPrefix: webPrefix
        networkSecurityGroupResourceId: nsgWeb.outputs.resourceId
        delegation: 'Microsoft.Web/serverFarms'
      }
      {
        name: snetPeName
        addressPrefix: pePrefix
        networkSecurityGroupResourceId: nsgPe.outputs.resourceId
        privateEndpointNetworkPolicies: 'Enabled'
      }
    ]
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

// Zones keep their fixed names; one set per environment, linked to this network, auto-registration off.
module dnsZones 'br/public:avm/res/network/private-dns-zone:0.8.1' = [
  for zone in items(dnsZoneNames): {
    name: 'dns-${replace(zone.key, '.', '-')}'
    params: {
      name: zone.value
      tags: tags
      virtualNetworkLinks: [
        {
          name: 'link-${vnetName}'
          virtualNetworkResourceId: vnet.outputs.resourceId
          registrationEnabled: false
        }
      ]
    }
  }
]

output vnetId string = vnet.outputs.resourceId
output gatewaySubnetId string = '${vnet.outputs.resourceId}/subnets/GatewaySubnet'
output webSubnetId string = '${vnet.outputs.resourceId}/subnets/${snetWebName}'
output peSubnetId string = '${vnet.outputs.resourceId}/subnets/${snetPeName}'
output webPrefix string = webPrefix
output pePrefix string = pePrefix
output dnsZoneIds object = {
  sql: resourceId('Microsoft.Network/privateDnsZones', dnsZoneNames.sql)
  blob: resourceId('Microsoft.Network/privateDnsZones', dnsZoneNames.blob)
  vault: resourceId('Microsoft.Network/privateDnsZones', dnsZoneNames.vault)
}
