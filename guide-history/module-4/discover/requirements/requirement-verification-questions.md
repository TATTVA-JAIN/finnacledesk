# Module 4: Requirements Verification Questions

## Question 1: Ordering of rule checks
When multiple rules fail (for example, a claim that is both a duplicate AND past the deadline), which rule's refusal should decide_claim report?

**Options:**
- A) The first rule that fails (FIN-001, then FIN-003, then FIN-008)
- B) The last rule that fails (FIN-008, then FIN-003, then FIN-001)
- C) The most severe rule (duplicates before deadlines before limits)
- D) Report all failed rules
- **E) Duplicates win over deadlines (test: "test_a_duplicate_wins_over_the_deadline") [RECOMMENDED]**

**Reason:** The test file explicitly checks this behavior: a claim that is both duplicate and late should be refused by FIN-008.

[Answer]: E

---

## Question 2: Unknown or missing grade handling
If an employee's grade is not in the meal_limit rules (for example, grade "4" or empty string ""), what should happen?

**Options:**
- A) Use a default limit (e.g., lowest grade limit)
- B) Approve it anyway since we can't check the limit
- **C) Send to manager_review (decided_by = "") [RECOMMENDED]**
- D) Refuse the claim

**Reason:** The docstring says "anything not clearly fine goes to a person, never to approval." Unknown grades can't be validated automatically.

[Answer]: C

---

## Question 3: Exact boundary at 30 days
The rule is "max_age_days = 30". If today is 2026-12-09 and the expense_date is 2026-11-09 (exactly 30 days ago), does it pass or fail?

**Options:**
- **A) Pass - 30 days is within the limit [RECOMMENDED]**
- B) Fail - must be strictly less than 30 days
- C) Send to manager review
- D) Other (please describe)

**Reason:** The docstring says "30 days passes, 31 fails" explicitly. The test confirms this: "test_thirty_days_old_passes".

[Answer]: A

---

## Question 4: Vendor normalization details
When comparing vendors for duplicates, "Cafe  Aroma" should match "CAFE AROMA". Should we also handle other variations?

**Options:**
- **A) Only ignore case and collapse multiple spaces to one [RECOMMENDED]**
- B) Also remove punctuation (e.g., "Cafe-Aroma" = "Cafe Aroma")
- C) Also remove common words like "The", "Ltd", "Inc"
- D) Other (please describe)

**Reason:** The docstring specifies exactly this: "ignoring capitals and extra spaces". The test shows "Cafe  Aroma " (with trailing space) matching "CAFE AROMA".

[Answer]: A

---

## Question 5: Check information detail
Each check must include "checked" - what was compared. How detailed should this be?

**Options:**
- **A) Enough to understand what was tested (e.g., "2501 against limit of 2500 for grade 3") [RECOMMENDED]**
- B) Just the values without context (e.g., "2501 vs 2500")
- C) Very detailed with all context (e.g., "Employee E012 grade 3 claimed 2501 which exceeds meal limit of 2500")
- D) Other (please describe)

**Reason:** The test "test_each_check_says_what_was_compared" just verifies that check["checked"] exists and is truthy. Readable detail helps debugging.

[Answer]: A

---

## Assumptions

1. **Date format:** The expense_date in the claim dict arrives as a string in "YYYY-MM-DD" format and needs to be parsed to datetime.date for comparison.

2. **Earlier claims format:** Each item in earlier_claims has at least "vendor" and "expense_date" keys (may have other fields like claim_id, amount, etc. that we ignore).

3. **Amount is numeric:** The claim["amount"] arrives as a number (int or float), not a string.

4. **Grade as string:** The claim["grade"] is a string like "1", "2", "3", or "" (empty string for unknown).

5. **Rule execution order matters:** We check FIN-001 first, then FIN-003, then FIN-008, and all three checks are recorded even if we already know the final decision.

6. **Empty vendor or date:** If vendor or expense_date is missing or empty in the claim, we should handle it gracefully (likely sending to manager_review or treating as not matching any duplicate).
