terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~>3.0"
    }
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "lab4" {
  name     = "lab4-rg"
  location = "canadacentral"
}

resource "azurerm_container_registry" "acr" {
  name                = "lab4xr"
  resource_group_name = azurerm_resource_group.lab4.name
  location            = azurerm_resource_group.lab4.location
  sku                 = "Basic"
  admin_enabled       = true
}

resource "azurerm_log_analytics_workspace" "lab4" {
  name                = "lab4-logs"
  resource_group_name = azurerm_resource_group.lab4.name
  location            = azurerm_resource_group.lab4.location
  sku                 = "PerGB2018"
}

resource "azurerm_container_app_environment" "lab4" {
  name                       = "lab4-aca-env"
  resource_group_name        = azurerm_resource_group.lab4.name
  location                   = azurerm_resource_group.lab4.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.lab4.id
}

resource "azurerm_container_app" "taskmanager" {
  name                         = "task-manager-app"
  resource_group_name          = azurerm_resource_group.lab4.name
  container_app_environment_id = azurerm_container_app_environment.lab4.id
  revision_mode                = "Single"

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "acr-password"
  }

  secret {
    name  = "acr-password"
    value = azurerm_container_registry.acr.admin_password
  }

  template {
    container {
      name   = "task-manager"
      image  = "${azurerm_container_registry.acr.login_server}/task-manager-api:v1"
      cpu    = 0.25
      memory = "0.5Gi"
    }
  }

  ingress {
    external_enabled = true
    target_port      = 5000
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}

output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}

output "app_url" {
  value = azurerm_container_app.taskmanager.latest_revision_fqdn
}