# Microsoft Foundry

Microsoft Foundry is optional. The default path does not call it. `model_called` stays false, and `work_iq_called` stays false.

If an organisation later asks a model to turn the JSON into a short note, the note may use only fields already in the JSON. It must not add a fact, pick a conflicting value, describe a withheld body, or say the brief was sent. The content hash and `human_acknowledgement` stay in `src/brief.py`. A model reply is not the acknowledgement.

No Foundry resource is deployed by this folder. Prompt shields, Key Vault, and Application Insights were not opened on 30 November 2026. Treat that product behaviour as unverified. A production deployment should use a UK region. This repository cannot enforce that.

The name to use is Microsoft Foundry.
