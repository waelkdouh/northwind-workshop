// R01 resource group `rg-nw-orderdesk-prd-frc` - one-time subscription-scope step before main.bicep (source: ADR-012, US-AZ-001, US-AZ-002, US-AZ-004).
// BUILD-VALIDATED PREVIEW in azure-r1 (plan conflict 1). Split from main.bicep because main.bicep deploys at resource-group scope
// (ADR-012 item 2, ADR-015). AVM: br/public:avm/res/resources/resource-group 0.4.4. Nothing is deployed (ES-27).

targetScope = 'subscription'

import { buildNames, buildTags, regionCodes } from '../modules/naming.bicep'
import { euLocation } from '../modules/types.bicep'

param environment 'prd'
param location euLocation = 'francecentral'
param owner string
param costCenter string

module rgModule 'br/public:avm/res/resources/resource-group:0.4.4' = {
  name: 'rg-${environment}'
  params: {
    name: buildNames(environment, regionCodes[location]).rg
    location: location
    tags: buildTags(environment, owner, costCenter)
  }
}

// Policy guardrails on the new resource group (F-05, F-09): allowed locations (EU) and Key Vault RBAC model.
// They live in this administrator step because the pipeline identity cannot write policy assignments (ADR-015).
module guardrails '../modules/policy-guardrails.bicep' = {
  name: 'policy-${environment}'
  scope: resourceGroup(buildNames(environment, regionCodes[location]).rg)
  params: {
    allowedLocations: objectKeys(regionCodes)
  }
  dependsOn: [
    rgModule
  ]
}
