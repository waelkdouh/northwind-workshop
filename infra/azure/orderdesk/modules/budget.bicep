// R35 budget and notifications at 50, 80 and 100 percent (source: C-04, ES-24, ASM-516, US-AZ-060 design, LLD 8.2).
// AVM: consumption/budget/rg-scope 0.1.0 (compiled and pinned 2026-12-01). Resource-group scoped budget.
// The amount is a PLACEHOLDER pending the budget basis decision OPEN CE-O14 (owner Marc Dubois): one EUR 1,500 total or one
// amount per environment. Three bases are set side by side in docs/migration/cost-estimate.md (section 6, "Budget basis").
// The module takes the amount from the .bicepparam files and does not choose a basis.

param name string
param amount int
@description('First day of the budget month, yyyy-MM-01.')
param startDate string
param contactEmail string

module budget 'br/public:avm/res/consumption/budget/rg-scope:0.1.0' = {
  name: 'budget'
  params: {
    name: name
    amount: amount
    startDate: startDate
    thresholds: [
      50
      80
      100
    ]
    contactEmails: [
      contactEmail
    ]
  }
}
