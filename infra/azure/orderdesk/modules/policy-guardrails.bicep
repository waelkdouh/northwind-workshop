// Policy guardrails on the environment resource group (source: ES-20, NFR-03, US-AZ-002, ADR-015, ADR-016; review findings F-05, F-09).
// Defense in depth behind the compile-time guards in this folder. Built-in definitions, assigned at resource-group scope.
// Deployed by <env>/resource-group.bicep (administrator step): the pipeline identity (Contributor + conditional RBAC Administrator)
// cannot write Microsoft.Authorization/policyAssignments, so it cannot remove these assignments (ADR-015).
// Plain resources: the AVM catalog has only a pattern module for policy assignments, no resource module.

targetScope = 'resourceGroup'

@description('Allowed regions: the EU list (ES-20, NFR-03). France Central is the primary region through the `location` default.')
param allowedLocations array

@description('Effect of the Key Vault authorization-model policy. Deny blocks a PUT that sets enableRbacAuthorization to false.')
@allowed([
  'Audit'
  'Deny'
])
param keyVaultRbacEffect string = 'Deny'

// Built-in "Allowed locations"; global resources and resource groups are excluded by the definition itself.
// The id was read on Microsoft Learn (built-in policies) on 2026-12-01.
resource allowedLocationsAssignment 'Microsoft.Authorization/policyAssignments@2024-04-01' = {
  name: 'nw-allowed-locations'
  properties: {
    displayName: 'Northwind Order Desk: allowed locations (EU only)'
    description: 'Only European Union regions may hold resources of this environment (ES-20, NFR-03, US-AZ-002).'
    policyDefinitionId: tenantResourceId('Microsoft.Authorization/policyDefinitions', 'e56962a6-4747-49cd-b67b-bf8b01975c4c')
    enforcementMode: 'Default'
    parameters: {
      listOfAllowedLocations: {
        value: allowedLocations
      }
      effect: {
        value: 'Deny'
      }
    }
  }
}

// Built-in "Azure Key Vault should use RBAC permission model" (effects Audit, Deny, Disabled; parameter `effect`).
// It closes the route where a Contributor switches a vault to access policies (F-05).
resource keyVaultRbacAssignment 'Microsoft.Authorization/policyAssignments@2024-04-01' = {
  name: 'nw-kv-rbac-model'
  properties: {
    displayName: 'Northwind Order Desk: Key Vaults must use the RBAC permission model'
    description: 'Blocks enableRbacAuthorization=false so that no access policy can bypass the RBAC design (ADR-016, NFR-05).'
    policyDefinitionId: tenantResourceId('Microsoft.Authorization/policyDefinitions', '12d4fa5e-1f9f-4c21-97a9-b99b3c6611b5')
    enforcementMode: 'Default'
    parameters: {
      effect: {
        value: keyVaultRbacEffect
      }
    }
  }
}
