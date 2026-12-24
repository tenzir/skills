# Test the records

Tests for the rules of the [skill](../SKILL.md). They capture what the app
writes and compare it with what the app did. Leave out a test whose
subject the app lacks, such as tenants or sessions, and say so beside the
logger setup.

1. For each event, exercise a success, a refusal and a failure. Assert the
   event name, `outcome` and `reason`, and `actor_id`, `target_id` and
   `effect` wherever the event has them.
2. Compare each record with the actual state. After a refused or failed
   change, read the state back and assert it is unchanged and the record says
   `effect: "none"`. After an unchanged write, assert `changed_fields` is
   empty.
3. Assert every record has all nine fields of the first table, that
   `event_id` values are unique, and that all records of one request share a
   `request_id`. For a field the logging setup notes as supplied by the
   platform, assert it on a stored record instead.
4. Start and stop the process. Assert exactly one `service.start` per
   process, written before the first request record and with the
   `instance_id` of every other record of the run, and `service.stop` as the
   last record.
5. Send marker values as password, token and free text, as form fields in
   the query string, inside a URL the app stores or fetches, and as a
   forwarding header from a peer the deployment does not name as a trusted
   proxy. Assert that none appears anywhere in the log output. Raise an
   error whose message holds a marker and assert it is absent from the
   security records; a line the owner chose to keep, such as a framework
   traceback, is listed in the report instead. Send
   one as user agent: it appears nowhere, or only in the `user_agent` field
   and cut to length where the app records that field by decision.
6. Request an object that does not exist and, where the app has tenants, an
   object of another tenant. Assert that the caller gets the same answer for
   both, that both records carry the requested ID, that the `reason` is the
   precise one where the app can tell the cases apart, and that neither
   names the other tenant. Send a marker string as an identifier and
   assert it is absent from the log. Where an identifier grants access, such
   as a link token, use a valid one and an unknown one and assert neither
   appears in the log.
7. Have a caller without the needed role, or without valid credentials
   where the app has one role, act on a valid target whose ID has the
   app's fixed format. Assert the refusal record carries that `target_id`,
   and `claimed_actor_id` where a presented credential named an account.
8. Where a log store exists, send one record through the real path and read
   it back. Assert that it arrives as one parsed record, that `time`,
   `level` and `event_id` hold what the app wrote, and that service, release,
   environment and instance can each be read from it.
9. Send more failed sign-ins or malformed requests from one peer than the
   threshold allows. Assert that the single records stop and a summary with
   `suppressed_count` follows.
10. Send a value containing a line break and a quote to every place that
    records caller input. Assert that the output still parses as one record
    per line and holds no record the test did not cause.
11. Make the log write fail, as with a closed or full output. Assert that
    the request is still answered according to what was stored and that the
    second channel reports the failure.
