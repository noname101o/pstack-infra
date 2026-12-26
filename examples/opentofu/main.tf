# Needs no provider download, credentials or cloud account.
terraform {
  required_version = ">= 1.7"
}

variable "services" {
  description = "Service names to create."
  type        = set(string)
  default     = ["api", "worker"]
}

resource "terraform_data" "service" {
  for_each = var.services
  input    = each.key
}
