`/workspace/app.log` is a day of logs from one of our services (about 3,600 entries, too long to read in full;
write code to analyse it). Answer the questions below and write the answers to `/workspace/answers.json` as one JSON
object with keys `q1` to `q7`.

Definitions:
- A *request* is a line of the form `<timestamp> INFO req <fields>`, where the fields are space-separated
  `key=value` pairs. A request is valid only if it has non-empty `id`, `user`, `path`, `status` and `ms` fields; the
  order of the fields can vary. Ignore every other line when a question is about requests (malformed or truncated
  lines exist, including ones that merely contain `status=` or `path=`).
- A *failed login* is a `WARN auth` line with `result=fail`.
- A *crash* is a Python traceback: a line exactly `Traceback (most recent call last):` followed by indented lines,
  then a line `ExceptionType: message`.

Questions:
1. `q1` (integer): how many valid requests have a status of 500 or higher?
2. `q2` (string): which path has the most of those 5xx requests? (ties: the alphabetically first path)
3. `q3` (integer): the 95th-percentile `ms` of valid requests to `/api/orders` with status exactly 200, using the
   nearest-rank method (sort ascending; take the value at 1-based rank ceil(0.95 × n)).
4. `q4` (string, e.g. `"u12"`): which user has the most failed logins? (ties: the lowest user number)
5. `q5` (integer): how many crashes ended with a `ValueError`?
6. `q6` (string, `YYYY-MM-DDTHH:MM`): the minute (from the request timestamps, UTC) with the most valid requests
   (ties: the earliest minute).
7. `q7` (integer): some request ids appear on more than one valid request (retries). Count the extra occurrences:
   the number of valid requests minus the number of distinct ids among them.

Check your parsing carefully against the raw file before you answer. Do not modify `app.log`.
