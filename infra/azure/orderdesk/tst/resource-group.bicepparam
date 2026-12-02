using 'resource-group.bicep'

// Non-secret values only. OPN-502: owner and costCenter are unknown (owners Ahmed Benali and Marc Dubois).
param environment = 'tst'
param location = 'francecentral'
param owner = 'TBD-owner'
param costCenter = 'TBD-costCenter'
