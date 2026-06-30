# vendorx-integration

Integration for the **Vendor X** cloud REST API (hybrid solar + battery
inverters). Vendor X exposes a cloud API returning the latest reading per site;
this service polls every onboarded site concurrently, normalizes the
measurements onto AMMP's canonical field model, and forwards them to the raw
data queue.

## Design

- **Async + bounded concurrency.** Sites are polled concurrently with an
  `asyncio.Semaphore` so we don't exhaust the vendor's rate limit.
- **Retry with backoff.** Each request retries with exponential backoff before
  giving up.
- **Config-driven mapping.** `mapping.py` holds a small registry that maps each
  vendor's measurement keys onto canonical fields. Onboarding another vendor is
  a registration, not a code change.
- **Partial payloads.** The mapping layer emits whatever valid fields are
  present, so a device that reports a subset of measurements still yields data.

## Configuration

| Env var                   | Default                       | Description                  |
| ------------------------- | ----------------------------- | ---------------------------- |
| `VENDOR_X_API_TOKEN`      | _(required)_                  | Bearer token for the API     |
| `VENDOR_X_BASE_URL`       | `https://api.vendor-x.com/v1` | API base URL                 |
| `VENDOR_X_MAX_RETRIES`    | `4`                           | Retries per request          |
| `VENDOR_X_BACKOFF`        | `1.0`                         | Base backoff (seconds)       |
| `VENDOR_X_MAX_CONCURRENCY`| `20`                          | Max concurrent requests      |
| `VENDOR_X_TIMEOUT`        | `30`                          | Per-request timeout (seconds)|

## Running

```shell
pip install -r requirements.txt
export VENDOR_X_API_TOKEN=...
python -m vendorx_integration.poller
```

## Tests

```shell
pytest
```
