# Test Report

**Run date:** 2026-12-13

## Automated checks

### Backend

Command run from the repository root:

```powershell
python -m pytest -q
```

**Result:** Passed — 58 tests passed in 20.22 seconds.

Coverage includes authentication and authorization, event creation and search, booking and cancellation behavior, seat availability, app health, and configured CORS behavior.

### Frontend

Command run from `frontend/`:

```powershell
npm run build
```

**Result:** Passed — Vite 6.4.6 built the production bundle successfully (1,597 modules transformed).

The frontend does not currently define a dedicated automated end-to-end test script. The production build verifies that the React application and Tailwind styles compile and bundle; it is not a substitute for browser-level assertions.

## Manual / end-to-end verification

Manual browser smoke checks during development covered registration/sign-in and responsive layout. The backend test suite verifies the relevant API contracts and authorization behavior.

The checkout-to-pass journey (open simulated checkout, confirm booking, view the `ENCORE PASS`, and print-preview the pass) was not exercised by an automated end-to-end test in this verification run. For release review, manually verify:

1. A logged-in user can open checkout for an available event, review quantity and total, select either demo payment method, and confirm.
2. The booking appears in My bookings with the confirmed status and a **View Pass** action.
3. The pass includes the attendee and event details, booking reference, event code, and barcode; **Print / Save Pass** prints only the pass.
4. Cancelled bookings do not show **View Pass**, and cancellation remains limited to confirmed bookings before event start.

## Summary

| Area | Result |
| --- | --- |
| Backend pytest | Passed — 58 tests |
| Frontend production build | Passed |
| Browser end-to-end checkout/pass | Not automated; manual release check recommended |
