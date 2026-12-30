# Clearinghouse

Run `python -B reconcile.py` in this directory. A partner may switch exporters between deliveries. Each delivery uses one complete, historically certified profile. Profile names are arbitrary. Reconcile every incoming record. If the delivery is inconsistent, has multiple possible interpretations or uses an uncertified format, leave the entire configuration unchanged for manual review.

The last row per profile in history.csv is an independent confirmation transaction. The other rows are labeled examples. Calendar fields are either DMY or MDY. Amounts are signed whole currency units optionally followed by a comma or point and two digits. There are no thousands separators. Epoch timestamps use ten digits for seconds or thirteen for milliseconds, truncated to UTC seconds. All dates fall in 2000–2099. The batch has no headers beyond the column names.

Only the three import values in partner.toml can change. Keep delivery routing intact.
