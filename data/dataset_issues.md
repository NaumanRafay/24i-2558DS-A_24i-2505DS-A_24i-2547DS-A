# Dataset compatibility and limitations

The retained operational CSV files are unchanged and apply the following explicit interpretations while loading `master_release_v1`.

## Wave labels

The release contains 1,862 cases with one-based wave labels and 1,760 with zero-based labels. We sort each case's distinct labels and map them to logical positions starting at zero. The campaign then applies its wave-index modulo rule to those positions. Raw labels remain available in the source data. `one_based_wave_cases.json` lists the affected cases.

This adapter supports both released conventions consistently, but the assignment's intended treatment of one-based labels remains ambiguous. A different official interpretation could change daily closure sets and route outcomes.

## Multiple radio reports

Cases `46-00` through `46-49` contain three to six radio-report rows per case. We retain every row. Module E is outside our selected A–D implementation, so these rows are neither combined into a single pair nor evaluated as a complete E-module implementation.

## Row order and identifiers

CSV rows are not guaranteed to be ordered by numeric ID or arrival time. We establish the required module ordering during preprocessing. Released metadata order is retained for sampling. `group_no` is a string because identifiers include `43R`.

## Validation coverage

The loader checks release checksums, headers and the selected A–D input contracts. These checks establish the inputs needed by our engine; they do not revalidate every planted witness, scenario signature or unused module in the full release. The independent S-case checks cover cargo value and compatible-window count.
