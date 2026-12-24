# MB-330 Explained: Last Call Before 1 February 2027

MB-330 Exam Prep, a standalone last-call episode. The deadline in Learn's words, what a January pass gives you, whether to sit it now or wait for AB-330, exam day, the five areas and their 101 skill lines (outline as of 21 October 2026), one set of last-call rules per area, a plan for the days you have left, and the successor.

- **Series page:** [MB-330 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-330

## Goal

Decide whether to sit MB-330 before it retires, book it with enough room for a retake, and spend the remaining days on the rules that cost the most points.

## Prerequisites

- You have already prepared for MB-330 (this is a review, not a course).

## Tasks

1. Read the [retirement list](https://learn.microsoft.com/credentials/support/retired-certification-exams) and [credential retirement](https://learn.microsoft.com/credentials/support/credential-retirement): MB-330 retires on 1 February 2027 at 11:59 PM Central Standard Time.
2. Decide: sit it if you've prepared and need it this year, or if partner credit counts for your company; wait for AB-330 if you're starting from zero.
3. Book with the retake maths in mind ([retake policy](https://learn.microsoft.com/credentials/support/retake-policy), [reschedule and cancellation](https://learn.microsoft.com/credentials/support/reschedule-and-cancellation-policy)): first attempt by 31 January for one retake, by about 17 January for two.
4. Open the [study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-330): check that the outline is still the one of 21 October 2026, and split your remaining days by the weights in the [series page](../../#the-five-areas).
5. Review the last-call rules, one area at a time, each against its Learn page:
   - **Products:** a batch dimension above location means the order fixes the batch; FEFO and disposition codes need it above ([reservations](https://learn.microsoft.com/dynamics365/supply-chain/warehousing/reservations-in-warehouse-management)); activate standard cost prices before receipts ([costing versions](https://learn.microsoft.com/dynamics365/supply-chain/cost-management/costing-versions)); approve, then activate BOM versions, with no overlaps ([BOMs](https://learn.microsoft.com/dynamics365/supply-chain/production-control/bill-of-material-bom)).
   - **Inventory, quality, assets:** inventory close applies to every model except moving average ([inventory close](https://learn.microsoft.com/dynamics365/supply-chain/cost-management/inventory-close)); a quality order on product receipt with execution *After*, and an open quality order blocks the quantity ([quality associations](https://learn.microsoft.com/dynamics365/supply-chain/inventory/quality-associations)); maintenance plans lead to schedule lines and then work orders ([preventive maintenance](https://learn.microsoft.com/dynamics365/supply-chain/asset-management/preventive-maintenance/preventive-maintenance)).
   - **Procurement and landed cost:** consignment uses an ownership change journal; outbound consignment isn't supported out of the box ([consignment](https://learn.microsoft.com/dynamics365/supply-chain/inventory/tasks/change-ownership-consignment-inventory-based-production-demand)); landed cost uses goods-in-transit warehouses, transportation management doesn't ([landed cost vs TMS](https://learn.microsoft.com/dynamics365/supply-chain/landed-cost/landed-cost-vs-tms)).
   - **Warehouse:** the work template decides WHAT work, the location directive WHERE; *restrict by unit* works only for pick directives ([work templates and location directives](https://learn.microsoft.com/dynamics365/supply-chain/warehousing/control-work-templates-location-directives), [create a location directive](https://learn.microsoft.com/dynamics365/supply-chain/warehousing/create-location-directive)); with license plate tracking every move needs a license plate; never sign in to devices with admin accounts ([mobile app](https://learn.microsoft.com/dynamics365/supply-chain/supply-chain-management-mobile-app/install-configure-mobile-app)).
   - **Master planning:** min/max order = maximum minus predicted on hand; keep negative days below the lead time ([coverage settings](https://learn.microsoft.com/dynamics365/supply-chain/master-planning/coverage-settings)); approved planned orders survive later runs ([planned orders](https://learn.microsoft.com/dynamics365/supply-chain/master-planning/planned-orders)); a blank lifecycle state counts as active for planning ([product lifecycle state](https://learn.microsoft.com/dynamics365/supply-chain/master-planning/planning-optimization/product-lifecycle-state)).
6. Take the practice assessment early, then study only the lines you got wrong.
7. If you wait instead: read the [AB-330 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-330), the [new certification](https://learn.microsoft.com/credentials/certifications/supply-chain-management-ai-consultant-associate/) and [about beta exams](https://learn.microsoft.com/credentials/support/about-beta-exams).

## Checks

- The recap, from memory: MB-330 retires 1 February 2027, 11:59 PM CST; a pass is valid 12 months with no renewal after retirement; there's one outline, as of 21 October 2026; book the first attempt by about 17 January to keep two retakes.
- For each of the five areas, you can state its last-call rules without notes.

## Microsoft Learn pages used

All the pages linked above, plus the [certification page](https://learn.microsoft.com/credentials/certifications/d365-functional-consultant-supply-chain-management/), the [expiration policy](https://learn.microsoft.com/credentials/support/credential-expiration-policy), [exam duration and experience](https://learn.microsoft.com/credentials/support/exam-duration-exam-experience), the [certification FAQ](https://learn.microsoft.com/credentials/certifications/frequently-asked-questions), [MB-300 (retired)](https://learn.microsoft.com/credentials/certifications/exams/mb-300/), [master plans](https://learn.microsoft.com/dynamics365/supply-chain/master-planning/master-plans), the [course MB-330T00](https://learn.microsoft.com/training/courses/mb-330t00), [retired courses](https://learn.microsoft.com/credentials/certifications/retired-courses), [admin trials](https://learn.microsoft.com/power-platform/admin/unified-experience/admin-trials), [unified environment types](https://learn.microsoft.com/power-platform/admin/unified-experience/unified-environment-types-and-templates), [trial environments](https://learn.microsoft.com/power-platform/admin/trial-environments), [backup and restore](https://learn.microsoft.com/power-platform/admin/backup-restore-environments) and [Exam AB-100](https://learn.microsoft.com/credentials/certifications/exams/ab-100/). Checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. No real exam questions.
