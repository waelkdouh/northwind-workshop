using 'resource-group.bicep'

// Non-secret values only. OPN-502: owner and costCenter are unknown (owners Ahmed Benali and Marc Dubois).
param environment = 'prd'
param location = 'francecentral'
param owner = 'TBD-owner'
param costCenter = 'TBD-costCenter'
