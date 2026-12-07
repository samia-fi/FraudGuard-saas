\# FraudGuard AI – Automated Tests



\## 1. Introduction



This document describes the automated tests performed on the FraudGuard AI inference service.



The tests use Pytest to verify the behavior of the prediction system.



\## 2. Test Execution



Tests are executed from the root directory of the project using:



```powershell

python -m pytest -v

```



\## 3. Tested Scenarios



Eight automated tests are performed:



| Test | Description |

|---|---|

| Valid transaction | Checks prediction with valid input data. |

| Missing features | Verifies that missing required features are detected. |

| Infinite values | Checks rejection of infinite numerical values. |

| NaN values | Checks rejection of missing numerical values. |

| Threshold configuration | Verifies the decision thresholds. |

| ACCEPT decision | Checks the low-risk decision. |

| REVIEW decision | Checks the intermediate-risk decision. |

| REFUSE decision | Checks the high-risk decision. |



\## 4. Test Results



The latest test execution produced the following result:



\- Total tests: 8

\- Passed: 8

\- Failed: 0

\- Execution time: 1.93 seconds



All eight tests passed successfully.



\## 5. Conclusion



The automated tests verify important aspects of the AI inference service, including input validation, probability thresholds, and transaction classification.



These tests help ensure that the implemented prediction logic behaves as expected for the tested scenarios.

