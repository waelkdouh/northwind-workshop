# Change record: dotnet-r1 D3, modernization notes (ES-11)

| Field | Value |
|---|---|
| Date | 2026-12-06, `depth=quick` |
| Plan | `plans/2026-12-06/dotnet-r1-modernization-plan.md` (deliverable D3) |
| Inputs | D1a and D1b change records, `docs/architecture/decisions/adr-017..021`, `docs/product/releases/dotnet-r1.md`, `docs/product/backlog-dotnet.md` (stories 005, 006, 012), `docs/modernization/orderdesk-application-changes.md` (read only), plan, research |
| Write set | New `docs/modernization/dotnet-r1-modernization.md` and this record only. `src/`, ADRs, release, backlog and the Azure team's file not edited. |

## Files changed

| File | Change |
|---|---|
| `docs/modernization/dotnet-r1-modernization.md` | New. Sections 1 to 9: summary, what changed, blockers with ADR-017..021 and adopted/refined/differs, behaviour kept, verification, limits, 22 story statuses (16 Enabled, 6 Partly, 0 Not met), local run, assumptions and OPEN tables with owners |

## Verification re-run for the notes (macOS, SDK 10.0.403)

```
dotnet restore src/Northwind.OrderDesk.sln   -> All projects are up-to-date for restore.
dotnet build   src/Northwind.OrderDesk.sln   -> Build succeeded, 0 Error(s) (incremental, 0 warnings)
dotnet build   ... --no-incremental          -> 0 Error(s), 7 Warning(s) (all MSTEST0006)
dotnet test    src/Northwind.OrderDesk.sln   -> Passed! Failed: 0, Passed: 92, Skipped: 0, Total: 92
dotnet test    ... --no-build --filter "FullyQualifiedName~Tests.Web" -> Passed: 50, Total: 50
git diff --exit-code HEAD -- Core/Pricing Core/Domain -> exit 0; stat empty
git diff --stat HEAD over the 5 original test/fake files -> empty; assertion-line diff -> 0 lines
[TestMethod] counts: 9 + 4 + 15 = 28
grep System.Web|ConfigurationManager|HttpContext.Current|EventLog over Web -> no match
grep System.Web|ServiceFactory|Session[|Global.asax over src -> no match
grep ConfigurationManager|System.Configuration|System.Data.SqlClient|EventLog over src -> 1 hit (StaticConfigurationManager, IdentityModel type, Tests/Web/OrderDeskWebFactory.cs)
grep secret patterns over src -> no match
grep -c "^Project(" src/Northwind.OrderDesk.sln -> 3
Kestrel probe (from the Web folder, Testing env, dummy client id): /, /Orders?customerId=100, /Orders/Details/1, /Nope/Nope -> 302 to login.microsoftonline.com; /Account/SignedOut and /Content/site.css -> 200; token grep in log 0; process stopped with kill <pid>
```

* A first probe started from the repository root stopped at start-up (`ConnectionStrings:OrderDesk` not configured, `appsettings.json` not found); rerun from the Web folder. No process remained; temporary log removed.
* Not run: no Windows, no Linux, no `net48`, no real Entra sign-in, no real SQL Server, no browser. `dotnet publish` was not repeated (D1b result cited).

## Deviations and notes

1. The probe's framework default data-protection key store wrote to `~/.aspnet/DataProtection-Keys`, outside the working tree (keys only, no repository data). Disclosed in notes section 6.
2. Story statuses are my judgement from D1a/D1b and the acceptance criteria of US-NET-005, 006 and 012 only; other criteria were not re-read in full. Marked as an assumption for the product owner.
3. Nothing was committed, pushed, tagged or deployed.

## Open items

OPEN-1 to OPEN-17 and assumptions are in section 9 of the notes; cross-track ones (azure-r3 build choice, Entra app registration and credential, production draft store and keys, CI tool, SMTP ownership, `GETDATE()` versus Europe/Paris, culture) have named owners.

Status: complete
