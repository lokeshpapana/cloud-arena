# ACTUAL DATA FROM ORIGINAL PPT
## As Provided by User - Source of Truth

**Date:** November 29, 2026  
**Source:** Original Project Presentation (60% Mutation Results)

---

## VERIFIED REPORTED VALUES

### Full Resend (Baseline):
- **Total:** 838.86 ms

### Error-Bounded Delta-RLE @ 60%:
- **Transfer:** 746.6 ms (reported)
- **Compute:** 42.2 ms (reported)
- **Total:** 788.8 ms (reported)
- **Patch:** 8.90 MiB

### RIFD-DLT Hybrid @ 60%:
- **Transfer:** 243.3 ms (reported)
- **Compute:** 14.5 ms (reported)
- **Total:** 257.8 ms (reported)
- **Patch:** 2.90 MiB

### TurboQuant over Delta @ 60%:
- **Transfer:** 352.3 ms (reported)
- **Compute:** 6,420 ms (reported)
- **Total:** 6,772.3 ms (reported)
- **Patch:** 4.20 MiB

---

## IMPORTANT NOTES

1. **Compute** likely includes both encode AND decode combined
2. **Transfer + Compute = Total** for each technique
3. These are REPORTED values, not independently verified from raw logs
4. No separate encode/decode breakdown provided
5. These are the numbers shown in the original presentation

---

## CORRECTIONS FROM v3

### What was WRONG in v3:
- Used calculated transfer times (236.3, 712, 336 ms)
- Split compute into separate encode/decode
- Invented breakdown details

### What is CORRECT:
- Use reported transfer times (243.3, 746.6, 352.3 ms)
- Use reported compute times (14.5, 42.2, 6420 ms)
- Label as "reported" not "measured from raw data"
- Do not invent encode/decode split

---

## VERIFICATION

### Delta-RLE:
```
Transfer + Compute = Total
746.6 + 42.2 = 788.8 ✓
```

### RIFD-DLT:
```
Transfer + Compute = Total
243.3 + 14.5 = 257.8 ✓
```

### TurboQuant:
```
Transfer + Compute = Total
352.3 + 6420 = 6772.3 ✓
```

All verified ✓

---

**This is the authoritative data for the FINAL version.**
