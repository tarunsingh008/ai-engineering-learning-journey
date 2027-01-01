# Results: normal

PDF: NIST.SP.800-63b.pdf | LLM: llama3.2:3b | Written by `python evaluate.py normal`

- **Right text found:** 7 of 20
- First 10 questions (used while writing the multi-query prompt): 3 of 10
- New questions: 4 of 10
- Average chunks sent to the LLM: 3.0
- Average time per question: 7 seconds

| # | Question | Found | Answer | Expected |
|---|---|---|---|---|
| 1 | How short can a password be? | **no** | I don't know based on the PDF. | At least 8 characters if the user chooses it (6 if it is randomly generated) |
| 2 | Do people have to change their password every few months? | yes | No, according to page 65 of the PDF, NIST does not require that memorized secrets be changed arbitrarily (e.g., periodically) unless there is a user request or evidence of authenticator compromise. | No, only if there is evidence it was compromised |
| 3 | Can I force people to use symbols and capital letters? | **no** | Yes, composition rules can be used to require symbols and capital letters, but this may not necessarily increase password security, as users may respond in predictable ways to such requirements. | No, extra composition rules should not be imposed |
| 4 | What if someone keeps guessing the password? | **no** | If someone keeps guessing the password, the verifier may implement additional security measures, such as limiting the number of incorrect guesses allowed before account lockout. | Limit failed attempts, to no more than 100 in a row |
| 5 | Is getting a code by text message okay? | **no** | I don't know based on the PDF. | Yes, but it is a restricted method |
| 6 | What happens when somebody loses their phone? | **no** | When somebody loses their phone, they are considered to have lost their authenticator, and one must assume that the authenticator has been stolen or compromised by someone that is not the legitimate subscriber of the authenticator. | They report it, and the authenticator is suspended or revoked |
| 7 | Can I use my fingerprint to sign in? | **no** | Based on the context, it is not guaranteed that fingerprint recognition will work, and fingerprint authentication may be difficult for users with degraded fingerprints. | Yes, but only together with a physical authenticator |
| 8 | How long before I have to log in again? | yes | According to the document, you will have to log in again after 30 minutes of inactivity, or 15 minutes of inactivity if you are using a session that requires both authentication factors. | 30 days at level 1; 12 hours, or 30 or 15 minutes of inactivity, at levels 2 and 3 |
| 9 | Can I copy and paste my password? | yes | According to the document, verifiers SHOULD permit claimants to use "paste" functionality when entering a memorized secret, which facilitates the use of password managers. | Yes, paste should be allowed |
| 10 | How should a website keep passwords safe in its database? | **no** | According to NIST.SP.800-63b, a website should compare passwords chosen by users against a "black list" of unacceptable passwords to prevent dictionary attacks. | Salted and hashed |
| 11 | Can we ask for a pet's name as a security question? | yes | No, verifiers SHALL NOT prompt subscribers to use specific types of information, including the name of their first pet, when choosing memorized secrets. | No |
| 12 | Can we show people a reminder if they forget their password? | **no** | I don't know based on the PDF. | No, not a hint that can be seen before signing in |
| 13 | Can I put emojis or spaces in my password? | **no** | According to the text, users should be able to include space characters to allow the use of phrases, but spaces themselves add little to the complexity of passwords and may introduce usability issues. | Yes, both should be accepted |
| 14 | Should we block really common passwords? | **no** | Yes, it is recommended to block really common passwords, as attackers are likely to guess passwords that have been successful in the past, including dictionary words and passwords from previous breaches. | Yes, compare new passwords with a list of common or leaked ones |
| 15 | Can we email people their login code? | **no** | Based on the context, no, confirmation codes sent by means other than physical mail (such as email) SHALL be valid for a maximum of 10 minutes. | No |
| 16 | What is the longest password we should allow? | **no** | I don't know based on the PDF. | At least 64 characters should be allowed |
| 17 | How long does a code sent by post stay valid? | yes | A confirmation code sent by post SHALL be valid for a maximum of 7 days. | 7 days (up to 21 as an exception) |
| 18 | How many times can a fingerprint fail before it gets blocked? | yes | According to the document, if PAD is implemented, the biometric system SHALL allow no more than 10 consecutive failed attempts. | 5 times in a row (10 with presentation attack detection) |
| 19 | How long do I have to approve a login on my phone? | yes | You have 2 minutes to approve a login on your phone. | 10 minutes |
| 20 | Can people see what they are typing in the password box? | **no** | According to page 53 of the PDF, yes, people can see what they are typing in the password box because memorized secrets are obtained by watching keyboard entry. | Yes, there should be an option to show it |
| 21 | How much does a security key cost? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
| 22 | Who won the 2022 World Cup? | - | I don't know based on the PDF. | I don't know (not in the PDF) |
