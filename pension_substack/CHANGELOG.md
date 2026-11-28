# Revision 1 — 27 November 2026

Baseline: `Italy_Pension_Substack_Kit(1).zip` (original archive unchanged).

- Preserved title, subtitle, 12 section headings, 46 paragraph positions, 14 figure positions, English editorial tone, HTML design and Substack copying workflow. 27 paragraphs including the dateline are textually unchanged; eight figures are byte-identical.
- Added actual old-age pension income, PPS, cross-sectional salary comparisons, and targeted labour/productivity context within existing paragraphs.
- Clarified the ordinary marginal indexation rules and distinguished the draft 2027 budget from enacted law. No fiscal-vintage change.
- Retained original scenario durations and lifetime real-loss caps; renamed Structural to Balanced. Replaced differing endpoint targets with 14% combined expenditure in each scenario at 2036, 2041 or 2046, with baseline GDP fixed.
- Tested three-minimum protection and indexation-only feasibility. The original caps prevent two scenarios reaching the common target with three protected minima even in the extreme bound. The common two-minimum floor is therefore used, as authorised. All higher blocks are recalculated annually. A linear phase-in of progressive additional nominal reductions is calibrated separately, not presumed feasible as legislation.
- Reported nominal and real pension outcomes, fiscal savings and a separate static denominator calculation. Removed preallocated shares; derived them from the endpoint gap. No growth dividend is assumed in the pension-only model.
- Added CSVs for the annual policy schedule, feasibility, individual trajectories and source register. See VALIDATION.md for scope and limits.

# Revision 2 — Editorial and distributional correction

Baseline: Revision 1 (`Italy_Pension_Substack_Kit_Final.zip`).

- Preserved the title, subtitle, 12 sections, 46 paragraphs including dateline, and 14 figure positions. Two headings were lightly rephrased, along with editorial wording; nine unaffected figures are byte-identical to Revision 1.
- Added one table displaying the annual ranges of inflation recognition and scheduled real loss for each scenario and marginal block; the text reports nominal rates. Removed the requested AI sentence from the article's methodology.
- Replaced independent single-scale calibrations with an annual gap-closure calibration and tighter cumulative loss limits. Gradual, Balanced and Accelerated now have total-entry real-loss ceilings of 35%, 41%, 42% (within the previous ceilings) and excess-entry ceilings of 54%, 55%, 57% on the initial amount above two minimum pensions. All cohorts face the same calendar-year marginal rules. Additional nominal cuts are applied to the unprotected portion, with progressive inflation recognition. Gradual and Balanced close equal fractions of the original gap each year; Accelerated front-loads the adjustment (power 0.05), as required by this calibration to order cumulative losses while still hitting the target at its own endpoint.
- Added €500 and €2,000 examples and regression checks for progressivity, real loss ordering and protected incomes. Corrected chart 11, and regenerated the affected trajectories, deficit chart and CSVs. Endpoint 14% targets and corresponding fiscal savings remain unchanged.
- Clarified that chart 14 compares identical 17.39% total GDP uplifts over illustrative further periods of 20/15/10 years, rather than different aggregate growth requirements. No growth feedback was added.

# Revision 3

- Smoothed the Accelerated trajectory while preserving the 2036 endpoint, 14% target and ordered cumulative real losses. Gradual and Balanced unchanged.
- Simplified annual marginal-rate table: positive nominal adjustments expressed as a share of inflation, zero as freeze, negative adjustments as nominal cuts. Real losses remain explicit.
- Updated affected model outputs, narrative and charts only.

# Revision 5 — constant annual adjustments

- Replaced annual endpoint-driven optimisation with fixed inflation shares and fixed-entry marginal blocks. Removed lifetime caps, recomputed all quantitative outputs and preserved the prior moderate individual examples. Pension-only endpoints no longer forced to 14%; growth requirements and fiscal savings updated accordingly.
- Reviewed full editorial text; revised affected passages and selected headings, preserved chapter and figure order. Added author disclaimer and a spreadsheet-rendered policy table.
- Recreated all 14 figures with native editable spreadsheet charts, exported corresponding PNGs from the spreadsheet engine, and added a reproducible chart script and workbook. Source captions retained during clipboard copy. See VALIDATION.md for audit limits.

# Revision 6 — common twenty-year horizon (audited)

- Replaced the differing-duration scenarios with Moderate (15.5%), Balanced (15.0%), Intensive (14.0%), all ending in 2046, using approved constant progressive inflation shares and fixed-entry marginal blocks.
- Recomputed annual, endpoint, individual and sensitivity outputs; corrected the scenario-specific target field and added the individual marginal-block CSV and regression assertions.
- Regenerated the native spreadsheet charts, policy image and HTML/TXT; clarified the shared horizon, near-target rounding, denominator growth calculation and legal/model limitations. Replaced outdated validation notes. No remote publication performed.

# Revision 7 — approved editorial conclusion

- Replaced the conclusion with the two user-approved paragraphs in the HTML (including clipboard template), TXT and build source. All other article sections and quantitative files are unchanged from Rev6 Audited.
- Included the separately prepared native Excel cover chart and its PNG. No external publication performed.
