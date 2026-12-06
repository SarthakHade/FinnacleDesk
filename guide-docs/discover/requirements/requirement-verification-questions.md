# Requirements Verification Questions: Module 3a

## Question 1: Empty input validation approach

The tool must accept no inputs. How should the Pydantic input model be structured?

- **A. An empty BaseModel class with no fields**
- B. A BaseModel with optional fields that default to None
- C. No Pydantic model at all, rely on function signature only
- D. Other (please describe)

**Recommended:** A. An empty BaseModel class with no fields makes the intent explicit and ensures validation still runs.

[Answer]:A

---

## Question 2: Error message when asker is missing

When a call comes with no asker_id in the request's meta, what should the error message say?

- **A. "No asker_id found in request meta"**
- B. "Unauthorized: missing authentication"
- C. "Internal error: asker unknown"
- D. Other (please describe)

**Recommended:** A. Clear and specific error that identifies exactly what is missing, helpful for debugging.

[Answer]:A

---

## Question 3: Return format for no matching claims

When the asker is known but has no claims (like employee E999 in the test), what should the tool return?

- **A. An empty JSON array `[]`**
- B. A JSON object with a message: `{"message": "No claims found"}`
- C. Raise an error
- D. Other (please describe)

**Recommended:** A. An empty array is consistent with "returns a list of claims" and simplest for the AI model to handle.

[Answer]:A

---

## Question 4: Date field format in returned claims

The expense_claims.csv stores dates. How should dates appear in the JSON returned to the AI model?

- **A. As strings in YYYY-MM-DD format (ISO 8601 date), for example "2026-12-07"**
- B. As ISO 8601 datetime strings with time, for example "2026-12-07T00:00:00Z"
- C. As Unix timestamps
- D. Other (please describe)

**Recommended:** A. The requirement says "dates as YYYY-MM-DD", which is unambiguous for dates without times.

[Answer]:A

---

## Question 5: Currency field description

The requirement says amounts are in rupees. Should the tool's description specify the currency?

- **A. Yes, state "amount: the expense amount in rupees"**
- B. No, just say "amount: the expense amount"
- C. Include currency symbol in the description: "amount in ₹"
- D. Other (please describe)

**Recommended:** A. Explicit currency helps the AI model give accurate answers to employees' questions about their claims.

[Answer]:A

---

## Question 6: Logging level for tool calls

The pattern in search_handbook logs at INFO level. Should get_my_expense_claims do the same?

- **A. Yes, log at INFO level with the asker_id**
- B. Log at DEBUG level instead
- C. Don't log tool calls at all
- D. Other (please describe)

**Recommended:** A. Consistency with the existing pattern, and INFO-level logging helps track which employees are using the tool.

[Answer]:A

---

## Assumptions

1. **CSV reading:** We'll use Python's csv.DictReader to read expense_claims.csv, which is the simplest approach for this small dataset.

2. **Sorting:** "Newest first" means sorting by submitted_on date in descending order, which makes sense for showing recent claims first.

3. **Field mapping:** All fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) will be included in the JSON, since the test checks for 8 specific fields.

4. **Case sensitivity:** Employee IDs are case-sensitive (E012 is different from e012).

5. **Data location:** The expense_claims.csv file is in the data/ folder relative to the project root, same as the existing pattern would use.
