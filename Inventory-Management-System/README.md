# Inventory Management System · Stock Ledger

An inventory demo for a small electronics shop in Kabul. The shop starts with 52 items across five products. Two products are already at or below their reorder threshold.

## Try the example

Open index.html locally. Try issuing eight wireless mice. The first request fails because there are only seven. Receive eight, then issue eight. The balance returns to seven and both successful movements remain visible until reset.

The browser example simulates the rules in memory. It runs independently of the persistent SQLite implementation below.

## Run locally

Use Python 3.10+ with SQLite 3.37+ and no external packages. Run these commands from the repository directory.

    python -m unittest -v
    python ledger.py demo
    python ledger.py post MS-02 -2 order-100
    python ledger.py
    python api.py

The CLI and local server share stock.db. Repeating the demo command preserves existing transactions. Each posting needs a fresh reference. Correct errors by posting an opposite movement with its own reference.

## API example in PowerShell

In a second window, enter the temporary token printed by api.py.

    $token = Read-Host 'Local session token'
    $headers = @{ Authorization = "Bearer $token" }
    $url = 'http://127.0.0.1:8765'
    Invoke-RestMethod "$url/inventory" -Headers $headers
    $body = @{sku='MS-02';delta=5;reference='shipment-100'} | ConvertTo-Json
    Invoke-RestMethod "$url/movements" -Method Post -Headers $headers -ContentType 'application/json' -Body $body

The server returns 201 for a new movement, 400 for invalid input, 401 for missing or incorrect credentials and 409 for a database conflict. Use only on localhost with sample data. The demo has no production identity or deployment layer.

## Database decisions

- Movement history is the source of the balance. A receipt is positive and an issue is negative.
- SQLite serializes writes and the insert trigger checks stock within the write. A unique reference rejects repeated submissions.
- The covering index on SKU and quantity supports balance lookups. Run reports.sql in an SQLite client against stock.db to see the query plan, running balances and reorder quantities.
- Value uses current whole-AFN catalogue prices. It does not calculate accounting cost or profit.
- For a larger dataset, benchmark the per-product sum before deciding whether to maintain a separate balance table.

AI-assisted portfolio example with fictional data. No employer source code or customer records are included.
