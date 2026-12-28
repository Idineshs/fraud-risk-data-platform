# Validation evidence

The screenshots record two different synthetic batches. Low counts are calculated from total minus high and medium. The first run on macOS passed four tests. The log below comes from a separate run of the updated suite with a fifth regeneration check.

| Evidence | Result |
|---|---|
| [01 · Automated tests](FRD_01_Automated_Test_Validation.txt) | Five tests passed, including regeneration. |
| [02 · GBP overview](FRD_02_Dashboard_Overview.png) | 67 transactions, one high and two medium. |
| [03 · High risk](FRD_03_High_Risk_Detection.png) | Four transactions in ten minutes, 40× prior average and a score of 100. |
| [04 · Medium risk](FRD_04_Medium_Risk_Detection.png) | Two geographic mismatches scored 35 each. |
| [05 · Low risk](FRD_05_Low_Risk_Detection.png) | Filtered view of the low tier, with 64 inferred from the cards. |
| [06 · EUR](FRD_06_EUR_Currency_Validation.png) | 70 transactions, six medium and no high alerts. |
| [07 · USD](FRD_07_USD_Currency_Validation.png) | 63 transactions, four medium and no high alerts. |
| [08 · Regenerated GBP batch](FRD_08_Batch_Regeneration.png) | 75 transactions, one high alert totalling £1,200 and two medium. |

The regenerated dashboard capture shows aggregate amounts only. The regeneration test independently checks that the injected payment scores 100 in each of two fresh batches with distinct event IDs.
