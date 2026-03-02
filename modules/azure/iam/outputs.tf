output "platform_identity_id" { value = azurerm_user_assigned_identity.platform.id }
output "cicd_identity_id" { value = azurerm_user_assigned_identity.cicd.id }
output "cicd_principal_id" { value = azurerm_user_assigned_identity.cicd.principal_id }
