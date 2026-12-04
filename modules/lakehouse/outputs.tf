output "raw_bucket" {
  value = module.raw.id
}

output "lake_bucket" {
  value = module.lake.id
}

output "database" {
  value = aws_glue_catalog_database.this.name
}

output "workgroup" {
  value = aws_athena_workgroup.this.name
}
