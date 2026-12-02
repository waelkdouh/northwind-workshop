// Order Desk `prd` entry point - BUILD-VALIDATED PREVIEW in azure-r1 (plan conflict 1); production is built in azure-r3.
// (source: ES-22, ES-10, ADR-012, US-AZ-005, LLD section 8 and 15). Resource-group scope; R01 comes from resource-group.bicep.
// Nothing is deployed from this workshop (ES-27): validate with `az bicep build` and `az bicep lint`.

targetScope = 'resourceGroup'

import {
  euLocation
  networkSettings
  sizingSettings
  signInSettings
  exchangeSettings
  principalSettings
  deployIdentitySettings
  vpnSettings
  monitoringSettings
} from '../modules/types.bicep'

@description('Environment. This entry point serves prd only.')
param environment 'prd'

@description('Primary region, EU only (ES-20, NFR-03).')
param location euLocation = 'francecentral'

@description('Tag owner (OPN-502: value not decided yet).')
param owner string

@description('Tag costCenter (OPN-502: value not decided yet).')
param costCenter string

param network networkSettings
param sizing sizingSettings
param signIn signInSettings
param exchange exchangeSettings
param principals principalSettings
param deployIdentity deployIdentitySettings
param vpn vpnSettings
param monitoring monitoringSettings

module orderDesk '../modules/orderdesk-stack.bicep' = {
  name: 'orderdesk-${environment}'
  params: {
    environment: environment
    location: location
    owner: owner
    costCenter: costCenter
    network: network
    sizing: sizing
    signIn: signIn
    exchange: exchange
    principals: principals
    deployIdentity: deployIdentity
    vpn: vpn
    monitoring: monitoring
  }
}

output resourceGroupName string = orderDesk.outputs.resourceGroupName
output names object = orderDesk.outputs.names
output tags object = orderDesk.outputs.tags
