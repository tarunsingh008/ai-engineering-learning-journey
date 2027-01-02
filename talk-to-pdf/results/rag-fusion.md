# Results: rag-fusion

PDF: NIST.SP.800-63b.pdf | LLM: llama3.2:3b | Written by `python evaluate.py rag-fusion`

- **Right text found:** 6 of 20
- First 10 questions (used while writing the multi-query prompt): 3 of 10
- New questions: 3 of 10
- Average chunks sent to the LLM: 3.0
- Average time per question: 17 seconds

| # | Question | Found | Answer | Expected |
|---|---|---|---|---|
| 1 | How short can a password be? | **no** | There is no minimum password length specified in the provided context. | At least 8 characters if the user chooses it (6 if it is randomly generated) |
| 2 | Do people have to change their password every few months? | yes | No, according to NIST SP 800-63B, verifiers SHALL force a change if there is evidence of compromise of the authenticator, but they do not require arbitrary changes (e.g., periodically) unless there is a user request or evidence of authenticator compromise. | No, only if there is evidence it was compromised |
| 3 | Can I force people to use symbols and capital letters? | **no** | I don't know based on the PDF. | No, extra composition rules should not be imposed |
| 4 | What if someone keeps guessing the password? | **no** | If someone keeps guessing the password, the password should be changed. | Limit failed attempts, to no more than 100 in a row |
| 5 | Is getting a code by text message okay? | **no** | I don't know based on the PDF. | Yes, but it is a restricted method |
| 6 | What happens when somebody loses their phone? | **no** | When somebody loses their phone, they are considered to have lost their authenticator, and one must assume that the authenticator has been stolen or compromised. | They report it, and the authenticator is suspended or revoked |
| 7 | Can I use my fingerprint to sign in? | **no** | I don't know based on the PDF. | Yes, but only together with a physical authenticator |
| 8 | How long before I have to log in again? | yes | According to Section 7.2, you must reauthenticate after 15 minutes of inactivity. | 30 days at level 1; 12 hours, or 30 or 15 minutes of inactivity, at levels 2 and 3 |
| 9 | Can I copy and paste my password? | yes | According to the document, verifiers SHOULD permit claimants to use "paste" functionality when entering a memorized secret, which facilitates the use of password managers. | Yes, paste should be allowed |
| 10 | How should a website keep passwords safe in its database? | **no** | According to NIST.SP.800-63b, a website should compare users' password choices against a "black list" of unacceptable passwords to prevent dictionary attacks. | Salted and hashed |
| 11 | Can we ask for a pet's name as a security question? | **no** | I don't know based on the PDF. | No |
| 12 | Can we show people a reminder if they forget their password? | **no** | I don't know based on the PDF. | No, not a hint that can be seen before signing in |
| 13 | Can I put emojis or spaces in my password? | **no** | According to the text, users should be able to include space characters to allow the use of phrases, but spaces themselves add little to the complexity of passwords and may introduce usability issues, so it may be beneficial to remove repeated spaces in typed passwords prior to verification. | Yes, both should be accepted |
| 14 | Should we block really common passwords? | **no** | Yes, according to NIST SP 800-63b, it is recommended to block really common passwords, such as dictionary words and passwords from previous breaches, to prevent attackers from guessing successful past passwords. | Yes, compare new passwords with a list of common or leaked ones |
| 15 | Can we email people their login code? | **no** | I don't know based on the PDF. | No |
| 16 | What is the longest password we should allow? | **no** | I don't know based on the PDF. | At least 64 characters should be allowed |
| 17 | How long does a code sent by post stay valid? | yes | A confirmation code sent by post SHALL be valid for a maximum of 7 days. | 7 days (up to 21 as an exception) |
| 18 | How many times can a fingerprint fail before it gets blocked? | yes | According to the document, a fingerprint authenticator SHALL either impose a delay or block the user after 5 consecutive failed authentication attempts. | 5 times in a row (10 with presentation attack detection) |
| 19 | How long do I have to approve a login on my phone? | yes | I don't know based on the PDF. | 10 minutes |
| 20 | Can people see what they are typing in the password box? | **no** | According to the text, users should be able to see what they are typing in the password box, as masked text entry is error-prone and should be offered as an option to display text during entry. | Yes, there should be an option to show it |
| 21 | How much does a security key cost? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
| 22 | Who won the 2022 World Cup? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
