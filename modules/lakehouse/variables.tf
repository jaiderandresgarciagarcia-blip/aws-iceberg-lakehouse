variable "project" {
  type    = string
  default = "lakehouse"
}

variable "environment" {
  type = string
}

variable "force_destroy" {
  type    = bool
  default = false
}

variable "bytes_scanned_cutoff" {
  description = "Athena cancela la consulta si escanea más de esto."
  type        = number
  default     = 1073741824
}
