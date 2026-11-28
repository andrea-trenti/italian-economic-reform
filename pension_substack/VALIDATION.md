# Revision 6 — internal technical and editorial audit

## Approved scenario design
All scenarios run from 2027 through 2046. Targets are 15.5%, 15.0%, and 14.0% of GDP for the combined public-plus-private proxy. Annual inflation shares by fixed entry block are Moderate [100, 30, -40, -80, -120], Balanced [100, -10, -90, -120, -170], Intensive [100, -130, -190, -230, -260] percent. No individual cumulative loss cap. With 2% inflation, nominal rates are these shares multiplied by 2%. Every beneficiary retains the real value of their initial first two minima, up to €1,223.70 in 2026 euros. New entrants receive their initial reference distribution and face the policy thereafter.

## Quantitative checks
- Combined endpoint results: 15.5011660812%, 14.9973915344%, 14.0016106022%; all within 0.005 percentage points of the intended target. Rounded rates do not guarantee exact equality.
- Common baseline combined proxy: 17.30%; public-only: 16.80%. Modelled gross annual savings: €70.95bn, €90.82bn, €130.10bn in nominal 2046 euros. Net savings at 60% retention: €42.57bn, €54.49bn, €78.06bn. Conditional deficit: 2.3207%, 2.0184%, 1.4210% from a baseline of 3.4%.
- Tests in model.py cover marginal sum, protected income, monotonic final income, progressive losses, scenario ordering, endpoint accuracy, individual block reconciliation, savings and deficit identities. The individual example of €6,000 ends at €3,554.11, €3,149.76, €2,497.28 in real euros.
- The CSV field target_pct now contains the target for each scenario; gap_to_target_pp is signed. gap_to_14_pp and growth-to-14 fields retain the separate common benchmark. individual_blocks.csv records each initial marginal block and its final nominal and real value.
- Growth calculations hold public pension spending fixed in 2046, private proxy at 0.5% of GDP. The pension share of the gap to 12% is 33.94%, 43.45%, 62.23%. These are scenario accounting shares, not causally identified contributions.

## Limits and retained assumptions
The model uses the 2024 INPS grouped distribution represented by class means, not microdata; some benefits may be outside legal scope. Fixed-entry blocks are not annually reclassified. Baseline ordinary indexation uses the same convention. Assumptions: 4% beneficiary renewal, 2% inflation, 2.7% nominal GDP growth, 60% net fiscal retention. The 0.5% private component is a stylised proxy, not an ESSPROS measure. Official pension projection anchors are inherited; intermediate years are interpolated. No feedback from wage growth, consumption, future entitlements, taxes or behavioural changes. Fiscal savings cannot simultaneously fund investment and reduce the deficit. The assumed cuts are not legally or actuarially validated; no official budget score is claimed. The internal audit retains the Rev5 source vintage and source register; it is not a fresh external verification of every cited statistic or hyperlink.

## Publication checks
14 numbered figures (15 native spreadsheet charts) plus one spreadsheet-rendered policy table. Workbook data are editable; images are spreadsheet-engine renders, not generated images. Article HTML embeds the figures and provides upload markers in its copy template. The actual Microsoft Excel desktop and Substack paste workflows have not been tested. No remote update or Substack publication performed as part of this audit.

## Rev7 editorial update
The Rev6 numerical audit remains applicable: model, CSVs, figure PNGs and main workbook are byte-identical. Rev7 updates only the conclusion, build source and publication notes, and adds the separately prepared Excel cover. No new external source or browser test was performed.
