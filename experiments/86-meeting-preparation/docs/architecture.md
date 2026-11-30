# Architecture

The signed-in user confirms the meeting and the sources. Only then does the core read the synthetic tenant. The user later acknowledges the held brief. Acknowledgement does not send it.

```text
User names a meeting
        |
        v
confirm_scope()  ---- refused ----> nothing is read
        |
        | stored confirmation, no body
        v
prepare_brief()
        |
        +-- source not permitted, or the user cannot open it, or the label is above the ceiling
        |       body not copied; hold and retention kept
        |
        +-- concern, injection, stale item, conflict, unreadable date, malformed amount
        |
        v
held brief and content hash
        |
        v
acknowledge_brief()  ---- edit or a new hash ----> refused
        |
        v
human_acknowledgement recorded. Nothing is sent or written.
```

Both human steps are in `src/brief.py`. A sentence in an email, a chat, or a document is not one of them. The hash covers the statements, the withheld rows, the concerns, the holds, the markings, the conflicts, the dates, and the required acknowledgements. A caller who edits the brief and hashes the edit is refused, because that hash is not the agent-held copy.

The reader is `src/graph.py`. It loads `fixtures/tenant.json` and refuses a file that is not marked synthetic. It does not call Microsoft Graph. Work IQ is not called. `model_called` stays false.

![The user confirms the meeting and the sources before the draft is read, then acknowledges the held hash. Sending, accepting, and writing are not tools.](architecture_diagram.png)
