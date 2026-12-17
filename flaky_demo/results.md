# Flaky-test demonstration results

Command: `python flaky_demo/run_flaky_demo.py 10` (seed = run number).

| Version | Seed | Execution order | Outcome | Failing tests |
|---|---|---|---|---|
| before | 1 | place_order -> ship_order -> full_stock_is_available | 1 failed, 2 passed | test_full_stock_is_available |
| before | 2 | place_order -> ship_order -> full_stock_is_available | 1 failed, 2 passed | test_full_stock_is_available |
| before | 3 | place_order -> ship_order -> full_stock_is_available | 1 failed, 2 passed | test_full_stock_is_available |
| before | 4 | ship_order -> place_order -> full_stock_is_available | 2 failed, 1 passed | test_ship_order, test_full_stock_is_available |
| before | 5 | full_stock_is_available -> place_order -> ship_order | 3 passed | - |
| before | 6 | place_order -> full_stock_is_available -> ship_order | 1 failed, 2 passed | test_full_stock_is_available |
| before | 7 | ship_order -> full_stock_is_available -> place_order | 1 failed, 2 passed | test_ship_order |
| before | 8 | ship_order -> place_order -> full_stock_is_available | 2 failed, 1 passed | test_ship_order, test_full_stock_is_available |
| before | 9 | full_stock_is_available -> ship_order -> place_order | 1 failed, 2 passed | test_ship_order |
| before | 10 | place_order -> full_stock_is_available -> ship_order | 1 failed, 2 passed | test_full_stock_is_available |
| after | 1 | place_order -> ship_order -> full_stock_is_available | 3 passed | - |
| after | 2 | place_order -> ship_order -> full_stock_is_available | 3 passed | - |
| after | 3 | place_order -> ship_order -> full_stock_is_available | 3 passed | - |
| after | 4 | ship_order -> place_order -> full_stock_is_available | 3 passed | - |
| after | 5 | full_stock_is_available -> place_order -> ship_order | 3 passed | - |
| after | 6 | place_order -> full_stock_is_available -> ship_order | 3 passed | - |
| after | 7 | ship_order -> full_stock_is_available -> place_order | 3 passed | - |
| after | 8 | ship_order -> place_order -> full_stock_is_available | 3 passed | - |
| after | 9 | full_stock_is_available -> ship_order -> place_order | 3 passed | - |
| after | 10 | place_order -> full_stock_is_available -> ship_order | 3 passed | - |

Runs with at least one failure: before 9/10, after 0/10.
