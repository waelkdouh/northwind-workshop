---
description: "Squad federation registry: the named sub-squads in this repository and the profile each was seeded from"
---

# Squad Federation

## Sub-Squads

| Sub-squad | Profile | Kind    | Location          | Owner | Description |
|-----------|---------|---------|-------------------|-------|-------------|
| product | product | in-repo | members/product/ |  | Promoted product squad |
| azure-migration | modernization +azure-cloud | in-repo | members/azure-migration/ | Wael Kdouh | Plan the move of Order Desk and its database from the Lyon data centre to Azure (BA-01; C-01 to C-04, C-06): FinOps cost, PaaS reliability, compliance, target architecture, IaC and migration plan, built from docs/product/releases/azure-rN (tags product/azure-rN), starting with azure-r1 |
| dotnet-modernization | modernization +dotnet | in-repo | members/dotnet-modernization/ | Wael Kdouh | Modernize Order Desk in src/ from .NET Framework 4.8 to .NET 10 (SDK-style projects, test-runner migration, ASP.NET Core MVC) as the enabler of the Customer Portal and Azure platform services (BA-02, ES-13 to ES-19), built from docs/product/releases/dotnet-rN (tags product/dotnet-rN), starting with dotnet-r1; Azure design, IaC, cost and migration planning stay with azure-migration |
