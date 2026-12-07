---
description: "Squad federation meta-routing: request patterns mapped to the sub-squad that handles them"
---

# Squad Federation Meta-Routing

| Pattern / Domain | Sub-squad | Parallel-Eligible |
|------------------|-----------|-------------------|
| all requests while product is the sole registered sub-squad | product | yes |
| Azure track: BA-01 Lyon data-centre exit, Order Desk and database to Azure, releases product/azure-rN | azure-migration | yes |
| Azure FinOps cost estimate, PaaS reliability, compliance, target architecture (docs/architecture), IaC (infra/), migration plan (docs/migration) | azure-migration | yes |
| .NET track: BA-02 Order Desk from .NET Framework 4.8 to .NET 10, SDK-style projects, MSTest v1 to dotnet test, ASP.NET MVC 5 to ASP.NET Core MVC, src/, releases product/dotnet-rN | dotnet-modernization | yes |
| .NET modernization notes (docs/modernization) and Order Desk application changes in src/ (AC-20 to AC-23 from azure-migration are read-only input) | dotnet-modernization | yes |
