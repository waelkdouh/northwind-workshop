// R16-R18 user-assigned managed identities (source: ADR-007, ADR-015, NFR-05, US-AZ-014, US-AZ-025).
// AVM: br/public:avm/res/managed-identity/user-assigned-identity 0.6.0 (compiled and pinned 2026-12-01).

param location string
param tags object
param webName string
param xchgName string
param deployName string
@description('Issuer of the federated credential for the deployment identity (ADR-015).')
param deployIssuer string
@description('Subject of the federated credential, for example repo:<org>/<repo>:environment:<env> (ADR-015, DO-15).')
param deploySubject string

module web 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  name: 'id-web'
  params: {
    name: webName
    location: location
    tags: tags
  }
}

module xchg 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  name: 'id-xchg'
  params: {
    name: xchgName
    location: location
    tags: tags
  }
}

module deploy 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  name: 'id-deploy'
  params: {
    name: deployName
    location: location
    tags: tags
    federatedIdentityCredentials: [
      {
        name: 'fic-${deployName}'
        issuer: deployIssuer
        subject: deploySubject
        audiences: [
          'api://AzureADTokenExchange'
        ]
      }
    ]
  }
}

output webResourceId string = web.outputs.resourceId
output webPrincipalId string = web.outputs.principalId
output webClientId string = web.outputs.clientId
output xchgResourceId string = xchg.outputs.resourceId
output xchgPrincipalId string = xchg.outputs.principalId
output xchgClientId string = xchg.outputs.clientId
output deployPrincipalId string = deploy.outputs.principalId
