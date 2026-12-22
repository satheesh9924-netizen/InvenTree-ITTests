# UI manual test cases: Part revisions

Source, and the only one used: https://docs.inventree.org/en/stable/part/revision/

- **Expected result:** taken from the page text and its three screenshots. **Verify** means the page does not state the behaviour, so the result must be observed on a running instance.
- **Basis:** the page section behind the case. For Verify cases, it says what the page leaves open.
- **Priority:** P1 core flow or stated restriction; P2 important; P3 lower.
- **Common preconditions:** logged in as a user who can create and edit parts; settings at their defaults (Part Revisions = True, Assembly Revision Only = False) unless the case says otherwise.
- **"Duplicate Part form for X"** means: open the detail page of X, open the part actions menu (three vertical dots, top right), select Duplicate Part.

## UI-REV-01 to 07: Create and navigate

| ID | Title | Preconditions | Steps | Expected result | Type | Priority | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-REV-01 | Create a revision with Duplicate Part | Part A exists; it is not a template and has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A<br>3. Set Revision to "B"<br>4. Press Submit | The new part is created; the browser is redirected to it; its Part Details show Revision of = A and Revision = B | Positive | P1 | Create a Revision, and its screenshots |
| UI-REV-02 | Data referring to the original is unaffected | Part A has a stock item, a build order and a purchase order | 1. Note the entries that refer to A<br>2. Create revision "B" of A<br>3. Reopen each noted entry | Every entry still refers to A and is unchanged | Positive | P1 | Part Revisions |
| UI-REV-03 | A revision is a part in its own right | Part A has revision "B" | 1. Open revision B<br>2. Add a stock item, a parameter and a bill of materials line to B<br>3. Open A and check its stock, parameters and bill of materials | The new entries appear on B only; A is unchanged | Positive | P2 | Revisions are Parts |
| UI-REV-04 | Create a revision of a variant part | Template T has variant V | 1. Open the Duplicate Part form for V<br>2. Set Revision Of to V<br>3. Set Revision to "B"<br>4. Leave Variant Of as T<br>5. Press Submit | The revision is created, has Revision of = V and Variant of = T | Positive | P1 | Revision Restrictions: Template Revisions, Template References |
| UI-REV-05 | Navigate between revisions | Part A has revisions "B" and "C" | 1. Open A<br>2. Open the Select Part Revision drop-down at the top of the page<br>3. Select C<br>4. Use the drop-down on C to select A | The drop-down is visible and lists the original as well as the revisions; the page of the selected part opens each time | Positive | P1 | Revision Navigation, and its screenshot |
| UI-REV-06 | Same revision code on different parts | Part A has revision "B"; part X has no revisions | 1. Open the Duplicate Part form for X<br>2. Set Revision Of to X<br>3. Set Revision to "B"<br>4. Press Submit | The revision is created; codes need to be unique only among revisions of a given part | Positive | P2 | Revision Restrictions: Unique Revisions |
| UI-REV-07 | Create a revision of an assembly when Assembly Revision Only is on | Assembly Revision Only = True; part S is an assembly | 1. Open the Duplicate Part form for S<br>2. Set Revision Of to S and Revision to "B"<br>3. Press Submit | The revision is created and linked to S | Positive | P2 | Revision Settings |

## UI-REV-08 to 20: Constraints and negative scenarios

| ID | Title | Preconditions | Steps | Expected result | Type | Priority | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-REV-08 | Part set as a revision of itself | Part A exists | 1. Open the edit form for A<br>2. Try to set Revision Of to A<br>3. If it can be selected, press Submit | Not allowed; A is not saved as a revision of itself | Negative | P1 | Revision Restrictions: Circular References |
| UI-REV-09 | Indirect circular reference between two parts | Part B is a revision of part A | 1. Open the edit form for A<br>2. Try to set Revision Of to B<br>3. If it can be selected, press Submit | Verify | Negative | P1 | Not stated: the page covers only a part being a revision of itself |
| UI-REV-10 | Duplicate revision code on the same part | Part A has revision "B" | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A<br>3. Set Revision to "B"<br>4. Press Submit | Not allowed; no second revision "B" of A is created | Negative | P1 | Revision Restrictions: Unique Revisions |
| UI-REV-11 | Change a revision code to one already used | Part A has revisions "B" and "C" | 1. Open the edit form for C<br>2. Change Revision to "B"<br>3. Press Submit | Not allowed; A does not end up with two revisions "B" | Negative | P2 | Revision Restrictions: Unique Revisions |
| UI-REV-12 | Revision code equal to the original part's own code | Part A has Revision "A" and no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A<br>3. Set Revision to "A"<br>4. Press Submit | Verify | Negative | P2 | Not stated: whether the original's own code counts for uniqueness |
| UI-REV-13 | Create a revision of a template part | Part T is a template | 1. Open the Duplicate Part form for T<br>2. Try to set Revision Of to T<br>3. If it can be selected, set Revision to "B" and press Submit | Not allowed; no revision of T is created | Negative | P1 | Revision Restrictions: Template Revisions |
| UI-REV-14 | Turn a part that has revisions into a template | Part A has revision "B" | 1. Open the edit form for A<br>2. Mark A as a template<br>3. Press Submit | Verify | Negative | P2 | Not stated: the page bars template revisions but does not describe converting a part later |
| UI-REV-15 | Revision of a variant pointing to a different template | Templates T1 and T2 exist; V is a variant of T1 | 1. Open the Duplicate Part form for V<br>2. Set Revision Of to V and Revision to "B"<br>3. Change Variant Of to T2<br>4. Press Submit | Not allowed; the revision must point to T1, the same template as V | Negative | P1 | Revision Restrictions: Template References |
| UI-REV-16 | Revision of a variant with no template | V is a variant of template T | 1. Open the Duplicate Part form for V<br>2. Set Revision Of to V and Revision to "B"<br>3. Clear Variant Of<br>4. Press Submit | Not allowed; the revision must point to T, the same template as V | Negative | P2 | Revision Restrictions: Template References |
| UI-REV-17 | Create a revision of a revision | Part B is a revision of part A | 1. Open the Duplicate Part form for B<br>2. Set Revision Of to B<br>3. Set Revision to "C"<br>4. Press Submit | Verify | Negative | P1 | Not stated: the page neither allows nor forbids it |
| UI-REV-18 | Create a revision of a non-assembly when Assembly Revision Only is on | Assembly Revision Only = True; part A is not an assembly | 1. Open the Duplicate Part form for A<br>2. Try to set Revision Of to A and Revision to "B"<br>3. If possible, press Submit | Not allowed; no revision of A is created | Negative | P1 | Revision Settings |
| UI-REV-19 | Part Revisions setting off | Part Revisions = False; part A exists | 1. Open the Duplicate Part form for A<br>2. Look for the Revision field | The Revision field is not enabled | Negative | P2 | Revision Settings |
| UI-REV-20 | Cancel instead of submitting | Part A has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A and Revision to "B"<br>3. Press Cancel<br>4. Reopen A and look for a revision "B" | Verify | Negative | P3 | Not stated: the screenshot shows a Cancel button, but its effect is not described |

## UI-REV-21 to 30: Boundary scenarios

| ID | Title | Preconditions | Steps | Expected result | Type | Priority | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-REV-21 | Revision selector with no revisions | Part A has no revisions and is not a revision | 1. Open A<br>2. Look for Select Part Revision at the top of the page | The selector is not visible | Boundary | P2 | Revision Navigation |
| UI-REV-22 | Revision selector with exactly one revision | Part A has one revision, "B" | 1. Open B and look for the selector<br>2. Open the drop-down | The selector is visible and lists A and B | Boundary | P2 | Revision Navigation: the screenshot shows the original plus one revision |
| UI-REV-23 | Single-character revision code | Part A has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A and Revision to "1"<br>3. Press Submit | The revision is created with code "1" | Boundary | P3 | Revision Fields: "can be any string value" |
| UI-REV-24 | Revision code with symbols, spaces and unicode | Part A has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A and Revision to "Rev 1.0-β/#2"<br>3. Press Submit | The revision is created with the code as entered | Boundary | P3 | Revision Fields: "can be any string value" |
| UI-REV-25 | Revision Of set, Revision left empty | Part A has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A<br>3. Clear Revision<br>4. Press Submit | Verify | Boundary | P1 | Not stated: whether an empty code is accepted |
| UI-REV-26 | Revision set, Revision Of left empty | Part A exists | 1. Open the Duplicate Part form for A<br>2. Leave Revision Of empty<br>3. Set Revision to "B"<br>4. Press Submit | Verify | Boundary | P2 | Not stated: the outcome of filling in only Revision |
| UI-REV-27 | Codes that differ only by letter case | Part A has revision "B" | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A and Revision to "b"<br>3. Press Submit | Verify | Boundary | P2 | Not stated: whether uniqueness is case-sensitive |
| UI-REV-28 | Codes that differ only by surrounding spaces | Part A has revision "B" | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A and Revision to " B "<br>3. Press Submit | Verify | Boundary | P3 | Not stated: whether spaces are trimmed before the uniqueness check |
| UI-REV-29 | Very long revision code | Part A has no revisions | 1. Open the Duplicate Part form for A<br>2. Set Revision Of to A<br>3. Paste a 500-character string into Revision<br>4. Press Submit | Verify | Boundary | P2 | Not stated: the page gives no maximum length |
| UI-REV-30 | Turn on Assembly Revision Only when a non-assembly already has a revision | Assembly Revision Only = False; non-assembly part A has revision "B" | 1. Set Assembly Revision Only to True<br>2. Open A and B<br>3. Check that B is still linked to A | Verify | Boundary | P3 | Not stated: the setting's effect on existing revisions |

## Gaps on the page

- Revision of a revision, and circular references through more than one part, are not addressed.
- No error message wording is given, so rejection cases check only that the change is not saved. Record the message seen.
- The page describes creating a revision through Duplicate Part only. It does not describe an edit form, which UI-REV-08, 09, 11 and 14 rely on.
- The text names the form "Duplicate Part", but the screenshot titles it "Add Part". Record the title seen.
- Empty codes, maximum length, letter case and trimming are not specified.
