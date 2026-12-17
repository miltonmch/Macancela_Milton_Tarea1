param environment string = 'dev'
param location string = 'brazilsouth'
param resourcePrefix string = 'stdevops'
param storageSku string = 'Standard_RAGRS'
param storageAccounts_stdemodevops_name string = '${resourcePrefix}${environment}'

@minValue(1)
@maxValue(365)
param retentionDays int = 7

resource storageAccounts_stdemodevops_name_resource 'Microsoft.Storage/storageAccounts@2026-09-01' = {
  name: storageAccounts_stdemodevops_name
  location: location
  sku: {
    name: storageSku
  }
  kind: 'StorageV2'
  properties: {
    allowCrossTenantDelegationSas: false
    dualStackEndpointPreference: {
      publishIpv6Endpoint: false
    }
    dnsEndpointType: 'Standard'
    defaultToOAuthAuthentication: false
    publicNetworkAccess: 'Enabled'
    allowCrossTenantReplication: false
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: true
    networkAcls: {
      ipv6Rules: []
      bypass: 'AzureServices'
      virtualNetworkRules: []
      ipRules: []
      defaultAction: 'Allow'
    }
    supportsHttpsTrafficOnly: true
    encryption: {
      requireInfrastructureEncryption: false
      services: {
        file: {
          keyType: 'Account'
          enabled: true
        }
        blob: {
          keyType: 'Account'
          enabled: true
        }
      }
      keySource: 'Microsoft.Storage'
    }
    accessTier: 'Cool'
  }
}

resource storageAccounts_stdemodevops_name_default 'Microsoft.Storage/storageAccounts/blobServices@2026-09-01' = {
  parent: storageAccounts_stdemodevops_name_resource
  name: 'default'
  properties: {
    staticWebsite: {
      enabled: false
    }
    containerDeleteRetentionPolicy: {
      enabled: true
      days: 7
    }
    cors: {
      corsRules: []
    }
    deleteRetentionPolicy: {
      allowPermanentDelete: false
      enabled: true
      days: retentionDays
    }
  }
}

// Contenedor privado para documentos
resource docsContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2026-09-01' = {
  parent: storageAccounts_stdemodevops_name_default
  name: 'documentos'
  properties: {
    publicAccess: 'None'
  }
}

resource Microsoft_Storage_storageAccounts_fileServices_storageAccounts_stdemodevops_name_default 'Microsoft.Storage/storageAccounts/fileServices@2026-09-01' = {
  parent: storageAccounts_stdemodevops_name_resource
  name: 'default'
  properties: {
    protocolSettings: {
      smb: {
        encryptionInTransit: {
          required: true
        }
      }
    }
    cors: {
      corsRules: []
    }
    shareDeleteRetentionPolicy: {
      enabled: true
      days: 7
    }
  }
}

resource Microsoft_Storage_storageAccounts_queueServices_storageAccounts_stdemodevops_name_default 'Microsoft.Storage/storageAccounts/queueServices@2026-09-01' = {
  parent: storageAccounts_stdemodevops_name_resource
  name: 'default'
  properties: {
    cors: {
      corsRules: []
    }
  }
}

resource Microsoft_Storage_storageAccounts_tableServices_storageAccounts_stdemodevops_name_default 'Microsoft.Storage/storageAccounts/tableServices@2026-09-01' = {
  parent: storageAccounts_stdemodevops_name_resource
  name: 'default'
  properties: {
    cors: {
      corsRules: []
    }
  }
}
