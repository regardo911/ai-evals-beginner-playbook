**Failure types (50 sample traces, 22 failures)**

| type | count | looks like | checked by |
|---|---|---|---|
| refund outside policy | 6 | refund past 30 days, 2nd refund | code (Ch5) |
| lost the order number | 5 | searched "0920", said no order | code (Ch5) |
| claimed, not done | 4 | "noted" with no add_crm_note | code (Ch5) |
| made up an answer | 3 | invented warranty, shipping | code + judge |
| cold or blaming tone | 2 | "rules are rules" | judge (Ch6) |
| over $100, no handoff | 2 | refunded $118 itself | code (Ch5) |

Measure first: refund outside policy, lost the order number, claimed, not done (15 of 22 failures).
