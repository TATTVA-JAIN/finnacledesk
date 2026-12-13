# Requirement Verification Questions - Module 2

## Assumptions

Based on the code, tests, and handbook, I am making these assumptions:

1. **Handbook structure**: Each rule starts with a heading that matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` (e.g., `### **FIN-001 Meals**`). The heading itself is not part of the rule's text; the text starts after the heading and runs until the next heading (or end of file).

2. **Score normalization**: Chroma returns cosine distances. Since cosine distance is always non-negative and typically between 0 and 2 (for normalized vectors, it's 0 to 2), the score formula `1 - distance` will give us values in the range -1 to 1. I'll clamp it to [0, 1] to ensure scores never go negative.

3. **Rule ID extraction**: When finding rule IDs in the reply, I'll use the given `RULE_ID` pattern (`[A-Z]+-\d{3}`) to find all matches, then filter to keep only those that appear in the passages, preserving the order they first appear in the reply.

4. **Full content format**: Each rule's `full_content` field (what gets embedded) is exactly `"{rule_id} {title}\n\n{text}"`, putting the ID and title on the first line, then a blank line, then the rule's text.

5. **Passage metadata**: The search will return passages with all the metadata fields that build_index.py stored: rule_id, title, text, and source.

## Questions

### Question 1: Handling edge cases in rule splitting
If the handbook has text before the first rule heading (like the introduction in the saved handbook), should that text be:

A. **Ignored completely** (skip it, return only the 12 rules) ✓ RECOMMENDED  
B. Created as a special "preamble" rule with ID "INTRO"  
C. Appended to the first real rule  
D. Other (please describe)

**Why A**: The tests expect exactly 12 rules, and the introduction isn't referenced by a rule ID. Ignoring it keeps the index focused on searchable rules.

[Answer]: A

---

### Question 2: Rule text extraction boundaries
When extracting a rule's text (the content between its heading and the next heading), should I:

A. **Take the text as-is, only trimming whitespace at the start and end** ✓ RECOMMENDED  
B. Also strip any leading/trailing blank lines or multiple consecutive blank lines inside the text  
C. Keep absolutely everything including leading/trailing newlines  
D. Other (please describe)

**Why A**: The test checks that FIN-001's text contains "2,500", which means we need the actual content. Trimming whitespace is standard and makes the text clean for embedding, but we preserve the structure inside.

[Answer]: A

---

### Question 3: Score clamping approach
When converting Chroma's distance to a score, if the formula `1 - distance` gives a negative value or a value above 1, should I:

A. **Clamp to [0, 1] using `max(0, min(1, score))`** ✓ RECOMMENDED  
B. Use absolute value then clamp: `max(0, min(1, abs(1 - distance)))`  
C. Leave it as-is (could be negative or > 1)  
D. Other (please describe)

**Why A**: The requirement says "score from 0 to 1", so clamping is correct. The simple clamp handles both boundaries. Negative scores would indicate something very dissimilar (distance > 1), which we represent as 0.

[Answer]:A 

---

### Question 4: Multiple mentions of the same rule ID in the reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also see FIN-001 for Y."), should `found_rule_ids()` return:

A. **The ID only once, in the position of its first mention** ✓ RECOMMENDED  
B. The ID multiple times (once per mention)  
C. The ID once, in the position of its last mention  
D. Other (please describe)

**Why A**: The requirement says "in the order the reply first names them", which implies each ID appears once, at its first occurrence. This also matches how citations are typically shown (one source per rule, not duplicated).

[Answer]: A

---

### Question 5: Case sensitivity in rule ID extraction
When searching for rule IDs in the reply, should the matching be:

A. **Case-sensitive (only match exactly `[A-Z]+-\d{3}`)** ✓ RECOMMENDED  
B. Case-insensitive (also match "fin-001" or "Fin-001")  
C. Case-insensitive but normalize to uppercase for comparison  
D. Other (please describe)

**Why A**: The given `RULE_ID` regex uses `[A-Z]+` (uppercase only), and the handbook uses uppercase rule IDs. Gemini will likely return uppercase IDs if that's what we give it in the context.

[Answer]: A

---

### Question 6: What if the search finds zero passages?
In `search()`, if the collection has no documents or Chroma returns an empty result, should I:

A. **Return an empty list `[]`** ✓ RECOMMENDED  
B. Raise an exception  
C. Return a list with a placeholder passage indicating no results  
D. Other (please describe)

**Why A**: The handler already handles the case where `passages` is empty (it doesn't search if the index doesn't exist, and it handles empty passage lists gracefully). Returning an empty list is the simplest and most Pythonic approach.

[Answer]: A

---

