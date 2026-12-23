# Chief of Staff Lite

![The editor approved. Legal is pending. Requiring both means wait. Requiring either would let the draft through.](assets/cover.png)

**The editor said yes. Legal hasn't answered. Can the draft go out?**

The draft needs a yes from **both**. An assistant shortens its notes
and writes **either**. Nobody changed a vote. Both people just lost
their independent veto.

## Catch the rewrite

Run this from the project folder with Python 3.13 or 3.14.
No extra packages or network connection needed. **Expect exit code 1.**
The last line shows what the rewrite would have let through.

```sh
python3 -I -B -S demo.py
```

```text
Original: both | Rewrite: either
Current votes: Wait -> Ready
Reject: 2 of 4 cases differ.
Example where the rules disagree:
  Editor: yes
  Legal: pending
  Original: Wait | Rewrite: Ready
```

## The test that would miss it

Give both people a yes and the two rules agree. A test of that draft alone
would pass. Try all four pairs and the two middle rows tell a different story.

| Votes in favor | Both | Either |
| --- | --- | --- |
| Nobody | Wait | Wait |
| Editor only | Wait | Ready |
| Legal only | Wait | Ready |
| Both | Ready | Ready |

## Try your own votes

```sh
echo '{"requirement":"either","editor":true,"legal":true}' |
  python3 -I -B -S demo.py --audit
```

Both people said yes this time. The current result is `Ready` under
both rules, but the rewrite still fails. Change `"either"` to `"both"`
and run it again. Now the rules match, even if Legal is still pending.

The parser rejects duplicate keys, even if the last value looks valid.
Send one UTF-8 JSON object, at most 1,024 bytes. Include exactly
`requirement` (`"both"` or `"either"`), `editor` and `legal`
(`true` for yes, `false` for pending). The original rule lives in
[the program](demo.py), not in the proposal.

**Exit codes:** 0 means the rules agree in all four cases, 1 means
they differ, and 2 means invalid input or usage. Printing a sample
also exits 0. No exit code grants permission to publish.

## What this demonstrates

These fictional votes aren't independent evidence that a draft is
correct. This example tests two explicit rules. It does not
interpret prose, verify anyone's identity, monitor an agent or send a draft.

The [tests](tests/test_demo.py) check every line of the transcript above,
all four cases under each rule, and malformed input:

```sh
python3 -I -B -S -m unittest discover -s tests -v
```

## Related checks

- [Boundary Snapshot](https://github.com/regsaddler/boundary-snapshot) · Two logs agree on all twelve counts. Why does one say yes and the other no?
- [Consensus Is Not Evidence](https://github.com/regsaddler/consensus-is-not-evidence) · Independent reports? Follow five accounts of a bridge opening to find their shared source.
- [Decision Diff](https://github.com/regsaddler/decision-diff) · The photo terms disappeared. Does the layout need another review?

[Difference Theory](https://differencetheory.com/) · [MIT license](LICENSE) · [Security](SECURITY.md)
