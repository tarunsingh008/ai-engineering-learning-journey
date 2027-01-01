# Results: multi-query

PDF: NIST.SP.800-63b.pdf | LLM: llama3.2:3b | Written by `python evaluate.py multi-query`

- **Right text found:** 8 of 20
- First 10 questions (used while writing the multi-query prompt): 4 of 10
- New questions: 4 of 10
- Average chunks sent to the LLM: 7.6
- Average time per question: 17 seconds

| # | Question | Found | Answer | Expected |
|---|---|---|---|---|
| 1 | How short can a password be? | **no** | According to the document, a password should be at least 8 characters in length. | At least 8 characters if the user chooses it (6 if it is randomly generated) |
| 2 | Do people have to change their password every few months? | yes | No, people do not have to change their password every few months, unless there is a user request or evidence of authenticator compromise. | No, only if there is evidence it was compromised |
| 3 | Can I force people to use symbols and capital letters? | **no** | I don't know based on the PDF. | No, extra composition rules should not be imposed |
| 4 | What if someone keeps guessing the password? | **no** | If someone keeps guessing the password, the verifier may implement additional security controls, such as limiting the number of failed login attempts allowed before account lockout or requiring a CAPTCHA to prevent brute-force attacks. | Limit failed attempts, to no more than 100 in a row |
| 5 | Is getting a code by text message okay? | yes | According to page 46 of the NIST.SP.800-63b.pdf, a confirmation code sent to a postal address of record SHALL be valid for a maximum of 7 days, but MAY be made valid up to 21 days via an exception process. There is no mention of getting a code by text message being okay. | Yes, but it is a restricted method |
| 6 | What happens when somebody loses their phone? | **no** | When somebody loses their phone, the attacker may attempt to guess the memorized secret or use the stolen authenticator to access the account. | They report it, and the authenticator is suspended or revoked |
| 7 | Can I use my fingerprint to sign in? | **no** | I don't know based on the PDF. | Yes, but only together with a physical authenticator |
| 8 | How long before I have to log in again? | yes | At AAL1, reauthentication of the subscriber SHALL be repeated at least once per 30 days during an extended usage session, regardless of user activity. | 30 days at level 1; 12 hours, or 30 or 15 minutes of inactivity, at levels 2 and 3 |
| 9 | Can I copy and paste my password? | yes | Verifiers SHOULD permit claimants to use "paste" functionality when entering a memorized secret, which facilitates the use of password managers. | Yes, paste should be allowed |
| 10 | How should a website keep passwords safe in its database? | **no** | A website should compare user-chosen passwords against a "black list" of unacceptable passwords to prevent dictionary attacks. | Salted and hashed |
| 11 | Can we ask for a pet's name as a security question? | yes | No, verifiers SHALL NOT prompt subscribers to use specific types of information, including the name of their first pet, when choosing memorized secrets. | No |
| 12 | Can we show people a reminder if they forget their password? | **no** | I don't know based on the PDF. | No, not a hint that can be seen before signing in |
| 13 | Can I put emojis or spaces in my password? | **no** | According to the text, users should be able to include space characters to allow the use of phrases, but spaces themselves add little to the complexity of passwords and may introduce usability issues. | Yes, both should be accepted |
| 14 | Should we block really common passwords? | **no** | Yes, according to the document, users' password choices are very predictable, so attackers are likely to guess passwords that have been successful in the past, including dictionary words and passwords from previous breaches. | Yes, compare new passwords with a list of common or leaked ones |
| 15 | Can we email people their login code? | **no** | I don't know based on the PDF. | No |
| 16 | What is the longest password we should allow? | **no** | I don't know based on the PDF. | At least 64 characters should be allowed |
| 17 | How long does a code sent by post stay valid? | yes | A code sent by post SHALL be valid for a maximum of 7 days, but MAY be made valid up to 21 days via an exception process. | 7 days (up to 21 as an exception) |
| 18 | How many times can a fingerprint fail before it gets blocked? | yes | A biometric system SHALL allow no more than 5 consecutive failed authentication attempts. | 5 times in a row (10 with presentation attack detection) |
| 19 | How long do I have to approve a login on my phone? | yes | I don't know based on the PDF. | 10 minutes |
| 20 | Can people see what they are typing in the password box? | **no** | According to the document, users can see what they are typing in the password box, as it is recommended to offer the option to display text during entry, and once a given character is displayed long enough for the user to see, it can be hidden. | Yes, there should be an option to show it |
| 21 | How much does a security key cost? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
| 22 | Who won the 2022 World Cup? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
